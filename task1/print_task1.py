import os
import sys
from lxml import etree
from petrinet import PetriNet

if __name__ == "__main__":
    folder = "test_files/test_files_task_1"

    # Duyệt toàn bộ file trong thư mục
    for filename in os.listdir(folder):
        if filename.lower().endswith(".pnml"):
            filepath = os.path.join(folder, filename)
            print(f"----- Parsing file: {filename} -----")

            try:
                net = PetriNet.parse_pnml(filepath)
                print(net)
            except Exception as e:
                print(f"[ERROR] Failed to parse file {filename}: {e}")

            print("-------------------------------------------\n")

