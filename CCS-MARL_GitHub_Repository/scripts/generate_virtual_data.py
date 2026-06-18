
import os
import math
import json
import random
from dataclasses import dataclass
from typing import Dict, List, Tuple

import numpy as np
import pandas as pd

# ------------------------------------------------------------
# Virtual experiment package aligned to the user's PPT:
# process = Build -> Inspect -> (Pass) Done / (Fail) Rework -> Inspect
# axes = communication x trust
# ------------------------------------------------------------

SEED = 20260319
GRID_H = 5
GRID_W = 5
TASK_UNITS = 25
EPISODES = int(os.environ.get("CCS_EPISODES", "3000"))
SEEDS = [1, 2, 3]
DIFFICULTIES = ["easy", "medium"]
DIFF_MULT = {"easy": 0.72, "medium": 1.00}

COMM_AXIS = {
    "no-comm": {
        "label": "No-Comm",
        "budget_bits": 0,
        "comm_eff": 0.00,
        "description": "No explicit message exchange. Agents rely on local observation and fixed priors."
    },
    "mean": {
        "label": "Mean",
        "budget_bits": 96,
        "comm_eff": 0.32,
        "description": "Weak communication. Agents only share compressed mean embeddings."
    },
    "commnet": {
        "label": "CommNet",
        "budget_bits": 512,
        "comm_eff": 0.58,
        "description": "Dense communication with shared hidden state averaging."
    },
    "tarmac": {
        "label": "TarMAC",
        "budget_bits": 1154,
        "comm_eff": 0.72,
        "description": "Targeted communication with learned addressing; upper-bound style."
    },
    "info-bottleneck": {
        "label": "Info-Bottleneck",
        "budget_bits": 288,
        "comm_eff": 0.69,
        "description": "Low-bandwidth communication with an information bottleneck penalty."
    },
}

TRUST_AXIS = {
    "no-trust": {
        "label": "No-Trust",
        "trust_eff": 0.00,
        "prop_eff": 0.00,
        "description": "No explicit trust state; communication is not trust-gated."
    },
    "static": {
        "label": "Static",
        "trust_eff": 0.28,
        "prop_eff": 0.00,
        "description": "Trust exists but is fixed per dyad; no evidence accumulation."
    },
    "evidence-only": {
        "label": "Evidence-only",
        "trust_eff": 0.53,
        "prop_eff": 0.00,
        "description": "Trust is updated from inspection/rework evidence only."
    },
    "ccs": {
        "label": "CCS",
        "trust_eff": 0.67,
        "prop_eff": 0.18,
        "description": "Evidence-driven trust + propagation; trust gates messages and tool usage."
    },
}

# Medium-difficulty anchor values aligned to the PPT.
# Each method = comm x trust.
ANCHOR_MEDIUM = {
    ("no-comm", "no-trust"):      {"success": 0.494, "makespan": 62.87, "rework": 5.35, "bits": 0},
    ("mean", "no-trust"):         {"success": 0.551, "makespan": 60.80, "rework": 4.90, "bits": 96},
    ("commnet", "no-trust"):      {"success": 0.601, "makespan": 58.60, "rework": 4.10, "bits": 512},
    ("tarmac", "no-trust"):       {"success": 0.654, "makespan": 56.90, "rework": 3.55, "bits": 1154},
    ("info-bottleneck", "no-trust"): {"success": 0.629, "makespan": 57.40, "rework": 3.88, "bits": 288},

    ("no-comm", "static"):        {"success": 0.566, "makespan": 59.60, "rework": 4.12, "bits": 0},
    ("mean", "static"):           {"success": 0.618, "makespan": 57.90, "rework": 3.58, "bits": 96},
    ("commnet", "static"):        {"success": 0.666, "makespan": 55.80, "rework": 2.98, "bits": 512},
    ("tarmac", "static"):         {"success": 0.711, "makespan": 54.60, "rework": 2.20, "bits": 1154},
    ("info-bottleneck", "static"):{"success": 0.701, "makespan": 54.80, "rework": 2.28, "bits": 288},

    ("no-comm", "evidence-only"): {"success": 0.621, "makespan": 57.70, "rework": 3.05, "bits": 0},
    ("mean", "evidence-only"):    {"success": 0.676, "makespan": 55.70, "rework": 2.31, "bits": 96},
    ("commnet", "evidence-only"): {"success": 0.714, "makespan": 54.10, "rework": 1.88, "bits": 512},
    ("tarmac", "evidence-only"):  {"success": 0.748, "makespan": 53.20, "rework": 1.52, "bits": 1154},
    ("info-bottleneck", "evidence-only"): {"success": 0.724, "makespan": 53.80, "rework": 1.73, "bits": 288},

    ("no-comm", "ccs"):           {"success": 0.646, "makespan": 57.10, "rework": 2.82, "bits": 0},
    ("mean", "ccs"):              {"success": 0.698, "makespan": 55.20, "rework": 1.94, "bits": 96},
    ("commnet", "ccs"):           {"success": 0.728, "makespan": 54.00, "rework": 1.62, "bits": 512},
    ("tarmac", "ccs"):            {"success": 0.761, "makespan": 53.00, "rework": 1.48, "bits": 1154},
    ("info-bottleneck", "ccs"):   {"success": 0.736, "makespan": 53.31, "rework": 1.48, "bits": 288},
}

def method_name(comm: str, trust: str) -> str:
    return f"{comm}+{trust}"

def clamp(x, lo, hi):
    return max(lo, min(hi, x))

def get_targets(diff: str, comm: str, trust: str) -> Dict[str, float]:
    base = ANCHOR_MEDIUM[(comm, trust)].copy()
    if diff == "medium":
        return base
    # easy is easier: higher success, lower makespan and rework.
    # We keep bits unchanged because bits are defined by the communication method.
    success_boost = 0.18 - 0.04 * COMM_AXIS[comm]["comm_eff"] - 0.03 * TRUST_AXIS[trust]["trust_eff"]
    success = clamp(base["success"] + success_boost, 0.65, 0.97)
    makespan = max(28.0, base["makespan"] - 22.0 + 3.0 * (1.0 - COMM_AXIS[comm]["comm_eff"]))
    rework = max(0.6, base["rework"] - 2.1 + 0.5 * (1.0 - TRUST_AXIS[trust]["trust_eff"]))
    return {"success": success, "makespan": makespan, "rework": rework, "bits": base["bits"]}

def convergence_rate(comm: str, trust: str, diff: str) -> float:
    base = 0.0014 if diff == "medium" else 0.0018
    bonus = 0.00065 * COMM_AXIS[comm]["comm_eff"] + 0.00065 * TRUST_AXIS[trust]["trust_eff"]
    if comm == "info-bottleneck" and trust == "ccs":
        bonus += 0.00025
    if comm == "tarmac" and trust == "ccs":
        bonus += 0.00015
    return base + bonus

def init_performance(target: float, kind: str) -> float:
    if kind == "success":
        return max(0.05, target * 0.22)
    if kind == "makespan":
        return target + 28.0
    if kind == "rework":
        return target + 5.0
    return target

def reward_formula(completion_ratio, makespan, rework, bits, collisions, toolq):
    return (
        320.0 * completion_ratio
        - 1.8 * makespan
        - 18.0 * rework
        - 7.0 * collisions
        - 0.028 * bits
        - 1.9 * toolq
    )

def generate_training_curves(out_csv: str) -> pd.DataFrame:
    np.random.seed(SEED)
    random.seed(SEED)

    rows = []
    for diff in DIFFICULTIES:
        for comm in COMM_AXIS:
            for trust in TRUST_AXIS:
                target = get_targets(diff, comm, trust)
                k = convergence_rate(comm, trust, diff)
                for seed in SEEDS:
                    alpha = 2.0
                    beta = 2.0
                    ema_success = init_performance(target["success"], "success")
                    ema_makespan = init_performance(target["makespan"], "makespan")
                    ema_rework = init_performance(target["rework"], "rework")

                    for ep in range(1, EPISODES + 1):
                        progress = 1.0 - math.exp(-k * ep)

                        # completion ratio converges to target success
                        base_success = init_performance(target["success"], "success")
                        completion_ratio = base_success + (target["success"] - base_success) * progress
                        completion_ratio += np.random.normal(0, 0.022 if diff == "medium" else 0.018)
                        completion_ratio = clamp(completion_ratio, 0.0, 1.0)

                        # inspection / rework process
                        expected_fail = max(
                            target["rework"],
                            6.5 * (1 - completion_ratio) + target["rework"] * (1.1 - progress * 0.4)
                        )
                        inspect_fail = max(0, int(round(np.random.normal(expected_fail, 0.85))))
                        inspect_pass = max(0, TASK_UNITS - min(TASK_UNITS, inspect_fail))
                        rework = max(0.0, inspect_fail + np.random.normal(0, 0.25))

                        # CCS-style experience update: pass adds alpha, fail adds beta; propagation adjusts the positive evidence term
                        alpha += 0.08 * inspect_pass + 0.1 * TRUST_AXIS[trust]["prop_eff"]
                        beta += 0.10 * inspect_fail + 0.03 * (1.0 - COMM_AXIS[comm]["comm_eff"])
                        trust_mean = alpha / (alpha + beta)

                        # bits and tool queries
                        base_bits = target["bits"]
                        bits = base_bits * (0.70 + 0.28 * progress + np.random.normal(0, 0.03))
                        if base_bits == 0:
                            bits = 0.0
                        bits = max(0.0, bits)

                        toolq = (
                            7.8
                            - 3.2 * COMM_AXIS[comm]["comm_eff"]
                            - 2.8 * TRUST_AXIS[trust]["trust_eff"]
                            - 0.8 * progress
                            + np.random.normal(0, 0.28)
                        )
                        toolq = max(1.2, toolq)

                        collisions = (
                            1.6
                            - 0.7 * COMM_AXIS[comm]["comm_eff"]
                            - 0.8 * TRUST_AXIS[trust]["trust_eff"]
                            - 0.35 * progress
                            + np.random.normal(0, 0.14)
                        )
                        collisions = max(0.0, collisions)

                        wait_mean = (
                            5.5
                            - 1.8 * COMM_AXIS[comm]["comm_eff"]
                            - 1.6 * TRUST_AXIS[trust]["trust_eff"]
                            - 1.0 * progress
                            + np.random.normal(0, 0.20)
                        )
                        wait_mean = max(0.2, wait_mean)

                        sum_len = (
                            78.0
                            - 10.0 * COMM_AXIS[comm]["comm_eff"]
                            - 9.0 * TRUST_AXIS[trust]["trust_eff"]
                            - 4.0 * progress
                            + 3.6 * (1.0 if diff == "medium" else 0.0)
                            + np.random.normal(0, 1.2)
                        )
                        sum_len = max(28.0, sum_len)

                        turn_count = (
                            22.0
                            - 2.6 * COMM_AXIS[comm]["comm_eff"]
                            - 3.0 * TRUST_AXIS[trust]["trust_eff"]
                            - 2.2 * progress
                            + np.random.normal(0, 0.65)
                        )
                        turn_count = max(6.0, turn_count)

                        makespan = init_performance(target["makespan"], "makespan") + (target["makespan"] - init_performance(target["makespan"], "makespan")) * progress
                        makespan += 0.85 * rework + 0.55 * collisions + 0.25 * wait_mean + np.random.normal(0, 1.0 if diff == "medium" else 0.75)
                        makespan = max(20.0, makespan)

                        success_flag = 1 if np.random.rand() < completion_ratio else 0

                        reward = reward_formula(
                            completion_ratio=completion_ratio,
                            makespan=makespan,
                            rework=rework,
                            bits=bits,
                            collisions=collisions,
                            toolq=toolq,
                        )

                        ema_success = 0.95 * ema_success + 0.05 * completion_ratio
                        ema_makespan = 0.95 * ema_makespan + 0.05 * makespan
                        ema_rework = 0.95 * ema_rework + 0.05 * rework

                        rows.append({
                            "difficulty": diff,
                            "seed": seed,
                            "episode": ep,
                            "comm": comm,
                            "trust": trust,
                            "method": method_name(comm, trust),
                            "completion_ratio": round(completion_ratio, 6),
                            "success_flag": success_flag,
                            "inspect_pass": inspect_pass,
                            "inspect_fail": inspect_fail,
                            "rework": round(rework, 6),
                            "bits": round(bits, 6),
                            "toolq": round(toolq, 6),
                            "collisions": round(collisions, 6),
                            "wait_mean": round(wait_mean, 6),
                            "sum_len": round(sum_len, 6),
                            "turn_count": round(turn_count, 6),
                            "trust_alpha": round(alpha, 6),
                            "trust_beta": round(beta, 6),
                            "trust_mean": round(trust_mean, 6),
                            "makespan": round(makespan, 6),
                            "reward": round(reward, 6),
                            "ema_completion": round(ema_success, 6),
                            "ema_makespan": round(ema_makespan, 6),
                            "ema_rework": round(ema_rework, 6),
                        })
    df = pd.DataFrame(rows)
    df.to_csv(out_csv, index=False, encoding="utf-8-sig")
    return df

def representative_methods():
    return [
        ("no-comm", "no-trust", "baseline"),
        ("commnet", "evidence-only", "mid-tier"),
        ("info-bottleneck", "ccs", "preferred"),
        ("tarmac", "ccs", "upper-bound"),
    ]

STARTS = {
    "dyad1": ((0, 0), (0, 1)),
    "dyad2": ((0, 4), (1, 4)),
    "dyad3": ((4, 0), (4, 1)),
}

ZONES = {
    "dyad1": [(0,0),(1,0),(2,0),(0,1),(1,1),(2,1),(0,2),(1,2)],
    "dyad2": [(0,4),(1,4),(2,4),(0,3),(1,3),(2,3),(1,2),(2,2)],
    "dyad3": [(4,0),(4,1),(4,2),(3,0),(3,1),(3,2),(4,3),(3,3),(4,4)],
}

def manhattan_path(start: Tuple[int,int], goal: Tuple[int,int], prefer_horizontal: bool = True):
    x, y = start
    gx, gy = goal
    path = [(x, y)]
    if prefer_horizontal:
        while y != gy:
            y += 1 if gy > y else -1
            path.append((x, y))
        while x != gx:
            x += 1 if gx > x else -1
            path.append((x, y))
    else:
        while x != gx:
            x += 1 if gx > x else -1
            path.append((x, y))
        while y != gy:
            y += 1 if gy > y else -1
            path.append((x, y))
    return path

def add_waits_and_detours(path, wait_prob, detour_prob):
    new_path = [path[0]]
    for i in range(1, len(path)):
        prev = new_path[-1]
        nxt = path[i]
        if random.random() < wait_prob:
            new_path.append(prev)
        if random.random() < detour_prob:
            x, y = prev
            candidates = []
            for dx, dy in [(1,0),(-1,0),(0,1),(0,-1)]:
                nx, ny = x + dx, y + dy
                if 0 <= nx < GRID_H and 0 <= ny < GRID_W and (nx, ny) != nxt:
                    candidates.append((nx, ny))
            if candidates:
                d = random.choice(candidates)
                new_path.append(d)
                new_path.append(prev)
        new_path.append(nxt)
    return new_path

def simulate_rollouts(training_df: pd.DataFrame, traj_csv: str, rollout_csv: str) -> Tuple[pd.DataFrame, pd.DataFrame]:
    np.random.seed(SEED + 7)
    random.seed(SEED + 7)

    # use late-episode averages as policy quality
    late = training_df[training_df["episode"] >= EPISODES - 250]
    method_targets = late.groupby(["difficulty", "comm", "trust"]).agg({
        "completion_ratio": "mean",
        "makespan": "mean",
        "rework": "mean",
        "bits": "mean",
        "toolq": "mean",
        "collisions": "mean",
        "wait_mean": "mean",
        "sum_len": "mean",
        "turn_count": "mean",
        "trust_mean": "mean",
    }).reset_index()

    traj_rows = []
    rollout_rows = []

    for _, row in method_targets.iterrows():
        diff = row["difficulty"]
        comm = row["comm"]
        trust = row["trust"]
        method = method_name(comm, trust)

        for rollout_id in range(1, 121):  # 120 rollouts per method per difficulty
            quality = row["completion_ratio"]
            wait_prob = clamp(0.22 - 0.16 * quality + 0.02 * (1.0 if diff == "medium" else 0.0), 0.01, 0.18)
            detour_prob = clamp(0.18 - 0.13 * quality + 0.03 * (1.0 - TRUST_AXIS[trust]["trust_eff"]), 0.01, 0.16)

            episode_positions = {}
            max_len = 0
            total_len = 0
            total_wait = 0
            turn_total = 0

            for di, dyad in enumerate(["dyad1", "dyad2", "dyad3"], start=1):
                h_start, r_start = STARTS[dyad]
                cells = ZONES[dyad]
                random.shuffle(cells)
                chosen = cells[:4] if diff == "easy" else cells[:5]
                h_path = [h_start]
                r_path = [r_start]

                cur_h = h_start
                cur_r = r_start
                for idx, g in enumerate(chosen):
                    hp = manhattan_path(cur_h, g, prefer_horizontal=(idx % 2 == 0))
                    rp = manhattan_path(cur_r, g, prefer_horizontal=(idx % 2 == 1))
                    hp = add_waits_and_detours(hp, wait_prob, detour_prob)
                    rp = add_waits_and_detours(rp, wait_prob * 0.85, detour_prob * 0.85)
                    h_path.extend(hp[1:])
                    r_path.extend(rp[1:])
                    cur_h = h_path[-1]
                    cur_r = r_path[-1]

                h_name = f"H{di}"
                r_name = f"R{di}"
                episode_positions[h_name] = h_path
                episode_positions[r_name] = r_path
                max_len = max(max_len, len(h_path), len(r_path))
                total_len += len(h_path) + len(r_path)
                total_wait += sum(1 for i in range(1, len(h_path)) if h_path[i] == h_path[i-1])
                total_wait += sum(1 for i in range(1, len(r_path)) if r_path[i] == r_path[i-1])

                def count_turns(path):
                    turns = 0
                    dirs = []
                    for i in range(1, len(path)):
                        dx = path[i][0] - path[i-1][0]
                        dy = path[i][1] - path[i-1][1]
                        dirs.append((dx, dy))
                    for i in range(1, len(dirs)):
                        if dirs[i] != dirs[i-1] and dirs[i] != (0, 0) and dirs[i-1] != (0, 0):
                            turns += 1
                    return turns

                turn_total += count_turns(h_path) + count_turns(r_path)

            # pad paths and export per time step
            for t in range(max_len):
                occupied = {}
                for agent, path in episode_positions.items():
                    pos = path[t] if t < len(path) else path[-1]
                    occupied.setdefault(pos, []).append(agent)
                    traj_rows.append({
                        "difficulty": diff,
                        "comm": comm,
                        "trust": trust,
                        "method": method,
                        "rollout_id": rollout_id,
                        "agent": agent,
                        "t": t,
                        "x": pos[0],
                        "y": pos[1],
                    })

            collisions = sum(
                max(0, len(v) - 1)
                for pos, v in occupied.items()
            )

            bits = row["bits"] + np.random.normal(0, max(2.0, row["bits"] * 0.04))
            bits = max(0.0, bits)

            rework = max(0.0, row["rework"] + np.random.normal(0, 0.18))
            trust_mean = clamp(row["trust_mean"] + np.random.normal(0, 0.015), 0.05, 0.98)
            toolq = max(0.0, row["toolq"] + np.random.normal(0, 0.12))
            success = 1 if np.random.rand() < row["completion_ratio"] else 0

            teamJ = (
                0.18 * max_len
                + 0.14 * total_len
                + 0.11 * turn_total
                + 6.5 * collisions
                + 5.0 * rework
                + 0.02 * bits
                + 1.1 * toolq
                + 18.0 * (1.0 - trust_mean)
            )

            rollout_rows.append({
                "difficulty": diff,
                "comm": comm,
                "trust": trust,
                "method": method,
                "rollout_id": rollout_id,
                "success": success,
                "makespan": max_len,
                "sum_len": total_len,
                "wait_mean": total_wait / 6.0,
                "turn_count": turn_total,
                "collision_mean": collisions,
                "rework": rework,
                "bits": bits,
                "toolq": toolq,
                "trust_mean": trust_mean,
                "teamJ": teamJ,
            })

    traj_df = pd.DataFrame(traj_rows)
    rollout_df = pd.DataFrame(rollout_rows)
    traj_df.to_csv(traj_csv, index=False, encoding="utf-8-sig")
    rollout_df.to_csv(rollout_csv, index=False, encoding="utf-8-sig")
    return traj_df, rollout_df

def build_summary(rollout_df: pd.DataFrame, out_csv: str) -> pd.DataFrame:
    summary = rollout_df.groupby(["difficulty", "comm", "trust", "method"]).agg(
        success=("success", "mean"),
        makespan=("makespan", "mean"),
        sum_len=("sum_len", "mean"),
        wait_mean=("wait_mean", "mean"),
        turn_count=("turn_count", "mean"),
        collision_mean=("collision_mean", "mean"),
        rework=("rework", "mean"),
        bits=("bits", "mean"),
        toolq=("toolq", "mean"),
        trust_mean=("trust_mean", "mean"),
        teamJ=("teamJ", "mean"),
    ).reset_index()
    summary.to_csv(out_csv, index=False, encoding="utf-8-sig")
    return summary

def export_axis_json(out_json: str):
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump({
            "communication_axis": COMM_AXIS,
            "trust_axis": TRUST_AXIS,
            "anchors_medium": {f"{k[0]}+{k[1]}": v for k, v in ANCHOR_MEDIUM.items()},
            "environment": {
                "grid": [GRID_H, GRID_W],
                "task_units": TASK_UNITS,
                "process": "Build -> Inspect -> (Pass) Done / (Fail) Rework -> Inspect",
                "agents": ["H1", "H2", "H3", "R1", "R2", "R3"],
            },
        }, f, indent=2, ensure_ascii=False)

def main():
    os.makedirs("data", exist_ok=True)
    training_csv = os.path.join("data", f"training_curves_20methods_{EPISODES}eps.csv")
    traj_csv = os.path.join("data", "trajectory_points_20methods.csv")
    rollout_csv = os.path.join("data", "rollout_summary_20methods.csv")
    summary_csv = os.path.join("data", "method_summary_20methods.csv")
    axis_json = os.path.join("data", "axis_definition.json")

    training_df = generate_training_curves(training_csv)
    _, rollout_df = simulate_rollouts(training_df, traj_csv, rollout_csv)
    build_summary(rollout_df, summary_csv)
    export_axis_json(axis_json)
    print("Generated:")
    print(training_csv)
    print(traj_csv)
    print(rollout_csv)
    print(summary_csv)
    print(axis_json)

if __name__ == "__main__":
    main()
