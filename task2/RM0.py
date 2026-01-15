import sys
import os
from collections import deque

# Thêm đường dẫn tương đối đến task1
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'task1'))
from petrinet import PetriNet

def bfs_RM0(net1):
    # Vì marking là Dictionary (không thể băm/hash), ta phải chuyển nó thành dạng khác.
    # Cách tối ưu nhất: Chỉ lưu danh sách các Place ĐANG CÓ TOKEN.
    def make_hashable(marking):
        return frozenset([p for p, count in marking.items() if count > 0])

    M0 = {p: info["initial_marking"] for p, info in net1.places.items()}
    queue = deque([M0])
    RM0 = [M0] 
    
    visited_set = set()
    visited_set.add(make_hashable(M0))

    while queue:
        m = queue.popleft()
        for t in net1.transitions.keys():
            if net1.enable_fire(m, t):
                m1 = net1.fire(m, t)
                m1_hash = make_hashable(m1)
                if m1_hash not in visited_set:
                    visited_set.add(m1_hash) 
                    queue.append(m1)     
                    RM0.append(m1)           
    return RM0
