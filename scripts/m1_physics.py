"""
GESTRIX MODULE 1: PHYSICS ENGINE (CLEAN START)
----------------------------------------------
Purpose: Run SGP4 propagation on the frozen data.
"""
import json
import logging
import sys
import yaml
import pandas as pd
from pathlib import Path
from skyfield.api import load, EarthSatellite, wgs84
from datetime import datetime, timedelta

# SETUP
logging.basicConfig(level=logging.INFO, format='👉 %(message)s')
logger = logging.getLogger("GestrixM1")

def main():
    # 1. Load Config
    if not Path("research_config.yaml").exists():
        logger.error("Config missing! Run M0 first.")
        return
        
    with open("research_config.yaml") as f:
        CONFIG = yaml.safe_load(f)
        
    # 2. Load TLE
    with open("run_manifest.json") as f:
        manifest = json.load(f)
        tle_filename = manifest["artifacts"]["tle"]
        
    tle_path = Path("data/frozen") / tle_filename
    with open(tle_path) as f:
        tle_lines = [l.strip() for l in f if l.strip()]
        
    ts = load.timescale()
    if len(tle_lines) >= 3:
        sat = EarthSatellite(tle_lines[1], tle_lines[2], tle_lines[0], ts)
    else:
        sat = EarthSatellite(tle_lines[0], tle_lines[1], "SENTINEL-2A", ts)
        
    logger.info(f"Satellite Loaded: {sat.name}")
    
    # 3. Load Targets
    targets = pd.read_csv("data/scenarios/targets_master.csv")
    target_objs = {row['id']: wgs84.latlon(row['lat'], row['lon']) for _, row in targets.iterrows()}
    
    # 4. Propagate
    t0 = datetime.fromisoformat(CONFIG["reproducibility"]["epoch_utc"].replace("Z", "+00:00"))
    horizon = CONFIG["reproducibility"]["horizon_hours"]
    step = CONFIG["reproducibility"]["constraints"]["time_discretization_sec"]
    min_el = CONFIG["reproducibility"]["constraints"]["min_elevation_deg"]
    
    steps = int((horizon * 3600) / step)
    logger.info(f"Simulating {steps} time steps for {len(targets)} targets...")
    
    windows = []
    hits = 0
    
    for k in range(steps):
        t_k = t0 + timedelta(seconds=k*step)
        t_sky = ts.from_datetime(t_k)
        
        # Optimize: Calculate sat position once per step
        sat_pos = sat.at(t_sky)
        
        for tid, loc in target_objs.items():
            alt, _, _ = (sat - loc).at(t_sky).altaz()
            if alt.degrees >= min_el:
                hits += 1
                windows.append({
                    "slot": k,
                    "time": t_k.isoformat(),
                    "target": tid,
                    "elevation": round(alt.degrees, 2)
                })
                
    # 5. Save
    out_dir = Path("data/generated")
    out_dir.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(windows).to_csv(out_dir / "access_windows.csv", index=False)
    
    logger.info(f"✅ MODULE 1 COMPLETE. Found {hits} visibility slots.")
    logger.info(f"   Saved to data/generated/access_windows.csv")

if __name__ == "__main__":
    main()