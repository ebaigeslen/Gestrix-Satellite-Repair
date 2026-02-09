"""
GESTRIX MODULE 5: NUCLEAR ATTACK (FORCE OVERWRITE)
--------------------------------------------------
Purpose: 
1. Read the plan to find the target & slot.
2. Open the LIVE physics database (access_windows.csv).
3. Delete that specific row.
4. OVERWRITE access_windows.csv immediately.
"""
import logging
import shutil
import re
import pandas as pd
from pathlib import Path

logging.basicConfig(level=logging.INFO, format='👉 %(message)s')
logger = logging.getLogger("GestrixM5_Nuke")

def main():
    logger.info("☢️ INITIATING NUCLEAR OPTION...")

    # 1. Read the Plan to see what to kill
    plans_dir = Path("data/plans")
    plan_files = list(plans_dir.glob("plan_*.txt"))
    if not plan_files:
        logger.error("No plan found to attack!")
        return
        
    with open(plan_files[0]) as f:
        content = f.read()
    
    # Extract Target and Slot
    # Pattern: take_image(sat1, TARGET, ..., s123)
    match = re.search(r"take_image\(sat1, (.*?), .*, .*, s(\d+)\)", content)
    if not match:
        logger.error("Could not parse plan.")
        return
        
    target_to_kill = match.group(1).strip()
    slot_to_kill = int(match.group(2))
    
    logger.info(f"🎯 Target Acquired: {target_to_kill} at Slot {slot_to_kill}")

    # 2. Access the LIVE Physics
    # We are going straight for the source.
    csv_path = Path("data/generated/access_windows.csv")
    if not csv_path.exists():
        logger.error("Physics file missing!")
        return
        
    # BACKUP FIRST (Safety)
    backup_path = Path("data/generated/access_windows_HEALTHY_BACKUP.csv")
    if not backup_path.exists():
        shutil.copy(csv_path, backup_path)
        logger.info(f"💾 Backup created: {backup_path.name}")
    
    # 3. Load and Destroy
    df = pd.read_csv(csv_path)
    initial_len = len(df)
    
    # Logic: Delete the row where Target matches AND Slot matches
    # We use Case Insensitive matching for the target
    mask = (df['target'].str.lower() == target_to_kill.lower()) & (df['slot'] == slot_to_kill)
    
    # Invert mask to keep everything EXCEPT the target
    df_broken = df[~mask]
    
    final_len = len(df_broken)
    deleted = initial_len - final_len
    
    if deleted == 0:
        logger.warning("⚠️ ATTACK FAILED: The target/slot was not found in the database.")
        logger.warning("   (Did you already run this?)")
    else:
        # 4. Force Overwrite
        df_broken.to_csv(csv_path, index=False)
        logger.info(f"💥 BOOM. Deleted {deleted} window(s) from the live database.")
        logger.info("   The plan is now physically impossible.")

if __name__ == "__main__":
    main()