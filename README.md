 Gestrix: Lightweight Neuro-Symbolic Mission Repair for Adversarial Satellite Autonomy

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/release/python-390/)
[![Status: Research](https://img.shields.io/badge/Status-Research_Prototype-red)]()

 **Official Repository for the Paper:** "Lightweight Neuro-Symbolic Mission Repair for Adversarial Satellite Autonomy"

##  Overview

**Gestrix** is a neuro-symbolic planning framework designed to ensure satellite mission resilience against adversarial temporal perturbations (cyber-attacks that corrupt mission schedules).

Traditional symbolic planners (PDDL) are brittle; they fail when constraints are logically invalidated. Pure Neural Networks (LLMs) are creative but hallucinate physically impossible trajectories. **Gestrix** bridges this gap using a **"Propose-and-Verify"** architecture:

1.  **Neural Layer (Ollama):** A local Large Language Model acts as a heuristic generator, proposing new "geometric opportunities" when the original plan fails.
2.  **Symbolic Layer (PDDL):** Validates logical consistency and task dependencies.
3.  **Physics Grounding (SGP4):** A rigorous orbital mechanics engine ensures every proposed action is physically possible.

## ⚠️ The Threat Model: "Smart Nuke"

This repository includes the implementation of the **"Smart Nuke"** attack vector. Unlike random noise, this algorithm targets the `access_window` parameters in a mission plan.

* **Attack Vector:** Temporal Phase Shifting ($\Delta t$).
* **Mechanism:** Shifts valid observation windows to times when the target is geometrically obscured (Elevation < 0°).
* **Impact:** Causes standard PDDL solvers to report `Goal Unreachable` and freeze (Denial of Service).

##  Repository Structure

```bash
Gestrix-Satellite-Repair/
├── data/
│   ├── tle_data/          # Two-Line Element sets for simulation
│   ├── gestrix_10_logs/   # Raw logs from the 10-trial benchmark
│   └── targets.csv        # Coordinates for Berlin, Sydney, Singapore, etc.
├── pddl/
│   ├── domain.pddl        # Satellite mission domain definition
│   └── problem_template.pddl
├── scripts/
│   ├── smart_nuke.py      # Adversarial attack algorithm
│   ├── sgp4_validator.py  # Physics grounding engine
│   └── neural_repair.py   # Ollama integration script
├── README.md
└── requirements.txt
