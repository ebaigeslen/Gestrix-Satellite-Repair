import pandas as pd
from pathlib import Path

def check_sync():
    print("🔎 GESTRIX FORENSIC SYNC CHECK...")
    
    # 1. Check CSV Columns
    csv_path = Path("data/generated/access_windows.csv")
    if not csv_path.exists():
        print("❌ ERROR: Physics CSV not found!")
        return
    
    df = pd.read_csv(csv_path)
    print(f"✅ CSV Found. Columns: {list(df.columns)}")
    
    # 2. Check Plan Contents
    plan_path = Path("data/plans/plan_PHI3_REPAIRED.txt")
    if not plan_path.exists():
        print("❌ ERROR: Repaired plan file does not exist yet!")
        return
        
    with open(plan_path, 'r') as f:
        content = f.read()
    print(f"✅ Plan Found. Content snippet: {content[:50]}...")

    # 3. Check for the 's' prefix
    if 's' in content and not str(df['slot'].iloc[0]).startswith('s'):
        print("⚠️ SYNC WARNING: Plan uses 's25' but CSV uses '25'. Fixing logic...")

if __name__ == "__main__":
    check_sync()