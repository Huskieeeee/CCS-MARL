# Storyline Memo for the Entire Project

## 1. One-Sentence Story

This project studies how a mixed team of three humans and three robots can complete construction-style work more reliably when communication is bandwidth-limited and trust is updated from quality evidence, and it explains the performance gain through trajectories rather than only final scores.

## 2. Why This Problem Is Worth Studying

The work begins from a realistic observation: mixed human-robot teams do not fail only because paths are long. They fail because coordination breaks down, communication is either insufficient or wasteful, quality problems trigger rework, and humans adjust their willingness to rely on robots after repeated success or failure. A research problem that ignores these mechanisms will be easy to optimize but hard to defend academically.
The project therefore reframes the scenario from simple path planning to closed-loop collaborative work. This reframing is the key intellectual move of the entire study. Once work quality, inspection, and rework are included, trust is no longer an abstract psychological add-on; it becomes a variable that can shape whether future information and robotic actions are relied upon.

## 3. What the Core Scientific Question Is

The central question is not whether communication helps, or whether trust matters, because the literature already suggests that both are important. The real question is how they interact under operational constraints. More specifically: when bandwidth is limited and inspection outcomes continually generate evidence about reliability, what form of coordination gives the best balance among success, efficiency, rework burden, communication cost, and interpretability?

## 4. How the Story Progresses in the Paper

The paper should progress in a strict causal order. First, it explains the real-world motivation and identifies the literature gap: previous work often studies communication, trust, or path efficiency separately. Second, it defines a virtual but structurally faithful environment where these mechanisms can be studied together. Third, it introduces the two axes of comparison: communication and trust. Fourth, it explains how process data are generated over many episodes. Fifth, it derives trajectory-level metrics from rollout coordinates. Sixth, it uses those metrics to argue not only that one method is better, but why it is better.

## 5. What Makes the Virtual Scenario Academically Legitimate

A virtual scenario is legitimate here because the purpose is mechanism isolation. The 5 x 5 grid is not a claim that real construction sites are simple. It is a scientific device that makes the role of communication, trust, and rework visible. The environment is small enough to interpret and large enough to generate congestion, path conflict, delayed inspection, and rework loops. In other words, the scenario is simplified in geometry but complete in decision structure.

## 6. What Each Component Contributes to the Story

The communication axis contributes the question of information efficiency. The trust axis contributes the question of adaptive reliance. The Build-Inspect-Rework loop contributes observable evidence. The rollout trajectories contribute interpretability. The final result tables contribute comparison. Together, these components form a complete research narrative rather than a collection of disconnected experiments.

## 7. What the Main Claim Should Sound Like

The strongest academically defensible claim is not that the proposed method wins every metric. The strongest claim is that communication and trust are complementary, that low-bandwidth trust-gated coordination is the most attractive deployment regime, and that the advantage can be explained by fewer waits, fewer conflicts, less rework, and more calibrated reliance. This claim is stronger because it is mechanistic, not merely numerical.

## 8. What Figures Are Needed

A paper or presentation based on this storyline should include: an overall flowchart; an environment-plus-quality-loop figure; learning curves for representative methods; heatmaps across the two axes; representative path visualizations; and a summary bar chart for the main metrics. Each figure should answer one question only. The flowchart answers 'what is the pipeline'; the environment figure answers 'what is the task'; the heatmaps answer 'where do gains come from'; and the trajectory figure answers 'why is the preferred method better'.

## 9. How to Explain the Preferred Method in One Paragraph

The preferred method, Info-Bottleneck plus CCS, should be introduced as the operational compromise between two extremes. On one side lies the weak baseline, which has neither explicit trust nor effective coordination. On the other side lies the high-bandwidth upper bound, which communicates aggressively and can perform well but at substantial message cost. The preferred method keeps communication selective and compressive, while using trust updated from inspection evidence to decide how strongly shared information and robotic actions should be relied upon. That is why it is both practically meaningful and theoretically coherent.

## 10. Closing Narrative

The project tells a clean story: mixed human-robot collaboration should be studied as closed-loop work rather than pure navigation; quality evidence should be converted into dynamic trust; trust should regulate communication and reliance; and the resulting gains should be demonstrated through trajectories as well as summary metrics. If this storyline is kept stable, the paper, the experiments, and the visuals will reinforce one another instead of drifting apart.
