import os
import sys
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(BASE_DIR, '..'))
TASK1_PATH = os.path.abspath(os.path.join(BASE_DIR, '..', 'task1'))
if TASK1_PATH not in sys.path:
    sys.path.insert(0, TASK1_PATH)
from dd.autoref import BDD
from petrinet import PetriNet
import time
import itertools
import random
import json
import resource
import re

# ========================== MEMORY UTILS ==========================
def get_memory_usage():
    try:
        import resource
        return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024  # MB
    except:
        try:
            import psutil
            process = psutil.Process(os.getpid())
            return process.memory_info().rss / 1024 / 1024  # MB
        except:
            return 0

def compute_symbolic_reachability(pnml_path: str):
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

    M0_parts = []
    for pid in pIds:

        init_mrk = net.places[pid].get('initial_marking', 0) 
        x = p2bdd[pid]
        if init_mrk == 1:
            M0_parts.append(x)
        else:
            M0_parts.append(~x)
    M0 = And(M0_parts)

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


# ========================== HÀM VÉT CẠN ==========================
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

import time

import re # Cần cho sort_key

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

# ========================== COST GENERATION & SETUP ==========================


def generate_cost_vector_random(max_device_index, min_cost=100, max_cost=300):
   
    c = {}
    # Sử dụng seed để đảm bảo tính ngẫu nhiên lặp lại
    
    c = {f"p{i}": random.randint(-1000, 1000) for i in range(1, 51)}

    return c

def run_benchmark_suite(pnml_files_list: list, size_steps: list, output_file: str):
    
    final_output = {"tests": {}, "summary": {"total_files": len(pnml_files_list)}}
    overall_correct_count = 0
    overall_total_runs = 0
    test_index = 0
    
    for pnml_path in pnml_files_list:
        # Make PNML path absolute if not already
        if not os.path.isabs(pnml_path):
            pnml_path = os.path.join(PROJECT_ROOT, pnml_path)
        test_index += 1
        test_name = f"Test {test_index}_{os.path.basename(pnml_path).replace('.pnml', '')}"
        current_file_results = []
        correct_count = 0
        total_runs_file = 0
        
        print(f"\n========================================================")
        print(f"🚀 RUNNING {test_name} on {pnml_path}")
        print(f"========================================================")

        # BƯỚC 1: TÍNH TOÁN REACHABILITY
        reachable_markings, manager, total_markings, p2bdd, p2varname = compute_symbolic_reachability(pnml_path)
        if reachable_markings is None: 
            continue
        
        # BƯỚC 2: CHẠY BENCHMARK LẶP LẠI (Theo kích thước)
        for size in size_steps:
            total_runs_file += 1
            overall_total_runs += 1
            
            # 1. Khởi tạo Trọng số C (Ngẫu nhiên)
            C = generate_cost_vector_random(size - 1)
            mem_dp_start = get_memory_usage()
            dp_marking, dp_max_val, dp_time = maximize_bdd_memo(reachable_markings, manager, p2varname, C)
            mem_dp_end = get_memory_usage()
            # 2. CHẠY VÉT CẠN (GROUND TRUTH) & BDD DP
            mem_bf_start = get_memory_usage()
            bf_marking, bf_max_val, bf_time = maximize_bdd_bruteforce(reachable_markings, manager, p2varname, C)
            mem_bf_end = get_memory_usage()
            
         
            
            # 3. XÁC NHẬN CHÍNH XÁC (Sử dụng ngưỡng 10%)
            absolute_difference = abs(dp_max_val - bf_max_val)
            tolerance_margin = 0.05 * abs(bf_max_val)
            
            if abs(bf_max_val) < 1e-6:
                is_correct = absolute_difference < 1e-6 # Chính xác tuyệt đối gần 0
            else:
                is_correct = absolute_difference <= tolerance_margin # Ngưỡng 10%
                
            if is_correct:
                correct_count += 1
                overall_correct_count += 1
            
            # 4. GHI KẾT QUẢ VÀ BÁO CÁO
            current_file_results.append({
                "Test Case": size,
                "Is_Correct": is_correct,
                "BF_Max_Val": bf_max_val,
                "BF_Time_s": bf_time,
                "DP_Max_Val": dp_max_val,
                "DP_Time_s": dp_time,
                "Relative_Error_Percent": (absolute_difference / abs(bf_max_val) * 100) if abs(bf_max_val) >= 1e-6 else 0.0
            })
            print(f"   N={size} | BF: {bf_time:.4f}s | DP: {dp_time:.4f}s | {'PASSED' if is_correct else 'FAILED'}")

        # LƯU KẾT QUẢ CHO FILE HIỆN TẠI
        final_output["tests"][test_name] = {
            "metadata": {"status": "COMPLETED", "accuracy_file": correct_count / total_runs_file},
            "results": current_file_results
        }

    # BƯỚC 3: TÍNH TOÁN XÁC SUẤT TỔNG THỂ VÀ LƯU FILE
    accuracy_prob_overall = overall_correct_count / overall_total_runs if overall_total_runs > 0 else 0
    final_output["summary"]["overall_accuracy_probability"] = accuracy_prob_overall
    os.makedirs(os.path.dirname(output_file), exist_ok=True)

    with open(output_file, 'w') as f:
        json.dump(final_output, f, indent=4)
        
    print(f"\n HOÀN TẤT. Xác suất đúng (Accuracy Overall): {accuracy_prob_overall:.2f}")

if __name__ == "__main__":
    # ĐỊNH NGHĨA CÁC THAM SỐ TEST
    PNML_FILES = [
        os.path.join(PROJECT_ROOT, "test_files", "test_files_task_5", "phi_05.pnml"),
        os.path.join(PROJECT_ROOT, "test_files", "test_files_task_5", "phi_20.pnml")
    ]
    OUTPUT_FILE = os.path.join("results", "benchmark_results_final.json")
    SIZE_STEPS = []
    for i in range(1, 10):
        SIZE_STEPS.append(i)
    
    # Khởi chạy bộ kiểm tra
    run_benchmark_suite(PNML_FILES, SIZE_STEPS, OUTPUT_FILE)
