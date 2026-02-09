"""
GESTRIX MODULE 3: BASELINE SOLVER
---------------------------------
Purpose: Solve the generated PDDL instances using a standard planner.
Methodology:
  - Load PDDL Domain and Problem files.
  - specificy 'pyperplan' as the engine (heuristic search).
  - output: 'data/plans/plan_S{N}.txt' + metrics.
"""
import logging
import time
import json
from pathlib import Path
from unified_planning.shortcuts import get_environment
from unified_planning.io import PDDLReader

# SETUP
logging.basicConfig(level=logging.INFO, format='👉 %(message)s')
logger = logging.getLogger("GestrixM3")

def solve_instance(domain_path, problem_path, output_dir):
    reader = PDDLReader(get_environment())
    
    try:
        # 1. Parse PDDL
        problem = reader.parse_problem(domain_path, problem_path)
        
        # 2. Select Solver (Pyperplan is a standard Python-based heuristic search planner)
        with get_environment().factory.OneshotPlanner(name='pyperplan') as planner:
            logger.info(f"Solving {problem_path.name}...")
            
            start_time = time.time()
            result = planner.solve(problem)
            end_time = time.time()
            
            duration = end_time - start_time
            
            # 3. Handle Result
            if result.status.name == 'SOLVED_SATISFICING':
                plan_len = len(result.plan.actions)
                logger.info(f"✅ Solved in {duration:.2f}s (Length: {plan_len})")
                
                # Save Plan to text file
                plan_file = output_dir / f"plan_{problem_path.stem}.txt"
                with open(plan_file, "w") as f:
                    f.write(str(result.plan))
                    
                return {
                    "instance": problem_path.name,
                    "status": "SOLVED",
                    "time": duration,
                    "length": plan_len,
                    "plan_path": str(plan_file)
                }
            else:
                logger.warning(f"❌ Failed to solve {problem_path.name}: {result.status.name}")
                return {
                    "instance": problem_path.name,
                    "status": "FAILED",
                    "time": duration,
                    "error": result.status.name
                }
                
    except Exception as e:
        logger.error(f"Crash on {problem_path.name}: {e}")
        return {"instance": problem_path.name, "status": "ERROR", "error": str(e)}

def main():
    logger.info("GESTRIX MODULE 3: BASELINE SOLVER START")
    
    # Paths
    pddl_dir = Path("data/pddl")
    domain_path = pddl_dir / "domain.pddl"
    
    plans_dir = Path("data/plans")
    plans_dir.mkdir(parents=True, exist_ok=True)
    
    # Gather Problems
    problems = sorted(pddl_dir.glob("problem_*.pddl"))
    if not problems:
        logger.error("No problem files found! Run M2 first.")
        return

    results = []
    
    # Solve Loop
    for p_file in problems:
        # Skip solving S3 if it's too huge for a laptop in 'pure python' mode
        # (Optional: remove this check if you have a fast PC)
        if "S3" in p_file.name: 
            logger.info(f"Skipping {p_file.name} for baseline (Stress Test expected to timeout in Python planner)")
            results.append({"instance": p_file.name, "status": "SKIPPED_STRESS_TEST"})
            continue
            
        res = solve_instance(domain_path, p_file, plans_dir)
        results.append(res)
        
    # Save Metrics
    with open("data/generated/baseline_metrics.json", "w") as f:
        json.dump(results, f, indent=2)
        
    logger.info("✅ MODULE 3 COMPLETE.")
    logger.info(f"   Results saved to data/generated/baseline_metrics.json")

if __name__ == "__main__":
    main()