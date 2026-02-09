"""
GESTRIX MODULE 6A: THE MIMIC (BASELINE)
---------------------------------------
Purpose: Deterministically find the next available slot for the target.
"""
import logging
import re
import pandas as pd
from pathlib import Path

logging.basicConfig(level=logging.INFO, format='👉 %(message)s')
logger = logging.getLogger("GestrixMimic")

def main():
    logger.info("🛠️ BASELINE AGENT: RUNNING HEURISTIC REPAIR...")
    
    # 1. Load Data
    df = pd.read_csv("data/generated/access_windows.csv")
    plans_dir = Path("data/plans")
    original_plan_file = list(plans_dir.glob("plan_problem_S1_*.txt"))[0]
    
    with open(original_plan_file) as f:
        plan_content = f.read()

    # 2. Identify Target
    match = re.search(r"take_image\(sat1, (.*?), .*, .*, s(\d+)\)", plan_content)
    if not match: return
    target, old_slot = match.group(1), int(match.group(2))

    # 3. Find Alternative
    candidates = df[df['target'].str.lower() == target.lower()]
    if candidates.empty:
        logger.error("No alternatives found.")
        return
        
    new_slot = int(candidates.sort_values('slot').iloc[0]['slot'])
    
    # 4. Patch and Save
    new_content = plan_content.replace(f"s{old_slot})", f"s{new_slot})")
    out_path = plans_dir / "plan_MIMIC_REPAIRED.txt"
    with open(out_path, "w") as f:
        f.write(new_content)
        
    logger.info(f"✅ MIMIC REPAIR: Shifted {target} to Slot {new_slot}")

if __name__ == "__main__":
    main()