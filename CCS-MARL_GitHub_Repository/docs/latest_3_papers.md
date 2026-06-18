
# 最新三篇高度相关论文（可检索）

## 1. Yoshida et al. (2025)
**A multi-user multi-robot multi-goal multi-device human-robot interaction manipulation benchmark**  
Frontiers in Robotics and AI, 2025.

### 为什么相关
这篇文章最贴近本文“多人 + 多机器人 + 可复现实验平台”的需求。它提出了 M4Bench，核心价值在于给多用户、多机器人、多目标、多设备的人机交互实验提供了一个标准化 benchmark。对于本文来说，它强化了“为什么必须用虚拟场景做可复现验证”的论证。

### 可借鉴点
- 用 benchmark 思维组织人机协作实验；
- 统一记录 task completion 等 HRI 指标；
- 强调 multi-user / multi-robot 不同于普通单用户单机器人。

---

## 2. Liu et al. (2025)
**A multi-agent mutual trust evaluation and regulation mechanism for human-robot-XR collaborative assembly system**  
Computers & Industrial Engineering, 2025.

### 为什么相关
这篇文章直接面向 human-robot-XR collaborative assembly，而且把 Agent_H、Agent_R、Agent_C 三类主体放进同一个多智能体系统里建模，强调 trust 作为可嵌入生产决策的核心信号。这和本文“信任不是附属解释，而是进入通信门控和协作决策”的主张高度一致。

### 可借鉴点
- trust 直接进入决策；
- trust 不是单向评分，而是可调节信号；
- assembly 场景和本文的施工抽象场景在逻辑上高度相通。

---

## 3. Alzahrani and Ahmad (2025)
**Optimising Human Trust in Robots: A Reinforcement Learning Approach**  
Proceedings of the 2025 ACM/IEEE International Conference on Human-Robot Interaction.

### 为什么相关
这篇文章的价值在于：它明确把“trust optimization”与“reinforcement learning”绑定，而不是只看任务性能。虽然任务环境更简单，但它说明了 RL 不仅可以优化 task reward，也可以优化 trust calibration，这对本文把 trust 纳入策略闭环提供了直接支持。

### 可借鉴点
- trust-aware RL 的论证切口；
- 说明 trust 可以被主动调节，而不是被动观测；
- 强调“只追求 performance 不够”。

---

## 如何在本文里使用这三篇
- **Yoshida et al. 2025**：放在 benchmark / 场景构建段落，说明多用户多机器人虚拟平台的重要性。
- **Liu et al. 2025**：放在 trust-aware assembly / XR-assisted collaboration 段落，说明 trust 进入决策是新趋势。
- **Alzahrani and Ahmad 2025**：放在 trust-aware RL 段落，说明 RL 已经开始从单纯 task optimization 走向 trust optimization。
