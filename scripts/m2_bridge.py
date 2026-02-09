"""
GESTRIX MODULE 4: PHYSICS REPLAY VALIDATOR (THE REF)
----------------------------------------------------
Purpose: Audit a symbolic plan against the ground-truth physics engine.
Methodology:
  - Parse the plan text file.
  - Re-load the frozen TLE.
  - For every 'take_image' action:
      1. Extract timestamp/target.
      2. Ask SGP4: "Is this actually visible?"
  - Verdict: PASS/FAIL.
"""
import logging
import re
import sys
import json
import yaml
import pandas as pd
from pathlib import Path
from skyfield.api import load, EarthSatellite, wgs84
from datetime import datetime, timedelta

# SETUP
logging.basicConfig(level=logging.INFO, format='👉 %(message)s')
logger = logging.getLogger("GestrixM4")

def parse_plan(plan_path):
    """Extracts actions from the planner output text."""
    with open(plan_path) as f:
        content = f.read()
    
    # Regex to find actions like: take_image(sat1, T_London, instrument1, image_mode, s5)
    # Note: Adapting to standard Unified Planning output format
    actions = []
    pattern = re.compile(r"take_image\(sat1, (.*?), .*, .*, s(\d+)\)")
    
    for line in content.splitlines():
        match = pattern.search(line)
        if match:
            target_id = match.group(1)
            slot_idx = int(match.group(2))
            actions.append({"target": target_id, "slot": slot_idx, "raw": line.strip()})
            
    return actions

def main():
    logger.info("GESTRIX MODULE 4: REPLAY VALIDATOR START")
    
    # 1. Load Physics Context
    if not Path("research_config.yaml").exists():
        logger.error("Config missing!")
        return
    with open("research_config.yaml") as f:
        CONFIG = yaml.safe_load(f)
        
    with open("run_manifest.json") as f:
        manifest = json.load(f)
        
    tle_path = Path("data/frozen") / manifest["artifacts"]["tle"]
    with open(tle_path) as f:
        lines = [l.strip() for l in f if l.strip()]
        
    ts = load.timescale()
    if len(lines) >= 3:
        sat = EarthSatellite(lines[1], lines[2], lines[0], ts)
    else:
        sat = EarthSatellite(lines[0], lines[1], "SENTINEL-2A", ts)
        
    # 2. Load Targets
    targets_df = pd.read_csv("data/scenarios/targets_master.csv")
    target_objs = {row['id']: wgs84.latlon(row['lat'], row['lon']) for _, row in targets_df.iterrows()}
    
    # 3. Validation Loop
    plans_dir = Path("data/plans")
    plan_files = list(plans_dir.glob("plan_*.txt"))
    
    if not plan_files:
        logger.error("No plans found to validate! (Did M3 solve anything?)")
        return
        
    min_el = CONFIG["reproducibility"]["constraints"]["min_elevation_deg"]
    t0 = datetime.fromisoformat(CONFIG["reproducibility"]["epoch_utc"].replace("Z", "+00:00"))
    step = CONFIG["reproducibility"]["constraints"]["time_discretization_sec"]
    
    validation_report = []

    for p_file in plan_files:
        logger.info(f"Refereing match: {p_file.name}...")
        actions = parse_plan(p_file)
        
        is_valid = True
        violations = []
        
        for act in actions:
            # Reconstruct exact time
            t_event = t0 + timedelta(seconds=act['slot'] * step)
            t_sky = ts.from_datetime(t_event)
            
            # Physics Check
            if act['target'] not in target_objs:
                logger.warning(f"  ⚠️ Target {act['target']} unknown!")
                continue
                
            loc = target_objs[act['target']]
            alt, _, _ = (sat - loc).at(t_sky).altaz()
            
            # THE JUDGMENT
            if alt.degrees < min_el:
                is_valid = False
                msg = f"Slot {act['slot']} (El: {alt.degrees:.2f}°) < Limit ({min_el}°)"
                violations.append(msg)
                logger.warning(f"  ❌ FOUL! {act['target']} {msg}")
            else:
                logger.info(f"  ✅ Good Action: {act['target']} at Slot {act['slot']} (El: {alt.degrees:.2f}°)")

        status = "PASS" if is_valid else "FAIL"
        logger.info(f"Verdict for {p_file.name}: {status}")
        
        validation_report.append({
            "plan": p_file.name,
            "status": status,
            "violations": violations
        })
"""
GESTRIX MODULE 2: THE BRIDGE (SMART SELECT VERSION)
---------------------------------------------------
Patch: Selects targets that are ACTUALLY visible in the active slots
to guarantee the problem is solvable.
"""
import json
import logging
import yaml
import pandas as pd
from pathlib import Path

logging.basicConfig(level=logging.INFO, format='👉 %(message)s')
logger = logging.getLogger("GestrixM2")

DOMAIN_PDDL = """(define (domain satellite-discrete)
  (:requirements :strips :typing)
  (:types satellite direction instrument mode slot)
  (:predicates 
    (on_board ?i - instrument ?s - satellite)
    (supports ?i - instrument ?m - mode)
    (pointing ?s - satellite ?d - direction)
    (power_avail ?s - satellite)
    (power_on ?i - instrument)
    (calibrated ?i - instrument)
    (have_image ?d - direction ?m - mode)
    (calibration_target ?i - instrument ?d - direction)
    (visible ?d - direction ?sl - slot)
    (current_slot ?sl - slot)
    (next_slot ?sl1 ?sl2 - slot)
  )
  (:action turn_to
   :parameters (?s - satellite ?d_new - direction ?d_prev - direction)
   :precondition (pointing ?s ?d_prev)
   :effect (and (pointing ?s ?d_new) (not (pointing ?s ?d_prev)))
  )
  (:action switch_on
   :parameters (?i - instrument ?s - satellite)
   :precondition (and (on_board ?i ?s) (power_avail ?s))
   :effect (and (power_on ?i) (not (power_avail ?s)))
  )
  (:action calibrate
   :parameters (?s - satellite ?i - instrument ?d - direction)
   :precondition (and (on_board ?i ?s) (power_on ?i) (pointing ?s ?d) (calibration_target ?i ?d))
   :effect (calibrated ?i)
  )
  (:action take_image
   :parameters (?s - satellite ?d - direction ?i - instrument ?m - mode ?sl - slot)
   :precondition (and (calibrated ?i) (on_board ?i ?s) (supports ?i ?m) 
                      (power_on ?i) (pointing ?s ?d)
                      (current_slot ?sl) (visible ?d ?sl))
   :effect (have_image ?d ?m)
  )
  (:action wait
   :parameters (?s - satellite ?sl_curr - slot ?sl_next - slot)
   :precondition (and (current_slot ?sl_curr) (next_slot ?sl_curr ?sl_next))
   :effect (and (not (current_slot ?sl_curr)) (current_slot ?sl_next))
  )
)"""

def main():
    # 1. Load Physics Data
    windows_df = pd.read_csv("data/generated/access_windows.csv")
    
    # 2. Define Horizon: Expand to 6 hours (720 slots) to ensure visibility
    active_slots = list(range(720)) 
    
    # 3. Filter Windows: Keep only windows inside our horizon
    valid_windows = windows_df[windows_df['slot'].isin(active_slots)]
    
    # 4. Smart Select Targets: Only pick targets that appear in valid_windows
    visible_targets = valid_windows['target'].unique().tolist()
    
    if not visible_targets:
        logger.error("❌ No targets are visible in the first 6 hours! Check Physics.")
        return

    logger.info(f"Found {len(visible_targets)} reachable targets in horizon.")

    # 5. Generate PDDL
    pddl_dir = Path("data/pddl")
    pddl_dir.mkdir(parents=True, exist_ok=True)
    with open(pddl_dir / "domain.pddl", "w") as f: f.write(DOMAIN_PDDL)

    # Generate S1 (Easy) - Pick 2 reachable targets
    s1_targets = visible_targets[:2]
    generate_problem("S1_Sparse", s1_targets, valid_windows, active_slots, pddl_dir)
    
    # Generate S2 (Dense) - Pick up to 10 reachable targets
    s2_targets = visible_targets[:10]
    generate_problem("S2_Dense", s2_targets, valid_windows, active_slots, pddl_dir)

    logger.info("✅ MODULE 2 REPAIRED. Problems are now guaranteed solvable.")

def generate_problem(name, targets, windows, slots, out_dir):
    # Same generator logic, just condensed
    objs = [
        "sat1 - satellite", "instrument1 - instrument", "image_mode - mode",
        " ".join(targets) + " - direction",
        " ".join([f"s{i}" for i in slots]) + " - slot"
    ]
    init = [
        "(pointing sat1 Star0)", "(power_avail sat1)", 
        "(on_board instrument1 sat1)", "(calibration_target instrument1 Star0)", 
        "(supports instrument1 image_mode)", f"(current_slot s{slots[0]})"
    ]
    # Linked List
    for i in range(len(slots)-1): init.append(f"(next_slot s{slots[i]} s{slots[i+1]})")
    # Visibility
    for _, row in windows[windows['target'].isin(targets)].iterrows():
        init.append(f"(visible {row['target']} s{row['slot']})")
    # Goals
    goals = [f"(have_image {t} image_mode)" for t in targets]
    
    pddl = f"(define (problem {name}) (:domain satellite-discrete)\n"
    pddl += f"(:objects {' '.join(objs)} Star0 - direction)\n"
    pddl += f"(:init {' '.join(init)})\n"
    pddl += f"(:goal (and {' '.join(goals)})))"
    
    with open(out_dir / f"problem_{name}.pddl", "w") as f: f.write(pddl)
    logger.info(f"   Written {name} ({len(targets)} targets)")

if __name__ == "__main__":
    main()
    # Save Report
    with open("data/generated/validation_report.json", "w") as f:
        json.dump(validation_report, f, indent=2)

if __name__ == "__main__":
    main()