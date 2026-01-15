import os

def generate_optimized_boolean_net(n, filename):
    """
    Sinh mạng Boolean với quy tắc đặt tên tối ưu cho BDD.
    """
    places = []
    transitions = []
    arcs = []

    for i in range(n):
        # Đặt tên để gom cụm (Clustering)
        p_off = f"device_{i:02d}_p0_off"
        p_on  = f"device_{i:02d}_p1_on"
        
        places.append(f'<place id="{p_off}"><initialMarking><text>1</text></initialMarking></place>')
        places.append(f'<place id="{p_on}"><initialMarking><text>0</text></initialMarking></place>')
        
        # Transition: Switch On
        t_on = f"trans_{i:02d}_turn_on"
        transitions.append(f'<transition id="{t_on}"/>')
        arcs.append(f'<arc id="a1_{i}" source="{p_off}" target="{t_on}"/>')
        arcs.append(f'<arc id="a2_{i}" source="{t_on}" target="{p_on}"/>')
        
        # Transition: Switch Off
        t_off = f"trans_{i:02d}_turn_off"
        transitions.append(f'<transition id="{t_off}"/>')
        arcs.append(f'<arc id="a3_{i}" source="{p_on}" target="{t_off}"/>')
        arcs.append(f'<arc id="a4_{i}" source="{t_off}" target="{p_off}"/>')

    content = f"""<?xml version="1.0" encoding="UTF-8"?>
<pnml xmlns="http://www.pnml.org/version-2009/grammar/ptnet">
<net id="bool_opt_{n}" type="http://www.pnml.org/version-2009/grammar/ptnet">
    {''.join(places)}
    {''.join(transitions)}
    {''.join(arcs)}
</net>
</pnml>"""
    
    with open(filename, "w") as f:
        f.write(content)
    print(f"✅ [Boolean] Đã tạo file: {filename} (N={n})")

def generate_philosophers_pnml(n, filename):
    """
    Sinh file PNML cho bài toán Dining Philosophers.
    """
    places = []
    transitions = []
    arcs = []

    # Tạo Places
    for i in range(n):
        # Fork (Nĩa)
        places.append(f'<place id="fork_{i}"><name><text>fork_{i}</text></name><initialMarking><text>1</text></initialMarking></place>')
        # Trạng thái triết gia
        places.append(f'<place id="think_{i}"><name><text>think_{i}</text></name><initialMarking><text>1</text></initialMarking></place>')
        places.append(f'<place id="eat_{i}"><name><text>eat_{i}</text></name><initialMarking><text>0</text></initialMarking></place>')

    # Tạo Transitions & Arcs
    for i in range(n):
        left = i
        right = (i + 1) % n
        
        # Transition: Take Forks
        t_eat = f"take_{i}"
        transitions.append(f'<transition id="{t_eat}"><name><text>take_{i}</text></name></transition>')
        
        arcs.append(f'<arc id="a_t_{i}_1" source="think_{i}" target="{t_eat}"/>')
        arcs.append(f'<arc id="a_t_{i}_2" source="fork_{left}" target="{t_eat}"/>')
        arcs.append(f'<arc id="a_t_{i}_3" source="fork_{right}" target="{t_eat}"/>')
        arcs.append(f'<arc id="a_t_{i}_4" source="{t_eat}" target="eat_{i}"/>')

        # Transition: Put Forks
        t_put = f"put_{i}"
        transitions.append(f'<transition id="{t_put}"><name><text>put_{i}</text></name></transition>')
        
        arcs.append(f'<arc id="a_p_{i}_1" source="eat_{i}" target="{t_put}"/>')
        arcs.append(f'<arc id="a_p_{i}_2" source="{t_put}" target="think_{i}"/>')
        arcs.append(f'<arc id="a_p_{i}_3" source="{t_put}" target="fork_{left}"/>')
        arcs.append(f'<arc id="a_p_{i}_4" source="{t_put}" target="fork_{right}"/>')

    content = f"""<?xml version="1.0" encoding="UTF-8"?>
<pnml xmlns="http://www.pnml.org/version-2009/grammar/ptnet">
<net id="phi_{n}" type="http://www.pnml.org/version-2009/grammar/ptnet">
    {''.join(places)}
    {''.join(transitions)}
    {''.join(arcs)}
</net>
</pnml>"""
    
    with open(filename, "w") as f:
        f.write(content)
    print(f"✅ [Philosophers] Đã tạo file: {filename} (N={n})")

if __name__ == "__main__":
    if not os.path.exists("test_files"):
        os.makedirs("test_files")
        
    print("--- BẮT ĐẦU TẠO TEST CASE ---")
    
    # 1. Boolean Net (Tối ưu cho BDD test)
    generate_optimized_boolean_net(15, "test_files/bool_15.pnml") 
    generate_optimized_boolean_net(20, "test_files/bool_20.pnml") 
    generate_optimized_boolean_net(22, "test_files/bool_22.pnml")
    generate_optimized_boolean_net(25, "test_files/bool_25.pnml") 
    
    print("-" * 30)

    # 2. Philosophers (Stress test trạng thái nổ mũ)
    generate_philosophers_pnml(5, "test_files/phi_05.pnml")  
    generate_philosophers_pnml(10, "test_files/phi_10.pnml") 
    generate_philosophers_pnml(15, "test_files/phi_15.pnml") 
    generate_philosophers_pnml(20, "test_files/phi_20.pnml") 
    
    print("\n👉 Hoàn tất. Hãy chạy main.py trỏ vào thư mục 'test_files'!")