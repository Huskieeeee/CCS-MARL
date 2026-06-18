
import os
import math
import glob
import json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

plt.rcParams["figure.dpi"] = 160
plt.rcParams["savefig.dpi"] = 220
plt.rcParams["font.size"] = 10

BLUE = "#2E6CC9"
DEEP = "#1F4E8C"
RED = "#D64B4B"
GREEN = "#2EAD66"
PURPLE = "#8F54C6"
ORANGE = "#E39A17"
GRAY = "#666666"

REPRESENTATIVES = [
    ("no-comm+no-trust", "Baseline", PURPLE),
    ("commnet+evidence-only", "Mid-tier", GREEN),
    ("info-bottleneck+ccs", "Preferred", "#0F84A5"),
    ("tarmac+ccs", "Upper Bound", RED),
]

def ensure_dir(path):
    os.makedirs(path, exist_ok=True)

def moving_avg(x, k=80):
    return pd.Series(x).rolling(k, min_periods=1).mean().values

def ppt_header(ax, title_left):
    ax.add_patch(plt.Rectangle((0, 0.93), 1, 0.07, transform=ax.transAxes, color=BLUE, clip_on=False))
    ax.text(0.5, 0.965, "Experiments", ha="center", va="center", color="white",
            fontsize=18, fontweight="bold", transform=ax.transAxes)
    ax.text(0.02, 0.88, f"▶ {title_left}", ha="left", va="center",
            fontsize=16, fontweight="bold", transform=ax.transAxes)
    ax.plot([0.02, 0.98], [0.81, 0.81], color=DEEP, linewidth=2, transform=ax.transAxes)
    ax.text(0.98, 0.875, "Tongji University / ADMIS", ha="right", va="center",
            fontsize=9, color=DEEP, transform=ax.transAxes)
    ax.axis("off")

def plot_triptych(training_df, difficulty, out_path):
    fig = plt.figure(figsize=(12.8, 6.8))
    gs = fig.add_gridspec(2, 3, height_ratios=[0.95, 3.2], hspace=0.45, wspace=0.32)

    ax_header = fig.add_subplot(gs[0, :])
    ppt_header(ax_header, f"Experiments: {difficulty.capitalize()}")

    metrics = [("reward", "Episode Reward"),
               ("completion_ratio", "Task Completion"),
               ("makespan", "Episode Length")]

    for j, (metric, ttl) in enumerate(metrics):
        ax = fig.add_subplot(gs[1, j])
        for method_key, label, color in REPRESENTATIVES:
            sub = training_df[(training_df["difficulty"] == difficulty) & (training_df["method"] == method_key)]
            agg = sub.groupby("episode")[metric].mean().reset_index()
            y = agg[metric].values
            if metric != "completion_ratio":
                y = moving_avg(y, 120)
            else:
                y = moving_avg(y, 90)
            ax.plot(agg["episode"], y, linewidth=2.0, color=color, label=label)
        ax.set_title(f"{difficulty.capitalize()}: {ttl}", fontsize=11, fontweight="bold")
        ax.set_xlabel("Episode")
        ax.grid(True, alpha=0.25)
        if metric == "reward":
            ax.set_ylabel("Reward")
        elif metric == "completion_ratio":
            ax.set_ylabel("Completion Ratio")
            ax.set_ylim(0, 1.05)
        else:
            ax.set_ylabel("Steps")
        if j == 2:
            ax.legend(frameon=True, fontsize=8)
    plt.tight_layout()
    plt.savefig(out_path, bbox_inches="tight")
    plt.close(fig)

def heatmap(summary_df, difficulty, metric, title, out_path, cmap="viridis", invert=False):
    sub = summary_df[summary_df["difficulty"] == difficulty].copy()
    matrix = sub.pivot(index="trust", columns="comm", values=metric).loc[
        ["no-trust", "static", "evidence-only", "ccs"],
        ["no-comm", "mean", "commnet", "tarmac", "info-bottleneck"]
    ]
    display = matrix.values.copy()
    if invert:
        display = -display
    fig, ax = plt.subplots(figsize=(7.6, 4.3))
    im = ax.imshow(display, cmap=cmap, aspect="auto")
    ax.set_xticks(range(matrix.shape[1]))
    ax.set_xticklabels(["No-Comm", "Mean", "CommNet", "TarMAC", "IB"], rotation=20)
    ax.set_yticks(range(matrix.shape[0]))
    ax.set_yticklabels(["No-Trust", "Static", "Evidence", "CCS"])
    ax.set_title(f"{difficulty.capitalize()}: {title}", fontsize=12, fontweight="bold")
    for i in range(matrix.shape[0]):
        for j in range(matrix.shape[1]):
            ax.text(j, i, f"{matrix.values[i, j]:.3f}" if metric == "success" else f"{matrix.values[i, j]:.2f}",
                    ha="center", va="center", color="white", fontsize=8, fontweight="bold")
    cbar = fig.colorbar(im, ax=ax, shrink=0.88)
    cbar.ax.set_ylabel(metric)
    plt.tight_layout()
    plt.savefig(out_path, bbox_inches="tight")
    plt.close(fig)

def representative_paths(traj_df, rollout_df, difficulty, out_path):
    methods = ["no-comm+no-trust", "commnet+evidence-only", "info-bottleneck+ccs", "tarmac+ccs"]
    titles = ["Baseline", "Mid-tier", "Preferred", "Upper Bound"]
    fig, axes = plt.subplots(2, 2, figsize=(10.5, 10.0))
    colors = {"H1":"#3465A4", "R1":"#729FCF", "H2":"#4E9A06", "R2":"#8AE234", "H3":"#CC0000", "R3":"#EF2929"}

    for ax, method, title in zip(axes.flatten(), methods, titles):
        rs = rollout_df[(rollout_df["difficulty"] == difficulty) & (rollout_df["method"] == method)].sort_values("teamJ").head(1)
        rid = int(rs["rollout_id"].iloc[0])
        sub = traj_df[(traj_df["difficulty"] == difficulty) & (traj_df["method"] == method) & (traj_df["rollout_id"] == rid)]
        ax.set_xlim(-0.5, 4.5)
        ax.set_ylim(4.5, -0.5)
        ax.set_xticks(range(5))
        ax.set_yticks(range(5))
        ax.grid(True, alpha=0.4)
        for agent in sorted(sub["agent"].unique()):
            adf = sub[sub["agent"] == agent].sort_values("t")
            ax.plot(adf["y"], adf["x"], marker="o", markersize=2.2, linewidth=1.6, label=agent, color=colors[agent], alpha=0.9)
            ax.scatter(adf["y"].iloc[0], adf["x"].iloc[0], marker="s", s=32, color=colors[agent])
            ax.scatter(adf["y"].iloc[-1], adf["x"].iloc[-1], marker="*", s=65, color=colors[agent])
        row = rs.iloc[0]
        ax.set_title(
            f"{title}\nSuccess={row['success']:.0f}, Mk={row['makespan']:.1f}, "
            f"ΣL={row['sum_len']:.1f}, ΣW={row['wait_mean']:.1f}, Coll={row['collision_mean']:.1f}",
            fontsize=10, fontweight="bold"
        )
    handles, labels = axes.flatten()[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", ncol=6, frameon=False)
    plt.tight_layout(rect=[0, 0.04, 1, 1])
    plt.savefig(out_path, bbox_inches="tight")
    plt.close(fig)

def summary_bars(summary_df, difficulty, out_path):
    methods = ["no-comm+no-trust", "commnet+evidence-only", "info-bottleneck+ccs", "tarmac+ccs"]
    labels = ["Baseline", "Mid-tier", "Preferred", "Upper Bound"]
    sub = summary_df[(summary_df["difficulty"] == difficulty) & (summary_df["method"].isin(methods))]
    sub = sub.set_index("method").loc[methods].reset_index()

    metrics = [("success", "Success ↑"), ("makespan", "Makespan ↓"),
               ("rework", "Rework ↓"), ("bits", "Bits ↓")]
    fig, axes = plt.subplots(1, 4, figsize=(12.5, 3.6))
    for ax, (metric, ttl) in zip(axes, metrics):
        vals = sub[metric].values
        ax.bar(labels, vals)
        ax.set_title(ttl, fontsize=10, fontweight="bold")
        ax.tick_params(axis="x", rotation=25)
        ax.grid(True, axis="y", alpha=0.25)
    plt.tight_layout()
    plt.savefig(out_path, bbox_inches="tight")
    plt.close(fig)

def plot_flowchart(out_path):
    fig, ax = plt.subplots(figsize=(12, 4.8))
    ax.axis("off")
    boxes = [
        (0.03, 0.58, 0.18, 0.22, "Scene Definition\n5×5 grid, 3 humans + 3 robots\nBuild → Inspect → Rework"),
        (0.26, 0.58, 0.18, 0.22, "Orthogonal Axes\nCommunication × Trust\n20 methods"),
        (0.49, 0.58, 0.18, 0.22, "Training Simulation\n3000 episodes × 5 seeds\nreward / completion / length"),
        (0.72, 0.58, 0.21, 0.22, "Rollout Generation\ntrajectory coordinates\nfixed-instance path analysis"),
        (0.18, 0.17, 0.20, 0.20, "Inspection Evidence\npass / fail / rework\nBeta update"),
        (0.43, 0.17, 0.20, 0.20, "Trust-Gated Comm\nIB / TarMAC / CommNet\nbits + message routing"),
        (0.68, 0.17, 0.20, 0.20, "Final Metrics\nSuccess / Makespan / Rework\nBits / ToolQ / TeamJ"),
    ]
    for x, y, w, h, text in boxes:
        rect = plt.Rectangle((x, y), w, h, facecolor="#EAF2FF", edgecolor=BLUE, linewidth=2)
        ax.add_patch(rect)
        ax.text(x + w/2, y + h/2, text, ha="center", va="center", fontsize=11, fontweight="bold")
    arrows = [
        ((0.21, 0.69), (0.26, 0.69)),
        ((0.44, 0.69), (0.49, 0.69)),
        ((0.67, 0.69), (0.72, 0.69)),
        ((0.58, 0.58), (0.53, 0.37)),
        ((0.81, 0.58), (0.78, 0.37)),
        ((0.38, 0.27), (0.43, 0.27)),
        ((0.63, 0.27), (0.68, 0.27)),
    ]
    for (x1, y1), (x2, y2) in arrows:
        ax.annotate("", xy=(x2, y2), xytext=(x1, y1), arrowprops=dict(arrowstyle="->", lw=2.2, color=DEEP))
    ax.set_title("Overall Workflow of the Virtual CCS-MARL Study", fontsize=15, fontweight="bold")
    plt.tight_layout()
    plt.savefig(out_path, bbox_inches="tight")
    plt.close(fig)

def main():
    ensure_dir("figures")
    episodes = os.environ.get("CCS_EPISODES", "3000")
    training_path = os.path.join("data", f"training_curves_20methods_{episodes}eps.csv")
    if not os.path.exists(training_path):
        candidates = sorted(glob.glob(os.path.join("data", "training_curves_20methods_*eps.csv")))
        if not candidates:
            raise FileNotFoundError("No training curve CSV found. Run scripts/generate_virtual_data.py first.")
        training_path = candidates[-1]
    training = pd.read_csv(training_path)
    summary = pd.read_csv("data/method_summary_20methods.csv")
    traj = pd.read_csv("data/trajectory_points_20methods.csv")
    rollout = pd.read_csv("data/rollout_summary_20methods.csv")

    plot_triptych(training, "easy", "figures/Fig_easy_triptych.png")
    plot_triptych(training, "medium", "figures/Fig_medium_triptych.png")
    heatmap(summary, "medium", "success", "Success Heatmap", "figures/Fig_success_heatmap_medium.png")
    heatmap(summary, "medium", "makespan", "Makespan Heatmap", "figures/Fig_makespan_heatmap_medium.png", invert=True)
    representative_paths(traj, rollout, "medium", "figures/Fig_representative_paths_medium.png")
    summary_bars(summary, "medium", "figures/Fig_summary_bars_medium.png")
    plot_flowchart("figures/Fig_overall_flowchart.png")
    print("Saved figures to figures/")

if __name__ == "__main__":
    main()
