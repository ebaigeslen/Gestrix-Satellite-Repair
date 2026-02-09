"""
GESTRIX DEBUG: SANITY FIX
-------------------------
Purpose: Read physics data, find the FIRST valid window, 
and generate a tiny PDDL problem that is guaranteed to be solvable.
"""
import logging
import pandas as pd
from pathlib import Path

logging.basicConfig(level=logging.INFO, format='👉 %(message)s')
logger = logging.getLogger("SanityFix")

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
    # 1. Load Physics
    csv_path = Path("data/generated/access_windows.csv")
    if not csv_path.exists():
        logger.error("❌ access_windows.csv not found! Run M1 first.")
        return

    df = pd.read_csv(csv_path)
    if df.empty:
        logger.error("❌ Physics Engine found NO visible windows. Check M1.")
        return

    # 2. Find the earliest easy win
    # We sort by time (slot) and pick the very first opportunity
    first_win = df.sort_values("slot").iloc[0]
    
    target = first_win['target']
    win_slot = int(first_win['slot'])
    
    logger.info(f"🎯 FOUND EASY WIN: Target '{target}' is visible at Slot {win_slot}")

    # 3. Create a Custom Horizon
    # We only care about slots 0 up to (win_slot + 5). 
    # This keeps the problem tiny so the solver cannot fail.
    max_slot = win_slot + 5
    slots = list(range(max_slot + 1))
    
    # 4. Generate PDDL
    pddl_dir = Path("data/pddl")
    pddl_dir.mkdir(parents=True, exist_ok=True)
    
    # Write Domain
    with open(pddl_dir / "domain.pddl", "w") as f: f.write(DOMAIN_PDDL)
    
    # Write Problem (S1_Sanity)
    objs = [
        "sat1 - satellite", "instrument1 - instrument", "image_mode - mode",
        f"{target} - direction",
        " ".join([f"s{i}" for i in slots]) + " - slot"
    ]
    
    init = [
        "(pointing sat1 Star0)", "(power_avail sat1)",
        "(on_board instrument1 sat1)", "(calibration_target instrument1 Star0)",
        "(supports instrument1 image_mode)", f"(current_slot s0)",
        # The critical visibility fact:
        f"(visible {target} s{win_slot})"
    ]
    
    for i in range(len(slots)-1): 
        init.append(f"(next_slot s{slots[i]} s{slots[i+1]})")

    goals = [f"(have_image {target} image_mode)"]

    pddl = f"(define (problem S1_Sanity) (:domain satellite-discrete)\n"
    pddl += f"(:objects {' '.join(objs)} Star0 - direction)\n"
    pddl += f"(:init {' '.join(init)})\n"
    pddl += f"(:goal (and {' '.join(goals)})))"

    with open(pddl_dir / "problem_S1_Sparse.pddl", "w") as f:
        f.write(pddl)

    logger.info(f"✅ SANITY PROBLEM GENERATED.")
    logger.info(f"   Horizon: 0 -> {max_slot} slots.")
    logger.info(f"   Goal: Image {target} at slot {win_slot}")
    logger.info("👉 Now run: python m3_baseline.py")

if __name__ == "__main__":
    main()