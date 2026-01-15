import time
import tracemalloc
import os
import json
import sys
import multiprocessing

# Thêm đường dẫn tương đối
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'task1'))
sys.path.insert(0, os.path.dirname(__file__))

from RM0 import bfs_RM0
from petrinet import PetriNet

#==============# Thay đổi TIMEOUT ở đây #==============#
TIMEOUT_SECONDS = 100
#======================================================#

OUTPUT_FILE = os.path.join("results", "result_explicit.json")

def worker(pnml_path, return_dict):
    try:
        tracemalloc.start()
        start_time = time.time()
        
        # Chạy giải thuật bfs
        net = PetriNet.parse_pnml(pnml_path)
        states = bfs_RM0(net)
        count = len(states)
        
        end_time = time.time()
        _, peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()
        
        # trả kết quả về dictionary
        return_dict['count'] = count
        return_dict['time'] = end_time - start_time
        return_dict['memory'] = peak / (1024*1024)
        return_dict['status'] = "DONE"
        
    except MemoryError:
        return_dict['status'] = "ERROR: Out of Memory"
    except Exception as e:
        return_dict['status'] = f"ERROR: {str(e)}"

def run_explicit_safe(pnml_path):
    manager = multiprocessing.Manager()
    return_dict = manager.dict()
    
    # Khởi tạo tiến trình con
    p = multiprocessing.Process(target=worker, args=(pnml_path, return_dict))
    p.start()
    
    # Đặt timeout
    p.join(timeout=TIMEOUT_SECONDS)
    
    if p.is_alive():
        p.terminate()
        p.join()
        return {
            "model": os.path.basename(pnml_path),
            "count": -1, "time": TIMEOUT_SECONDS, "memory": 0,
            "status": f"TIMEOUT (>{TIMEOUT_SECONDS}s)"
        }
    status = return_dict.get('status', 'CRASH')
    
    if status == "DONE":
        return {
            "model": os.path.basename(pnml_path),
            "count": return_dict['count'],
            "time": return_dict['time'],
            "memory": return_dict['memory'],
            "status": "DONE"
        }
    else:
        return {
            "model": os.path.basename(pnml_path),
            "count": -1, "time": 0, "memory": 0,
            "status": status
        }

if __name__ == "__main__":
    # Cần thiết cho Windows
    multiprocessing.freeze_support()
    
    if len(sys.argv) < 2:     # Mặc định nếu không truyền tham số thì tìm trong
        folder = "test_files/test_files_task_2_and_3" # thư mục 'test_files'
        if not os.path.exists(folder):
            print(f"Usage: python run_explicit.py <folder_path>")
            sys.exit(1)
    else:
        folder = sys.argv[1]

    if not os.path.exists(folder):
        print(f"Folder not found: {folder}")
        sys.exit(1)

    files = [os.path.join(folder, f) for f in os.listdir(folder) if f.endswith('.pnml')]
    results = []
    
    print(f"Running Explicit BFS on {len(files)} files (Timeout={TIMEOUT_SECONDS}s)...")
    
    for f in sorted(files):
        filename = os.path.basename(f)
        print(f"  - {filename}...", end=" ", flush=True)
        
        res = run_explicit_safe(f)
        results.append(res)
        
        status = res['status']
        if status == "DONE":
            print(f"Run Explicit BFS in:  {res['time']:.2f}s\n")
        elif "TIMEOUT" in status:
            print(f"SKIPPED (Timeout)\n")
        else:
            print(f"{status}\n")
        
    with open(OUTPUT_FILE, "w") as f:
        json.dump(results, f, indent=4)
    print(f"\n Saved results to {OUTPUT_FILE}")