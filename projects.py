# projects.py - Real Project Mark-45
import os

def start_project(name="Mark-45"):
    base = os.path.join(os.path.expanduser("~"), "JARVIS_Projects", name)
    os.makedirs(base, exist_ok=True)
    for folder in ["Design", "Code", "Parts_List", "Notes"]:
        os.makedirs(os.path.join(base, folder), exist_ok=True)
    with open(os.path.join(base, "Notes", "plan.txt"), "w") as f:
        f.write(f"Project {name} - JARVIS ne banaya\nStep 1: Design\nStep 2: Parts\nStep 3: Build\n")
    print(f"Project {name} ka folder ban gaya: {base}")
    return base
