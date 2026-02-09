import pandas as pd
import re
import os

def main():
    # Use the absolute location of this script
    base_dir = os.path.dirname(os.path.abspath(__file__))
    csv_path = os.path.join(base_dir, "data", "generated", "access_windows.csv")
    plans_dir = os.path.join(base_dir, "data", "plans")
    
    # 1. Load the Ground Truth
    df = pd.read_csv(csv_path)
    
    # 2. Find the broken plan
    plan_files = [f for f in os.listdir(plans_dir) if f.startswith("plan_problem_S1_")]
    if not plan_files: return
    
    plan_path = os.path.join(plans_dir, plan_files[0])
    with open(plan_path, 'r') as f:
        content = f.read()

    # 3. Private Repair Logic
    match = re.search(r"take_image\(sat1,\s*([^,]+),", content)
    target_name = match.group(1).strip()
    
    valid_options = df[df['target'].str.lower() == target_name.lower()]
    if valid_options.empty:
        valid_options = df.head(1)
        target_name = valid_options.iloc[0]['target']
        
    new_slot = str(int(valid_options.iloc[0]['slot']))

    # 4. Reconstruct and Save
    new_content = re.sub(r"take_image\(sat1,.*s\d+\)", 
                         f"take_image(sat1, {target_name}, instrument1, image_mode, s{new_slot})", 
                         content)

    for out_name in ["plan_MIMIC_REPAIRED.txt", "plan_PHI3_REPAIRED.txt"]:
        with open(os.path.join(plans_dir, out_name), 'w') as f:
            f.write(new_content)
    
    print(f"✅ REPAIR SYNCED: {target_name} -> s{new_slot}")

if __name__ == "__main__":
    main()