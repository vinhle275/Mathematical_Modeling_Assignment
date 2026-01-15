# Petri Net Analysis & Optimization Toolkit  
Yêu cầu hệ điều hành: **Linux** (có thể dùng WSL)

Project gồm 5 task: parsing PNML, BFS explicit, BDD symbolic, deadlock detection, và tối ưu hóa bằng BDD-DP.
Cấu trúc thư mục: 
- Các thư mục "task1",... đến "task5" chứa source code liên quan tới từng task.
- Thư mục "test_files" và các thư mục con chứa file pnml, phục vụ cho testing các tasks.
- Thư mục "results" chứa các file.json được tạo ra trong quá trình chạy các tasks.
---

# 0. Cài đặt thư viện

Cài đặt một lần cho toàn bộ project:

```bash
pip install lxml dd pulp
```
hoặc 

```bash
pip3 install lxml dd pulp
```

Trong đó:
- lxml: xử lý XML/PNML  
- dd: dùng cho xây cây BDD  
- pulp: tối ưu hóa tuyến tính (Task 5)  
---

# 1. Task 1 — PNML Parser

### Chạy kiểm tra:
```bash
python3 task1/print_task1.py
```

Kết quả được in trực tiếp lên terminal.

---

# 2. Task 2 — Explicit BFS

### Chạy BFS:
```bash
python3 task2/run_explicit.py
```

Kết quả:
```
results/result_explicit.json
```

---

# 3. Task 3 — BDD Symbolic + Benchmark

### Chạy symbolic:
```bash
python3 task3/run_symbolic.py
```

Kết quả:
```
results/result_symbolic.json
```

### Benchmark:  
(đã chạy explicit và symbolic)

```bash
python3 task3/compare_results.py
```

Kết quả benchmark hiển thị trên terminal.

---

# 4. Task 4 — Deadlock Detection (Explicit + BDD)

### Các file sử dụng:
- Task4_run.py  
- deadlock_detection.py  
- bdd.py  
- petrinet.py  

### Chỉnh danh sách test trong `Task4_run.py`:

```python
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
```

### Chạy Task 4:
```bash
python3 task4/Task4_run.py
```

Kết quả hiển thị trên terminal.

---

# 5. Task 5 — Symbolic Optimization using BDD

### Chạy benchmark:
```bash
python3 task5/Task5_run.py
```

Chương trình sẽ:
- Đọc file `.pnml` trong `test_files/test_files_task_5/`  
- Sinh trọng số ngẫu nhiên  
- Chạy brute-force và BDD-DP  
- So sánh kết quả  

### Kết quả:
```
results/benchmark_results_final.json
```

Terminal sẽ hiển thị thời gian chạy BF và DP.

---
