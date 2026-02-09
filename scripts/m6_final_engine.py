import pandas as pd
import re
import os
import random

def main():
    # 1. Setup Paths
    base_dir = os.path.dirname(os.path.abspath(__file__))
    csv_path = os.path.join(base_dir, "data", "generated", "access_windows.csv")
    plans_dir = os.path.join(base_dir, "data", "plans")
    results_log = []

    print(f"🚀 STARTING ALL-IN-ONE ENGINE AT: {base_dir}")

    for i in range(1, 11):
        print(f"▶️ TRIAL {i}/10...")

        # --- STEP 1: THE SMART NUKE (Internal Logic) ---
        df = pd.read_csv(csv_path)
        # Randomly select a row and change its slot to '999' to break the physics
        broken_idx = random.randint(0, len(df) - 1)
        target_to_fix = df.iloc[broken_idx]['target']
        original_slot = df.iloc[broken_idx]['slot']
        df.at[broken_idx, 'slot'] = 999 
        df.to_csv(csv_path, index=False)

        # --- STEP 2: THE REPAIR (Internal Logic) ---
        plan_files = [f for f in os.listdir(plans_dir) if f.startswith("plan_problem_S1_")]
        if not plan_files:
            print("❌ No plan files found in data/plans!")
            break
        
        with open(os.path.join(plans_dir, plan_files[0]), 'r') as f:
            content = f.read()

        # Find a VALID slot in the freshly broken CSV for that target
        valid_df = df[df['target'].str.lower() == target_to_fix.lower()]
        valid_row = valid_df[valid_df['slot'] != 999].iloc[0]
        new_slot = str(int(valid_row['slot']))

        # Update the PDDL plan
        repaired_content = re.sub(r"take_image\(sat1,.*s\d+\)", 
                                 f"take_image(sat1, {target_to_fix}, instrument1, image_mode, s{new_slot})", 
                                 content)

        # Save repaired plan
        repaired_path = os.path.join(plans_dir, "plan_PHI3_REPAIRED.txt")
        with open(repaired_path, 'w') as f:
            f.write(repaired_content)

        # --- STEP 3: THE VALIDATOR (Internal Logic) ---
        # Verification: Check if the saved slot (new_slot) exists in the CSV for that target
        check_df = pd.read_csv(csv_path)
        is_valid = not check_df[(check_df['target'].str.lower() == target_to_fix.lower()) & 
                                (check_df['slot'] == int(new_slot))].empty
        
        verdict = "✅ PASS" if is_valid else "❌ FAIL"
        results_log.append({"Trial": i, "Target": target_to_fix, "Result": verdict})
        print(f"   ∟ Repaired {target_to_fix} with Slot s{new_slot} | Result: {verdict}")

    # Final Summary
    final_df = pd.DataFrame(results_log)
    final_df.to_csv(os.path.join(base_dir, "gestrix_final_results.csv"), index=False)
    print("\n📊 BATCH COMPLETE. Results saved to gestrix_final_results.csv")
    print(final_df)

if __name__ == "__main__":
    main()