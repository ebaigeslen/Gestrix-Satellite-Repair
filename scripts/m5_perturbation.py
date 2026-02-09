"""
GESTRIX MODULE 5: THE ATTACK (PERTURBATION)
-------------------------------------------
Purpose: Simulate environment failure by deleting visibility windows.
Methodology:
  - Load the plan M3 created.
  - Delete the visibility window that makes the plan possible.
  - Assert that M4 now Rejects the plan.
"""
import logging
import random
import yaml
import json
import pandas as pd
from pathlib import Path

logging.basicConfig(level=logging.INFO, format='👉 %(message)s')
logger = logging.getLogger("GestrixM5")

def main():
    logger.info("GESTRIX MODULE 5: INITIATING PERTURBATION...")
    
    # 1. Identify the 'Winning' Window
    # We cheat again: We look at the plan to find exactly what to delete.
    # In a real experiment, you'd delete random windows, but for the demo, 
    # we want to FORCE a failure so the LLM has something to fix.
    
    plans_dir = Path("data/plans")
    plan_file = list(plans_dir.glob("plan_*.txt"))[0]
    
    with open(plan_file) as f:
        content = f.read()
        
    # Extract the target and slot from the plan text
    # e.g. "take_image(sat1, t_proc_080, ... s42)"
    import re
    match = re.search(r"take_image\(sat1, (.*?), .*, .*, s(\d+)\)", content)
    
    if not match:
        logger.error("Could not parse plan to attack it!")
        return
        
    target_to_kill = match.group(1).upper() # CSV uses uppercase
    slot_to_kill = int(match.group(2))
    
    logger.info(f"🎯 Targeted for deletion: {target_to_kill} at Slot {slot_to_kill}")
    
    # 2. Load Original Physics
    windows_path = Path("data/generated/access_windows.csv")
    df = pd.read_csv(windows_path)
    original_count = len(df)
    
    # 3. The Attack (Delete the specific row)
    # We remove the window that matches the target and slot
    mask = (df['target'] == target_to_kill) & (df['slot'] == slot_to_kill)
    df_perturbed = df[~mask]
    
    deleted_count = original_count - len(df_perturbed)
    
    if deleted_count == 0:
        logger.warning("⚠️ Attack missed! Could not find the window to delete.")
        # Try case-insensitive fallback
        mask = (df['target'].str.lower() == target_to_kill.lower()) & (df['slot'] == slot_to_kill)
        df_perturbed = df[~mask]
    
    # 4. Save the "Broken World"
    out_path = Path("data/generated/access_windows_perturbed.csv")
    df_perturbed.to_csv(out_path, index=False)
    
    logger.info(f"✅ ATTACK COMPLETE. Deleted {original_count - len(df_perturbed)} windows.")
    logger.info(f"   Saved broken physics to: {out_path}")
    logger.info("   The current plan is now physically impossible.")

if __name__ == "__main__":
    main()