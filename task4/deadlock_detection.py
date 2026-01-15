import sys
import os
import pulp
from dd.autoref import BDD

# Thêm đường dẫn tương đối
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'task1'))
from petrinet import PetriNet

def ILP_BDD_deadlock_detection(net, reachable_markings, manager, p2bdd):
    pIds = list(net.places.keys())
    tIds = list(net.transitions.keys())
    
    # ---------------------------------------------------------
    # BƯỚC 1: KHỞI TẠO ILP
    # ---------------------------------------------------------

    prob = pulp.LpProblem("Deadlock_Detection_Corrected", pulp.LpMinimize)
    x_vars = {pid: pulp.LpVariable(f"x_{pid}", cat='Binary') for pid in pIds}
    sigma_vars = {tid: pulp.LpVariable(f"sigma_{tid}", lowBound=0, cat='Integer') for tid in tIds}
    
    # ---------------------------------------------------------
    # BƯỚC 2: PRUNING (Khóa các place ko bao giờ có token)
    # ---------------------------------------------------------

    for pid in pIds:
        bdd_var = p2bdd[pid]
        if (reachable_markings & bdd_var) == manager.false:
            prob += x_vars[pid] == 0, f"Prune_{pid}"

    # ---------------------------------------------------------
    # BƯỚC 3: STATE EQUATION
    # ---------------------------------------------------------
    
    for pid in pIds:
        m0_val = net.places[pid]['initial_marking']
        
        in_trans_ids = [s for (s, t) in net.arcs if t == pid and s in tIds]
        out_trans_ids = [t for (s, t) in net.arcs if s == pid and t in tIds]

        prob += x_vars[pid] == m0_val + pulp.lpSum([sigma_vars[t] for t in in_trans_ids]) - pulp.lpSum([sigma_vars[t] for t in out_trans_ids]), f"StateEq_{pid}"

    # ---------------------------------------------------------
    # BƯỚC 4: RÀNG BUỘC DEADLOCK
    # ---------------------------------------------------------

    for tid in tIds:
        inputs = [s for (s, t) in net.arcs if t == tid and s in pIds]
        outputs = [t for (s, t) in net.arcs if s == tid and t in pIds]
        
        pure_outputs = [p for p in outputs if p not in inputs]
        
        if not inputs:
            pass 

        # Số input thiếu + Số output thừa >= 1
        missing_inputs_term = len(inputs) - pulp.lpSum([x_vars[p] for p in inputs])
        blocking_outputs_term = pulp.lpSum([x_vars[p] for p in pure_outputs])
        
        prob += (missing_inputs_term + blocking_outputs_term) >= 1, f"Disable_{tid}"

    # ---------------------------------------------------------
    # BƯỚC 5: GIẢI VÀ KIỂM TRA 
    # ---------------------------------------------------------

    iteration = 0
    max_iterations = 50 
    
    while iteration < max_iterations:
        iteration += 1
        
        # Minimize tổng token
        prob.setObjective(pulp.lpSum([x_vars[p] for p in pIds])) 
        
        status = prob.solve(pulp.PULP_CBC_CMD(msg=0))
        
        if status != pulp.LpStatusOptimal:
            return None
        
        # Trích xuất Marking
        current_marking = {}
        vars_on = []
        vars_off = []

        for pid in pIds:
            val = pulp.value(x_vars[pid])
            bit = 1 if (val is not None and val >= 0.9) else 0
            current_marking[pid] = bit
            if bit == 1:
                vars_on.append(x_vars[pid])
            else:
                vars_off.append(x_vars[pid])
        
        # Kiểm tra lại: có khả năng tiếp tục khai hỏa hay không?

        is_dead_python = True
        for t in tIds:
            if net.enable_fire(current_marking, t):
                is_dead_python = False
                break
        
        if not is_dead_python:
             prob += (pulp.lpSum(vars_on) - pulp.lpSum(vars_off)) <= len(vars_on) - 1
             continue

        # Kiểm tra Reachability bằng BDD
        candidate_bdd = manager.true
        for pid, bit in current_marking.items():
            if bit == 1:
                candidate_bdd &= p2bdd[pid]
            else:
                candidate_bdd &= ~p2bdd[pid]
        
        is_reachable = (reachable_markings & candidate_bdd) != manager.false
        
        if is_reachable:
            return current_marking
        else:
            prob += (pulp.lpSum(vars_on) - pulp.lpSum(vars_off)) <= len(vars_on) - 1

    return None

if __name__ == "__main__":
    pass