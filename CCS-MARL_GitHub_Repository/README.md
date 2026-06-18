# CCS-MARL

Construction Coordination with Scenario-aware Multi-Agent Reinforcement Learning (CCS-MARL)

Repository URL: <https://github.com/Huskieeeee/CCS-MARL>

This repository contains the reproducibility scripts and lightweight artifacts for the CCS-MARL study. The code generates a virtual construction-coordination benchmark, produces training and rollout data, and recreates the main diagnostic figures used for the manuscript revision.

## What CCS-MARL models

CCS-MARL is a construction-oriented coordination framework for mixed human-machine dyads. The virtual benchmark abstracts a construction process in which agents coordinate movement, work execution, inspection, rework, communication, and collision-sensitive reservations.

The process loop is:

```text
Build -> Inspect -> (Pass) Done / (Fail) Rework -> Inspect
```

The benchmark is organized around two experimental axes:

- Communication axis: `no-comm`, `mean`, `commnet`, `tarmac`, `info-bottleneck`
- Experience / trust axis: `no-trust`, `static`, `evidence-only`, `ccs`

The deployment-oriented preferred configuration is `info-bottleneck+ccs`; the high-bandwidth upper-bound configuration is `tarmac+ccs`.

## Repository structure

```text
CCS-MARL/
├── README.md
├── requirements.txt
├── scripts/
│   ├── generate_virtual_data.py
│   ├── plot_results.py
│   └── run_all.py
├── data/
│   ├── README.md
│   ├── axis_definition.json
│   ├── key_results_medium.csv
│   └── method_summary_20methods.csv
├── figures/
│   └── README.md
└── docs/
    ├── overall_storyline_and_design.md
    ├── work_storyline_detailed.md
    └── repository_upload_guide.md
```

Generated large CSV files are intentionally not committed by default. They can be regenerated locally using the scripts below.

## Quick start

### Linux / macOS

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python scripts/run_all.py
```

### Windows PowerShell

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python scripts\run_all.py
```

The command creates or refreshes:

```text
data/training_curves_20methods_<EPISODES>eps.csv
data/trajectory_points_20methods.csv
data/rollout_summary_20methods.csv
data/method_summary_20methods.csv
data/axis_definition.json
figures/*.png
```

For a fast smoke test, reduce the episode count:

```bash
CCS_EPISODES=300 python scripts/run_all.py
```

On Windows PowerShell:

```powershell
$env:CCS_EPISODES="300"
python scripts\run_all.py
```

## Main generated tables

- `method_summary_20methods.csv`: method-level rollout summary over the communication axis and CCS axis.
- `rollout_summary_20methods.csv`: fixed-instance rollout-level metrics.
- `trajectory_points_20methods.csv`: agent trajectories with time-step coordinates.
- `training_curves_20methods_<EPISODES>eps.csv`: training-process curves for 20 configurations, 3 seeds, and 2 difficulty levels.

## Main generated figures

- `Fig_easy_triptych.png`: learning curves under easy difficulty.
- `Fig_medium_triptych.png`: learning curves under medium difficulty.
- `Fig_success_heatmap_medium.png`: success heatmap across the two axes.
- `Fig_makespan_heatmap_medium.png`: makespan heatmap across the two axes.
- `Fig_representative_paths_medium.png`: representative trajectory comparison.
- `Fig_summary_bars_medium.png`: key scalar metric comparison.
- `Fig_overall_flowchart.png`: workflow diagram for the virtual CCS-MARL benchmark.

## Notes on interpretation

This repository provides the reproducibility artifact for the virtual benchmark and paper figures. It is not a claim that every number is produced by a full physical-site deployment. The scripts are intended to make the benchmark logic, metric definitions, and figure-generation process auditable and reusable.

For the manuscript submission, cite the repository as:

```text
https://github.com/Huskieeeee/CCS-MARL
```
