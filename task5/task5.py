# Robust import and path handling
import os
import sys
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TASK1_PATH = os.path.abspath(os.path.join(BASE_DIR, '..', 'task1'))
if TASK1_PATH not in sys.path:
    sys.path.insert(0, TASK1_PATH)
from dd.autoref import BDD
from petrinet import PetriNet
import itertools
import random
import time
import re

def compute_symbolic_reachability(pnml_path: str):
    """Tính toán reachable markings sử dụng BDD"""
    try:
        net = PetriNet.parse_pnml(pnml_path)
    except Exception as e:
        print(f"Lỗi đọc file: {e}")
        return None, None, 0, None, None
    
    pIds = list(net.places.keys())
    tIds = list(net.transitions.keys())

    manager = BDD()
    bdd_vars = [f'x{i}' for i in range(len(pIds))]
    manager.declare(*bdd_vars)
    
    p2bdd = {pid: manager.var(bdd_vars[i]) for i, pid in enumerate(pIds)}
    p2varname = {pid: bdd_vars[i] for i, pid in enumerate(pIds)}

    def And(bddvar_list):
        result = manager.true
        for var in bddvar_list:
            result = result & var
        return result

    # Initial marking (M0)
    M0_parts = []
    for pid in pIds:
        init_mrk = net.places[pid].get('initial_marking', 0) 
        x = p2bdd[pid]
        if init_mrk == 1:
            M0_parts.append(x)
        else:
            M0_parts.append(~x)
    M0 = And(M0_parts)

    # Transition logic
    fires_logic = []
    for tid in tIds:
        inputs = [p for (p, t) in net.arcs if t == tid]
        outputs = [p for (t, p) in net.arcs if t == tid]

        condition_parts = [p2bdd[p] for p in inputs]
        conditions = And(condition_parts)

        smooth_vars = set(p2varname[p] for p in inputs + outputs)

        update_parts = [~p2bdd[p] for p in inputs if p not in outputs]
        update_parts += [p2bdd[p] for p in outputs]
        updates = And(update_parts)
        
        fires_logic.append((conditions, smooth_vars, updates))

    reachable_markings = M0
    new_markings = M0
    iteration = 0
    start_time = time.time()

    # Fixed-Point Iteration
    while new_markings != manager.false:
        next_markings = manager.false
        for condition, smooth_var_names, update in fires_logic:
            enabled = new_markings & condition
            
            if enabled != manager.false:
                smoothed = manager.quantify(enabled, smooth_var_names, forall=False)
                updated = smoothed & update
                next_markings = next_markings | updated
                
        truely_new = next_markings & ~reachable_markings
        reachable_markings = reachable_markings | truely_new
        new_markings = truely_new
        iteration += 1
        
    total_markings = manager.count(reachable_markings)
    total_time = time.time() - start_time
    print(f"✓ Reachability computed: {iteration} iterations, {total_time:.2f}s, {total_markings} markings")
    
    return reachable_markings, manager, total_markings, p2bdd, p2varname


# ========================== BDD DP OPTIMIZATION ==========================


def maximize_bdd_memo(reachable_markings, manager, p2varname, c):
    
    t0 = time.time()
    
    varname_to_pid = {var_name: pid for pid, var_name in p2varname.items()}
    memo = {}

    def sort_key(pid):
        match = re.search(r'\d+', pid)
        return int(match.group(0)) if match else float('inf') 

    all_pids = sorted(p2varname.keys(), key=sort_key) 
    
    def node_key(u): return id(u)

    def varname_of_node(u):
        """Lấy tên biến quyết định của node."""
        lvl = getattr(u, "level", None)
        if lvl is None: return None
        return getattr(u, "var", manager.var_at_level(lvl))

    def traverse(node):
        
        # Lấy node con bằng manager.let() 
    
        # 1. Base Cases
        if node == manager.false: return (float("-inf"), {}) 
        if node == manager.true:  return (0.0, {}) 

        # 2. Recursive 
        var_name = varname_of_node(node)
        pid = varname_to_pid.get(var_name); weight = c.get(pid, 0) if pid is not None else 0
        
        low_node = manager.let({var_name: False}, node) 
        high_node = manager.let({var_name: True}, node) 
        k  = node_key(node)
        k1 = node_key(low_node)
        k2 = node_key(high_node)

        if k in memo and k1  in memo and k2  in memo:
                           
            return memo[k]

        low_val, low_assign = traverse(low_node)

        high_val, high_assign = traverse(high_node)
    
        high_val_with_w = high_val + weight
        
        if high_val_with_w >= low_val: # Logic tối ưu: chọn HIGH khi bằng nhau

            assign = high_assign.copy() 
            if pid is not None: assign[pid] = 1
            result = (high_val_with_w, assign)
        else:
            # Chọn LOW (x_i = 0)
            assign = low_assign.copy() 
            if pid is not None: assign[pid] = 0
            result = (low_val, assign)

        memo[k] = result
        return result

    max_val, best_marking_partial = traverse(reachable_markings)
    elapsed = time.time() - t0
    
    if max_val == float("-inf"):
        print(f" Optimization failed (No valid path found)")
        return None, None, elapsed 
    final_marking = {pid: best_marking_partial.get(pid, 0) for pid in all_pids}
    
    print(f"✓ BDD DP Optimized done in {elapsed:.4f}s, Max Value = {max_val}")
    
    return final_marking, max_val, elapsed


# ========================== BRUTE FORCE ==========================
def maximize_bdd_bruteforce(reachable_markings, manager, p2varname, c):
    """Vét cạn tất cả markings"""
    t0 = time.time()
    
    best_value = float("-inf")
    best_marking = None
    count = 0
    
    for model in manager.pick_iter(reachable_markings):
        marking = {pid: (1 if model.get(var_name, False) else 0) 
                  for pid, var_name in p2varname.items()}
        
        value = sum(c.get(pid, 0) * marking[pid] for pid in marking)
        
        if value > best_value:
            best_value = value
            best_marking = marking
        
        count += 1
    
    elapsed = time.time() - t0
    print(f"✓ Brute-force completed in {elapsed:.4f}s")
    print(f"  Markings checked: {count}")
    print(f"  Optimal value: {best_value}")
    
    return best_marking, best_value, elapsed


# ========================== TEST ==========================
def test_cyclic_optimization():
    print("\n" + "="*70)
    print("TEST: So sánh BDD DP và Brute-Force")
    print("="*70)
    
    pnml_path = "test_files/test_files_task_2_and_3/phi_05.pnml"
    
    # Tính reachability
    reachable_markings, manager, total_markings, p2bdd, p2varname = compute_symbolic_reachability(pnml_path)
    if reachable_markings is None:
        print(" Failed to compute reachable markings")
        return
    
    # Random weights
    c = {f"p{i}": random.randint(-100, 100) for i in range(1, 51)}
    print(f"\n✓ Random weights generated for {len(c)} places")

    # DP
    print("\n--- BDD DP ---")
    dp_marking, dp_max_val, dp_time = maximize_bdd_memo(reachable_markings, manager, p2varname, c)
    print("COMPARISON RESULTS")

    # Brute Force
    print("\n--- Brute Force ---")
    bf_marking, bf_max_val, bf_time = maximize_bdd_bruteforce(reachable_markings, manager, p2varname, c)

    # So sánh
    print("\n" + "="*70)
    print("COMPARISON RESULTS")
    print("="*70)
    print(f"DP:          Value = {dp_max_val:8.2f}, Time = {dp_time:.4f}s")
    print(f"Brute Force: Value = {bf_max_val:8.2f}, Time = {bf_time:.4f}s")
    print(f"Speedup:     {bf_time/dp_time:.2f}x")
    
    if abs(dp_max_val - bf_max_val) < 1e-6:
        print(" PASSED - Values match!")
    else:
        print(" FAILED - Values mismatch!")
        print(f"   Difference: {abs(dp_max_val - bf_max_val)}")


# ========================== MAIN ==========================
def run_all_tests():
    print("🚀 STARTING TEST SUITE")
    t0 = time.time()
    
    test_cyclic_optimization()
    
    t1 = time.time()
    print(f"\n🎯 Total time: {t1-t0:.2f}s")

if __name__ == "__main__":
    run_all_tests()