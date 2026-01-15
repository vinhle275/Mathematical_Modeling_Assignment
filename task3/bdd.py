import sys
import os
from dd.autoref import BDD

# Thêm đường dẫn tương đối đến task1
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'task1'))
from petrinet import PetriNet

def compute_symbolic_reachability(pnml_path: str):
    # Đọc file
    try:
        net = PetriNet.parse_pnml(pnml_path)
    except Exception as e:
        print(f"Lỗi đọc file: {e}")
        return None, None, 0, None
    
    pIds = list(net.places.keys())
    tIds = list(net.transitions.keys())

    manager = BDD()
    bdd_vars = [f'x{i}' for i in range(len(pIds))] # List ['x0', 'x1', 'x2', ...]
    manager.declare(*bdd_vars) # Khai báo biến với manager các biến trong BDD
    
    p2bdd = {pid: manager.var(bdd_vars[i]) for i, pid in enumerate(pIds)} # Tạo thành dict:p2bdd = {'p1': x0, 'p2': x1, ...}
                                                                          # Với xi là các biến bdd
    # Map pid -> Tên biến dạng chuỗi (Dùng riêng cho hàm quantify/smoothing)
    p2varname = {pid: bdd_vars[i] for i, pid in enumerate(pIds)} # Tạo thành dict:p2bdd = {'p1': 'x0', 'p2': 'x1', ...}
                                                                 # Với 'xi' là tên biến ở dạng chuỗi (dùng cho hàm quantify)

    def And(bddvar_list): # And các biến bdd để tạo thành bdd formula
        result = manager.true
        for var in bddvar_list:
            result = result & var
        return result

    M0_parts = [] # List các bddvar 
    for pid in pIds:
        init_mrk = net.places[pid]['initial_marking']
        x = p2bdd[pid]
        if init_mrk == 1:
            M0_parts.append(x)
        else:
            M0_parts.append(~x)
    M0 = And(M0_parts) # And các bddvar lại thành bdd formula đại diện cho initial marking

    fires_logic = []
    for tid in tIds:
        inputs = [p for (p, t) in net.arcs if t == tid]
        outputs = [p for (t, p) in net.arcs if t == tid]

        condition_parts = []
        # với mỗi transition, lập condition để fire cho transition đó
        for p in inputs:
            condition_parts.append(p2bdd[p]) # Điều kiện để transition fire là input = 1
        for p in outputs:
            if p not in inputs: 
                condition_parts.append(~p2bdd[p]) # Điều kiện để trasition fire là output = 0, khừ khi ouput cũng là input
        conditions = And(condition_parts) # BDD biểu diễn điều kiện fire, để fire phải thỏa mãn điều kiện của input và của ouput

        smooth_vars = set() # Chứa tên các biến cần smooth
        for p in inputs:   
            smooth_vars.add(p2varname[p])
        for p in outputs:
            smooth_vars.add(p2varname[p])

        update_parts = [] # Cập nhật các biến sau khi fire
        for p in inputs:
            if p not in outputs:
                update_parts.append(~p2bdd[p]) # Sau khi fire thì input là 0
        for p in outputs:
            update_parts.append(p2bdd[p]) # Sau khi fire thì output là 1
        updates = And(update_parts)
        
        fires_logic.append((conditions, smooth_vars, updates))

    reachable_markings = M0
    new_markings = M0

    while new_markings != manager.false: # Lặp đến khi nào không thu được marking mới
        next_markings = manager.false

        for condition, smooth_var_names, update in fires_logic: # Logic fire cho từng transition
            enabled = new_markings & condition # Kiểm tra xem ở marking hiện tại thì thỏa điều kiện fire của transition nào
            if enabled != manager.false: # Nếu có transition thỏa điều kiện fire
                smoothed = manager.quantify(enabled, smooth_var_names, forall=False) # "Quên" các biến sẽ được cập nhật
                                                                                     # Tham số forall = false, nghĩa là Existential Quantification
                updated = smoothed & update # Cập nhật biến sau khi fire
                next_markings = next_markings | updated # Thêm vào danh sách marking tìm được
                                                        # (Vì có thể có nhiều transition có thể fire ở marking đang xét)
        
        truely_new = next_markings & ~reachable_markings # Chỉ lấy marking mới
        reachable_markings = reachable_markings | truely_new # Tập reachable marking tổng thể, là tập trước đó thêm vào các marking mới tìm được
        new_markings = truely_new # Cập nhật cho marking sẽ chạy vòng lặp tiếp theo là các marking mới tìm được
    
    total_markings = manager.count(reachable_markings) 

    return reachable_markings, manager, total_markings, p2bdd
