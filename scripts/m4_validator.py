import pandas as pd
import re
from pathlib import Path

def main():
    print("⚖️ GESTRIX UNIVERSAL VALIDATOR...")
    csv_path = Path("data/generated/access_windows.csv")
    df = pd.read_csv(csv_path)
    
    # Create a 'Ground Truth' set: normalizing target names and removing 's' from slots
    ground_truth = set()
    for _, row in df.iterrows():
        t = str(row['target']).strip().lower()
        s = str(row['slot']).strip().lower().replace('s', '')
        ground_truth.add(f"{t}|{s}")

    plans_dir = Path("data/plans")
    plan_files = ["plan_MIMIC_REPAIRED.txt", "plan_PHI3_REPAIRED.txt"]
    
    for pf in plan_files:
        path = plans_dir / pf
        if not path.exists(): continue
        
        with open(path, 'r') as f:
            content = f.read()
        
        # Find action: take_image(sat1, TARGET, ..., sSLOT)
        match = re.search(r"take_image\(sat1,\s*([^,]+),.*s(\d+)\)", content)
        if match:
            p_target = match.group(1).strip().lower()
            p_slot = match.group(2).strip().lower()
            
            key = f"{p_target}|{p_slot}"
            if key in ground_truth:
                print(f"✅ {pf}: PASS")
            else:
                print(f"❌ {pf}: FAIL (Slot s{p_slot} not valid for {p_target})")
        else:
            print(f"⚠️ {pf}: FAIL (Could not parse PDDL structure)")

if __name__ == "__main__":
    main()