import os
import time
import sys

# Thêm đường dẫn tương đối
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'task1'))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'task3'))
sys.path.insert(0, os.path.dirname(__file__))

from petrinet import PetriNet
from bdd import compute_symbolic_reachability
from deadlock_detection import ILP_BDD_deadlock_detection


# ==============================================================================
# CẤU HÌNH ĐƯỜNG DẪN
# ==============================================================================

TEST_FOLDER_PATH = "test_files/test_files_task_4"
FILES_TO_TEST = [
    "mytest2.pnml",
    "mytest3.pnml",
    "mytest4.pnml",
    "mytest2_mini.pnml",
    "mytest4_mini.pnml",
    "mytest5_mini.pnml",
    "mytest6_mini.pnml",
    "mytest7_mini.pnml",
    "mytest8_mini.pnml",
    "mytest9_mini.pnml",
]

# ==============================================================================
# HÀM HỖ TRỢ HIỂN THỊ
# ==============================================================================

def format_marking(net, marking):
    active_names = []
    for pid, count in sorted(marking.items()):
        if count >= 1:
            display_name = pid 
            if pid in net.places:
                p_data = net.places[pid]
                if isinstance(p_data, dict) and 'name' in p_data:
                    name_val = p_data['name']
                    if name_val: display_name = str(name_val)
                elif hasattr(p_data, 'name'):
                    display_name = p_data.name
            
            display_name = display_name.strip().replace('\n', ' ').replace('\r', '')
            active_names.append(display_name)
    return f"{{{', '.join(active_names)}}}" if active_names else "{}"

# ==============================================================================
# TASK4_RUN
# ==============================================================================

def task4_run(filename):
    full_path = os.path.join(TEST_FOLDER_PATH, filename)
    
    print("-" * 60)
    print(f"FILE: {filename}")
    
    if not os.path.exists(full_path):
        print(f"[LỖI] Không tìm thấy file tại: {full_path}")
        return

    try:
        net = PetriNet.parse_pnml(full_path)
        reachable_bdd, manager, _, p2bdd = compute_symbolic_reachability(full_path)
        
        if reachable_bdd and manager and p2bdd:
            deadlock_marking = ILP_BDD_deadlock_detection(net, reachable_bdd, manager, p2bdd)
            
            if deadlock_marking:
                print(f"\nKẾT QUẢ: [PHÁT HIỆN DEADLOCK] \n")
                print(f"Các Place chứa token: {format_marking(net, deadlock_marking)}")
            else:
                print(f"-> KẾT QUẢ: [KHÔNG CÓ DEADLOCK]")
        else:
            print("-> [SKIP] Không tạo được BDD (Task 3 lỗi hoặc file rỗng).")
            
    except Exception as e:
        print(f"[LỖI XỬ LÝ]: {e}")

if __name__ == "__main__":
    if not os.path.exists(TEST_FOLDER_PATH):
        print(f"Vui lòng tạo thư mục: {TEST_FOLDER_PATH}")
    else:
        for f in FILES_TO_TEST:
            task4_run(f)
            
    print("\n" + "="*60)