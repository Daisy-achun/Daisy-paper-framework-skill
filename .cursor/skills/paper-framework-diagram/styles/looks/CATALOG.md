# Look catalog（设计语法反推 · 公开包无裁切图）

**必读：** [`../CORPUS_LEARNED.md`](../CORPUS_LEARNED.md)（共享语法 + 设计思路/风格提示词）  
**附图：** 仅使用**用户当次**提供的论文图；仓库内不附第三方 Fig 裁切（见 `../refs_real/README.md`）。

> **举例偏差：** 文字举例偏 VLM / Agent，但不等于 skill 只服务大模型。  
> **先看图结构，再看领域词。** 非 LLM 论文走下方「结构优先」表；大模型信号只是快捷入口。

---

## 决策面：只认核心 8（不要扫全家桶）

Agent **每篇 Method 只锁定 1 套** `composition × 核心 look`。  
近义 look 降为**别名**：落笔时可打开同族别名 `LOOK.md` 取更贴语料的细节。

| 核心 id | 一句话 | 同族别名（落笔细化） | 语料抓手 |
|---------|--------|----------------------|----------|
| `agent-panel` | 推理/控制壳 + Tools 浮层 + 轨迹 | `dual-agent-split`, `retrieval-augment` | cream panel, Think-Call-Obs, Tools float |
| `rl-grpo-chain` | 组采样 / 奖励公式 / 样本奖励 | `sample-card-iclr` | group cards, GRPO loop, face chips |
| `stage-band-pastel` | 多 Stage 色带壳 | `sidebar-stage`, `curriculum-stack`, `stage-band` | tiered stages, dashed shells, mint 🔥 |
| `dual-modality-gradient` | 双塔汇合 + ❄/🔥（不限模态名） | `frozen-encoder-rail`, `encoder-lora-rail` | two-stream merge, snowflake rail |
| `modular-pastel-stack` | 功能色模块 + Nx / 残差 | `method-overview-flat`, `compact-column` | pastel ops, central backbone, P1..Pn |
| `paradigm-compare` | 左右/多范式对比 | — | dashed divider, a vs b |
| `benchmark-dense` | 构建&评测双面板 | — | logo wall, nested QC（确认真是框架） |
| `method-overview-flat` | 中央骨干兜底 | `taxonomy-infographic`（仅真 taxonomy） | central hub, flat pastel |

可用 composition（现有包）：`atar-agent` · `dual-stream` · `network-rail` · `veritas-iclr`。  
各 look 细则：`styles/looks/<id>/LOOK.md`。

---

## 使用顺序

1. 读 Method → 先归类 **图结构**（下表），再看是否命中快捷信号  
2. **锁定 1 套** composition × 核心 look  
3. 一句话告知 → 打开 `LOOK.md` 注入提示词 → 绿幕抠图 → 绘制  
4. **不要**列 A/B/C  

证据芯片按领域换（见 `SKILL.md` Domain evidence）：系统用节点/队列，DB 用 query plan，编译器用 IR，HCI 用界面流——**不必硬塞人脸/AIGC 图**。

---

## Method → 推荐组合

### 1. 结构优先（领域无关 · 主表）

任意 CS 方向（系统 / 编译 / 数据库 / 网络 / 安全 / 分布式 / HCI / 经典 CV / 图形学 / 机器人…）先用本表：

| 图结构（Method 长什么样） | 锁定组合 | 典型方向举例 |
|---------------------------|---------|--------------|
| L→R 模块轨、编码器堆、Nx 残差块 | `network-rail` × `modular-pastel-stack` | 编译器管线、经典 CNN/Transformer、微服务链路 |
| 两路并行再汇合（双模态/双塔/双路径） | `dual-stream` × `dual-modality-gradient` | 视觉-语言、控制-感知、在线-离线路径 |
| 明确 Stage1/2/3（或训练/推理分阶段）色带 | `network-rail` × `stage-band-pastel` | 多阶段系统、课程学习、分治协议 |
| 控制环 + 工具/API/检索/执行器 | `atar-agent` × `agent-panel` | LLM Agent，也含 DB agent、安全 playbook、机器人 skill 环 |
| 监督微调 → 强化学习 / 组采样奖励 | `veritas-iclr` × `rl-grpo-chain` | RLHF、GRPO；也含非 LLM 的 policy 优化叙事 |
| 左基线 vs 右本文 / 多范式对比 | `dual-stream` × `paradigm-compare` | 旧协议 vs 新协议、Locate-then-X |
| 数据集/基准**构建**框架（非结果表） | `dual-stream` × `benchmark-dense` | benchmark 论文的 generation+evaluation 面板 |
| 结构暂时说不清 | `network-rail` × `method-overview-flat` | 先画骨干，再挖 Method；**禁止**默认塞 Agent/GRPO |

### 2. 快捷信号（大模型论文 · 命中则直接用）

与上表冲突时：**结构优先**。仅当结构也吻合时，用快捷结果（与上表一致）：

| 快捷信号 | 锁定组合 |
|----------|---------|
| Agent+Tool+轨迹 | `atar-agent` × `agent-panel` |
| SFT→GRPO+样本奖励（无控制环） | `veritas-iclr` × `rl-grpo-chain` |
| CLIP/对比/LoRA 双塔 | `dual-stream` × `dual-modality-gradient` |
| 纯模块/Transformer | `network-rail` × `modular-pastel-stack` |
| 多 Stage 流水线 | `network-rail` × `stage-band-pastel` |
| RAG/证据推理 | `atar-agent` × `agent-panel`（落笔可开 `retrieval-augment`） |
| 范式对比 | `dual-stream` × `paradigm-compare` |
| 基准构建框架 | `dual-stream` × `benchmark-dense` |

双 Agent → 别名 `dual-agent-split`；Veritas 样本卡 → `sample-card-iclr`——**对外仍报核心 id**。

---

## 质量门

- 学 `CORPUS_LEARNED.md` / `LOOK.md` 的**语法**（色板、壳、箭头、字号）；模块名必须来自**当前** Method。  
- 非 LLM 图：**禁止**无中生有地加 Think-Call-Obs、Tool Bank、🔥LoRA、人脸 deepfake 样本。  
- 决策面保持 **≤8 核心**；一篇 Method = 一套组合。  
- 用户附图 / 领域论文 Fig.1 若存在，优先把它的结构映射到最近核心，而不是硬套 VLM 壳。
