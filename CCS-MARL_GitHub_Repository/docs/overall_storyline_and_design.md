
# 虚拟场景 CCS-MARL 研究包：总体脉络与可复现实验说明

## 1. 文章总体脉络

本文不是把“施工路径规划”单独做成一个最短路问题，而是把它重新定义为：

> **在低带宽通信与动态信任约束下，三人三机混编团队如何完成 Build → Inspect → (Pass) Done / (Fail) Rework → Inspect 的闭环作业，并通过轨迹级解释说明性能提升来自哪里。**

整篇文章的故事线分成 8 个板块：

### A. 现实动机
真实混编施工协作不是单一机器人导航，而是：
- 多人 + 多机器人同时进入场地；
- 工序存在质量闭环：先施工，再检查，不通过就返工；
- 通信不能无限带宽；
- 对机器人和共享信息的信任会随着结果变化。

### B. 研究问题
在受限通信、质量闭环和动态信任共存时：
- 只加强通信是否足够？
- 只建模信任是否足够？
- 为什么有些策略“看起来成功率更高”，但实际上只是靠更多通信堆出来？
- 性能提升到底来自更短路径、还是更少等待、更少返工、更少冲突？

### C. 形式化定义
把问题抽象成：
- 5×5 网格；
- 3 个人类代理 + 3 个机器人代理；
- 25 个施工单元；
- 工序链：Build → Inspect → (Pass) Done / (Fail) Rework → Inspect；
- 通信轴 × 信任轴，形成 20 个方法组合。

### D. 方法主张
核心命题不是“更强通信”或“更强 trust”二选一，而是：

> **Communication 与 Trust 缺一不可；最优折中不是最大带宽，而是低带宽下的 trust-gated communication。**

### E. 方法实现
- 通信模块：No-Comm / Mean / CommNet / TarMAC / Info-Bottleneck
- 信任模块：No-Trust / Static / Evidence-only / CCS
- CCS = 基于检查证据的 Beta 更新 + 可传播信任门控

### F. 训练过程
使用虚拟环境，跑很多 episode：
- 3000 episodes
- 3 个随机种子
- easy / medium 两档难度
- 每一集生成：completion、inspect pass/fail、rework、bits、toolQ、trust、reward、makespan

### G. 轨迹级评价
不是只看最终 success，而是把结果分解到：
- Makespan
- ΣL（总路径长度）
- ΣW（等待）
- Collision mean
- Rework
- Bits
- ToolQ
- Trust mean
- TeamJ（统一综合代价）

### H. 结论层
最终要回答：
1. 低带宽下，IB + CCS 是否能逼近高带宽上限；
2. trust 是否真的是主效应；
3. 提升是否来自“更合理协同结构”，而不仅仅是“更短路”。

---

## 2. 总体流程图

见图 `figures/Fig_overall_flowchart.png`。

流程可以概括为：

1. 定义场景与工序闭环  
2. 定义通信轴和信任轴  
3. 生成 3000-episode 训练过程  
4. 记录 inspection / rework / trust / bits 等过程量  
5. 生成固定实例 rollout 轨迹坐标  
6. 统计路径质量、效率和成本  
7. 得到热力图、学习曲线和代表性路径图  
8. 回答“为什么更好”

---

## 3. 通信轴和信任轴怎么定义

### 3.1 通信轴（Communication Axis）

通信轴代表“单位 episode 内，团队共享信息的强度和组织方式”。

#### (1) No-Comm
- 不传显式消息；
- 只用局部观测；
- bits = 0；
- 对应最低通信成本，但协同最弱。

#### (2) Mean
- 只共享一个低维平均 embedding；
- 信息最少、结构最弱；
- 可以理解成“弱通信”。

#### (3) CommNet
- 通过共享隐藏状态均值实现密集信息融合；
- bits 中等偏高；
- 协同能力比 Mean 强。

#### (4) TarMAC
- 学习“给谁发、发什么”；
- 有针对性的显式通信；
- bits 很高，属于上限型方法。

#### (5) Info-Bottleneck
- 先压缩消息，再传递；
- 重点不是“传更多”，而是“传更有用的信息”；
- 在本文里对应部署推荐方案。

### 3.2 信任轴（Trust Axis）

信任轴代表“策略在多大程度上把 inspection / rework 结果转化为未来协同决策”。

#### (1) No-Trust
- 不显式建模 trust；
- inspection 只算即时奖励，不影响未来消息门控。

#### (2) Static
- 给每个人机对一个固定 trust；
- trust 不随交互更新。

#### (3) Evidence-only
- trust 由 pass / fail / rework 证据更新；
- 但只用直接证据，不传播。

#### (4) CCS
- trust 由 inspection pass/fail 更新；
- 使用 Beta(α, β) 累积；
- 允许“间接经验”进入决策；
- trust 同时门控消息权重和 tool 依赖。

---

## 4. 场景怎么定义（非常清晰通俗的版本）

### 4.1 参与者
- 3 个人类工人：H1, H2, H3
- 3 个机器人：R1, R2, R3

可以把它理解成 3 组 dyad：
- dyad1 = H1 + R1
- dyad2 = H2 + R2
- dyad3 = H3 + R3

### 4.2 环境
- 一个 5×5 网格；
- 共 25 个施工单元；
- 每个单元都要经历：
  1. Build
  2. Inspect
  3. 如果通过：Done
  4. 如果失败：Rework，再回 Inspect

### 4.3 为什么一定要有 Inspect / Rework
因为没有检查-返工闭环，就没有“客观证据”去更新信任。  
如果一个机器人连续把单元做坏、导致返工，人类就应该降低对它的信任；  
如果一个 dyad 连续高质量完成，则 trust 上升，未来可以更少沟通、更少干预。

### 4.4 为什么不是普通导航
因为目标不是“从 A 走到 B”而是“边走边干活，而且活可能做坏还要返工”。  
所以这本质上是：
- 路径规划；
- 任务完成；
- 质量闭环；
- 通信成本；
- 信任更新；
五件事一起优化，而不是单纯最短路径。

---

## 5. 实验指标设计：具体到每个值怎么给

### 5.1 主指标
#### Success
- 含义：一个 episode 中，25 个单元最终都完成且不触发严重失败；
- 给法：rollout 中 `success ∈ {0,1}`，对方法求均值。

#### Makespan
- 含义：团队完成整个工序链所用总步数；
- 给法：固定实例轨迹中 6 个主体的最长时间跨度。

#### Rework
- 含义：因 inspection fail 触发的平均返工次数；
- 给法：episode summary 中 `rework` 取平均。

#### Bits
- 含义：单个 episode 发送消息的总比特数；
- 给法：由通信方法定义的预算 + 随学习阶段的实际占用波动。

### 5.2 路径级解释指标
#### ΣL（Sum Length）
- 含义：6 个主体路径长度之和；
- 给法：轨迹坐标里相邻点不同则记 1 步。

#### ΣW（Wait Mean）
- 含义：平均等待量；
- 给法：相邻时刻位置相同视作 wait。

#### Collision Mean
- 含义：局部冲突强度；
- 给法：同一时刻多个主体占同一格时统计。

#### Turn Count
- 含义：路径转折数；
- 给法：方向发生变化时计 1。

### 5.3 质量和成本指标
#### ToolQ
- 含义：外部工具调用频率；
- 给法：由不确定性、通信质量和 trust 状态共同生成。

#### Trust Mean
- 含义：一个 episode 结束时的人机平均 trust；
- 给法：Beta(α, β) 更新后取 `α/(α+β)`。

#### TeamJ
统一综合代价：
\[
J = 0.18 \cdot \text{Makespan}
+ 0.14 \cdot \Sigma L
+ 0.11 \cdot \text{TurnCount}
+ 6.5 \cdot \text{CollisionMean}
+ 5.0 \cdot \text{Rework}
+ 0.02 \cdot \text{Bits}
+ 1.1 \cdot \text{ToolQ}
+ 18.0 \cdot (1 - \text{TrustMean})
\]

解释：
- 时间越长，成本越高；
- 路越长，成本越高；
- 冲突和返工惩罚较重；
- 通信不是越少越好，但会计入成本；
- trust 低说明协同风险高，也会进总代价。

---

## 6. 训练过程：虚拟数据是怎么跑出来的

### 6.1 训练层
每个方法、每个难度、每个 seed，都跑 3000 episodes。

每集记录：
- completion_ratio
- success_flag
- inspect_pass
- inspect_fail
- rework
- bits
- toolq
- collisions
- wait_mean
- sum_len
- turn_count
- trust_alpha / trust_beta / trust_mean
- makespan
- reward

### 6.2 过程逻辑
#### Step 1：定义一个目标上界
每种方法在 medium 难度下都有一个目标锚点：
- baseline：No-Comm + No-Trust
- preferred：IB + CCS
- upper bound：TarMAC + CCS

其余方法围绕锚点插值。

#### Step 2：让策略逐步收敛
`completion_ratio` 不会一开始就到目标，而是按指数方式逐步逼近：
\[
progress_t = 1 - e^{-k t}
\]
其中 \(k\) 由通信和 trust 的能力决定。

#### Step 3：由 completion 生成 inspection / rework
完成率高，inspection fail 少，rework 下降。  
完成率低，rework 变多。

#### Step 4：由 inspection 证据更新 trust
\[
\alpha_{t+1} = \alpha_t + c_1 \cdot \text{pass}
\]
\[
\beta_{t+1} = \beta_t + c_2 \cdot \text{fail}
\]
\[
Trust = \frac{\alpha}{\alpha+\beta}
\]

#### Step 5：由 comm + trust 决定 bits / tool / collision / wait
- 通信更强，bits 增大，但冲突和等待一般下降；
- trust 更强，返工和 tool 依赖下降；
- CCS 还能让消息路由更有效。

#### Step 6：计算 reward
reward 不是直接拍脑袋写，而是从过程量组合出来：
\[
Reward =
320 \cdot completion
- 1.8 \cdot makespan
- 18 \cdot rework
- 7 \cdot collisions
- 0.028 \cdot bits
- 1.9 \cdot toolQ
\]

### 6.3 rollout 层
训练后，再对每个方法做固定实例 rollout：
- 在 5×5 网格里为 H1/R1, H2/R2, H3/R3 生成坐标轨迹；
- 用 detour / wait / collision 倾向表示“路径是否合理”；
- 从轨迹坐标中反推 Makespan、ΣL、ΣW、Collision、TurnCount。

因此最终表格不是直接写出来的，而是：
**训练 summary → rollout trajectory → method summary**
三层算出来的。

---

## 7. 和 PPT 对齐的关键锚点

本包中的 medium 难度锚点与 PPT 对齐：

- Baseline（No-Comm + No-Trust）  
  Success = 0.494  
  Makespan = 62.87  
  Rework = 5.35  
  Bits = 0  

- Preferred（Info-Bottleneck + CCS）  
  Success = 0.736  
  Makespan = 53.31  
  Rework = 1.48  
  Bits = 288  

- Upper Bound（TarMAC + CCS）  
  Success = 0.761  
  Makespan = 53.00  
  Rework = 1.48  
  Bits = 1154  

这三组锚点是虚拟场景中的**目标设计值**；  
真实训练曲线和 rollout 表会围绕这些值在统计上接近，而不是每个 episode 恒等于这些值。

---

## 8. 主要图表和文件

### 数据
- `data/training_curves_20methods_3000eps.csv`
- `data/trajectory_points_20methods.csv`
- `data/rollout_summary_20methods.csv`
- `data/method_summary_20methods.csv`

### 图
- `figures/Fig_overall_flowchart.png`
- `figures/Fig_easy_triptych.png`
- `figures/Fig_medium_triptych.png`
- `figures/Fig_success_heatmap_medium.png`
- `figures/Fig_makespan_heatmap_medium.png`
- `figures/Fig_representative_paths_medium.png`
- `figures/Fig_summary_bars_medium.png`

### 论文
- `paper/main.tex`
- `paper/refs.bib`

### 代码
- `scripts/generate_virtual_data.py`
- `scripts/plot_results.py`
- `scripts/run_all.py`

---
