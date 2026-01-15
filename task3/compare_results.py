import json
import os

def load_results(filename):
    if not os.path.exists(filename):
        print(f" File {filename} does not exist. Please run corresponding scipt first.")
        return {}
    with open(filename, "r") as f:
        data = json.load(f)
    # Chuyển list thành dict để dễ tra cứu theo tên file
    return {item['model']: item for item in data}

def load_and_compare():
    exp_data = load_results(os.path.join("results", "result_explicit.json"))
    sym_data = load_results(os.path.join("results", "result_symbolic.json"))
    
    # Lấy danh sách tất cả các file đã chạy
    all_files = sorted(list(set(exp_data.keys()) | set(sym_data.keys())))
    
    print("\n" + "="*115)
    print(f"{'FILE':<25} | {'STATES':<10} | {'TIME(Exp)':<10} | {'TIME(Sym)':<10} | {'SPEEDUP':<8} | {'MEM(Exp)':<10} | {'MEM(Sym)':<10}")
    print("="*115)
    
    for file in all_files:
        e = exp_data.get(file, {"status": "N/A", "count": -1, "time": 0, "memory": 0})
        s = sym_data.get(file, {"status": "N/A", "count": -1, "time": 0, "memory": 0})
        
        # 1. Xử lý hiển thị States
        states = e['count'] if e['count'] != -1 else s['count']
        if states == -1: states = "N/A"
        
        # 2. Xử lý hiển thị Time/Mem Explicit
        if e['status'] != "DONE":
            t_exp = "ERR/MISS"
            m_exp = "---"
        else:
            t_exp = f"{e['time']:.4f}s"
            m_exp = f"{e['memory']:.2f}MB"
            
        # 3. Xử lý hiển thị Time/Mem Symbolic
        if s['status'] != "DONE":
            t_sym = "ERR/MISS"
            m_sym = "---"
        else:
            t_sym = f"{s['time']:.4f}s"
            m_sym = f"{s['memory']:.2f}MB"
            
        # 4. Tính Speedup
        if e['status'] == "DONE" and s['status'] == "DONE" and s['time'] > 0:
            speedup = e['time'] / s['time']
            speedup_str = f"x{speedup:.1f}"
        else:
            speedup_str = "-"
            
        print(f"{file:<25} | {states:<10} | {t_exp:<10} | {t_sym:<10} | {speedup_str:<8} | {m_exp:<10} | {m_sym:<10}")
        
    print("="*115 + "\n")

if __name__ == "__main__":
    load_and_compare()