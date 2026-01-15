from lxml import etree

# object PetriNet
class PetriNet:
    def __init__(self): #__X__ : private
        self.places = {}        # id -> {name, initial_marking}, kieu dict
        self.transitions = {}   # id -> {name}, kieu dict
        self.arcs = []          # (source, target), list chua tuple

    def __str__(self):
        s = []
        s.append("Places:")
        for pid, p in self.places.items(): # duyet tung cap key-value 
            s.append(f" {pid}: name = {p['name']}, init = {p['initial_marking']}") # f-stirng, chen nhanh gia tri bien vao chuoi
        s.append("Transittions:")
        for tid, t in self.transitions.items():
            s.append(f" {tid}: name = {t['name']}")
        s.append("Arcs:")
        for (s_id, t_id) in self.arcs: # duyet tung cap source -> target
            s.append(f" {s_id} -> {t_id}")
        return "\n".join(s); # noi tung phan tu trong list string voi \n

    @classmethod
    def parse_pnml(cls, pnml_path: str):
        """Parse a PNML file into a PetriNet object."""
        tree = etree.parse(pnml_path)
        root = tree.getroot()

        net = cls()
        # Parse places
        for place in root.findall(".//{*}place"): #.//: tim tat ca cac node tu root, {*}: bo qua namespace
            pid = place.get("id")
            name = place.findtext(".//{*}name/{*}text", default=pid) #value of text
            init = int(place.findtext(".//{*}initialMarking/{*}text", default="0"))
            net.places[pid] = {"name": name, "initial_marking": init}

        # Parse transitions
        for trans in root.findall(".//{*}transition"):
            tid = trans.get("id")
            name = trans.findtext(".//{*}name/{*}text", default=tid)
            net.transitions[tid] = {"name": name}

        # Parse arcs
        for arc in root.findall(".//{*}arc"):
            src = arc.get("source")
            tgt = arc.get("target")
            net.arcs.append((src, tgt))

        # kiem tra consistency
        net.check_consistency()
        return net
        
    def check_consistency(self):
        """Verify internal consistency of the parsed Petri net."""
        ids = set(self.places.keys()) | set(self.transitions.keys()) # tao set: ={}

        # Check arc 
        for (src, tgt) in self.arcs:
            if src not in ids:
                raise ValueError(f"Arc source '{src}' not found in net.")
            if tgt not in ids:
                raise ValueError(f"Arc target '{tgt}' not found in net.")

        # Check 1-safe (<= 1 token)
        for pid, p in self.places.items():
            if p["initial_marking"] not in (0, 1):
                raise ValueError(f"Place '{pid}' violates 1-safe rule: init={p['initial_marking']}")

        print("\nPNML file passed logical consistency checks.")

    #------------TASK 2------------
    def enable_fire(self, marking, trans):

        inputs = [p for (p, t) in self.arcs if t == trans and p in self.places]
        outputs = [p for (t, p) in self.arcs if t == trans and p in self.places]

        for p in inputs:
            if marking[p] < 1:
                return False

        for p in outputs:
            if p not in inputs and marking[p] > 0:
                return False

        return True

    def fire(self, marking, trans):

        new_marking = marking.copy()
        inputs = [p for (p, t) in self.arcs if t == trans and p in self.places]
        outputs = [p for (t, p) in self.arcs if t == trans and p in self.places]

        for p in inputs:
            new_marking[p] = 0

        for p in outputs:
            new_marking[p] = 1
            
        return new_marking
# -------------------------------------

