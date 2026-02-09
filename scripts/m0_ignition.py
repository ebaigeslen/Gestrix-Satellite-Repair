"""
GESTRIX MODULE 0: IGNITION (CLEAN START)
----------------------------------------
Purpose: Initialize the research environment, download frozen data,
and create the configuration file.
"""
import hashlib
import json
import logging
import random
import time
from pathlib import Path
from datetime import datetime, timezone
import requests
import yaml
import pandas as pd

# CONFIGURATION
PROJECT_ROOT = Path(".")
CONFIG = {
    "project_name": "Gestrix_Research",
    "reproducibility": {
        "seed": 42,
        "epoch_utc": "2025-01-01T00:00:00Z",
        "horizon_hours": 24,
        "tle_source": "https://celestrak.org/NORAD/elements/gp.php?CATNR=40697&FORMAT=tle",
        "norad_id": 40697,
        "constraints": {
            "min_elevation_deg": 10.0,
            "time_discretization_sec": 30,
            "geometry_tolerance_rad": 1e-6
        }
    },
    "scenarios": {
        "s1_sparse_n": 20,
        "s2_dense_n": 50,
        "s3_constrained_n": 100,
        "s3_constraint_ratio": 0.2
    }
}

ANCHORS = [
    ("London", 51.5074, -0.1278), ("NewYork", 40.7128, -74.0060),
    ("Tokyo", 35.6762, 139.6503), ("Delhi", 28.6139, 77.2090),
    ("Sydney", -33.8688, 151.2093), ("CapeTown", -33.9249, 18.4241),
]

def setup_logging():
    logging.basicConfig(level=logging.INFO, format='👉 %(message)s')
    return logging.getLogger("GestrixM0")

def get_sha256(content: str) -> str:
    return hashlib.sha256(content.encode('utf-8')).hexdigest()

def main():
    logger = setup_logging()
    
    # 1. Config
    with open("research_config.yaml", "w") as f:
        yaml.safe_dump(CONFIG, f, sort_keys=False)
    logger.info("Config created: research_config.yaml")
    
    # 2. TLE Fetch
    logger.info("Fetching Sentinel-2A TLE...")
    try:
        resp = requests.get(CONFIG["reproducibility"]["tle_source"], timeout=15)
        data = resp.text.strip() + "\n"
        tle_hash = get_sha256(data)
        
        frozen_dir = PROJECT_ROOT / "data" / "frozen"
        frozen_dir.mkdir(parents=True, exist_ok=True)
        
        filename = f"sentinel2a_FROZEN_{tle_hash[:8]}.tle"
        with open(frozen_dir / filename, "w") as f:
            f.write(data)
        logger.info(f"TLE Locked: {filename}")
    except Exception as e:
        logger.error(f"TLE Error: {e}")
        return

    # 3. Targets
    scenarios_dir = PROJECT_ROOT / "data" / "scenarios"
    scenarios_dir.mkdir(parents=True, exist_ok=True)
    
    random.seed(CONFIG["reproducibility"]["seed"])
    targets = []
    for name, lat, lon in ANCHORS:
        targets.append({"id": f"T_{name}", "lat": lat, "lon": lon, "type": "anchor", "priority": 10})
        
    while len(targets) < CONFIG["scenarios"]["s3_constrained_n"]:
        targets.append({
            "id": f"T_PROC_{len(targets):03d}",
            "lat": round(random.uniform(-60, 60), 4),
            "lon": round(random.uniform(-180, 180), 4),
            "type": "poi",
            "priority": random.randint(1, 8)
        })
    targets.sort(key=lambda x: x["id"])
    pd.DataFrame(targets).to_csv(scenarios_dir / "targets_master.csv", index=False)
    logger.info("Targets generated.")
    
    # 4. Manifest
    with open("run_manifest.json", "w") as f:
        json.dump({"timestamp": datetime.now(timezone.utc).isoformat(), "artifacts": {"tle": str(filename)}}, f, indent=2)

    logger.info("✅ MODULE 0 COMPLETE.")

if __name__ == "__main__":
    main()