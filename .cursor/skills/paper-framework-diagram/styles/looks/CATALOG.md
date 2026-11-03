# Look catalog

**必读：** [`../DESIGN_GRAMMAR.md`](../DESIGN_GRAMMAR.md)（共享语法 + 设计思路/风格提示词）  
**附图：** 仅 **用户当次** 提供的图；仓库不附风格 PNG（见 `../refs_real/README.md`）。

> **先看图结构，再看领域词。** 非 LLM 走「结构优先」。  
> **多 look 多配色：** 打开对应 `LOOK.md` 的 Palette；八个核心气质不同，禁止所有 Method 同一种灰白横条。

---

## 决策面：只认核心 8

近义 look 降为**别名**：落笔时可打开同族别名 `LOOK.md` 取细节。  
**谁选：** **先照抄** [`../PROJECT_EXAMPLES.md`](../PROJECT_EXAMPLES.md) 金标准；无母版时再按结构自选；多解才主动问。

| 核心 id | 一句话 | 同族别名（落笔细化） | 抓手（见 LOOK.md Palette） |
|---------|--------|----------------------|------|
| `morandi-pipeline` | L→R 莫兰迪冰蓝/桃色扁平轨 | `modular-pastel-stack`, `method-overview-flat` | `#D0E0F0` / `#FAD7C5` |
| `agent-panel` | 奶油壳 + 竖 Policy + Tools + 轨迹 | `dual-agent-split`, `retrieval-augment` | cream `#FFF8EC` / `#FFF6E0` |
| `rl-grpo-chain` | 组采样 / 奖励公式 / 样本奖励 | `sample-card-reward` | group cards, reward inset |
| `stage-band-pastel` | 多 Stage 色带壳 | `sidebar-stage`, `curriculum-stack`, `stage-band` | tiered pastel shells |
| `dual-modality-gradient` | 双塔汇合 + ❄/🔥 | `frozen-encoder-rail`, `encoder-lora-rail` | cool/warm towers |
| `paradigm-compare` | 左右/多范式对比 | — | dashed divider, a vs b |
| `benchmark-dense` | 构建&评测双面板 | — | nested QC panels |
| `method-overview-flat` | 中央骨干兜底（少用） | `taxonomy-infographic`（仅真 taxonomy） | 优先并入 `morandi-pipeline` |

可用 composition：`agent-loop` · `dual-stream` · `network-rail` · `two-stage-train`。  
各 look 细则：`styles/looks/<id>/LOOK.md`。

---

## 使用顺序

1. **有项目金标准且同类** → 照抄 `PROJECT_EXAMPLES.md`（默认；优先于下表）  
2. 无母版 → 读 Method，按 **图结构表** 映射核心 look  
3. **唯一命中** → 自选 + 一句话告知 → 开 `LOOK.md` → 画  
4. **多解** → **主动问**适配候选（勿只限奶油/莫兰迪；勿甩满 8 个无关项）  
5. 用户事后要换 → 另存，不覆盖；Agent 母版：`scripts/render_tool_aware_framework_fig.py`

证据芯片按领域换（见 `SKILL.md` Domain evidence）。

---

## Method → 推荐组合

### 1. 结构优先（领域无关 · 主表）

| 图结构（Method 长什么样） | 锁定组合 | 典型方向举例 |
|---------------------------|---------|--------------|
| L→R 模块轨、编码器堆、Nx 残差块 | `network-rail` × `morandi-pipeline` | 编译器管线、经典网络、微服务链路 |
| 两路并行再汇合 | `dual-stream` × `dual-modality-gradient` | 双模态、控制-感知、在线-离线 |
| 明确 Stage1/2/3 色带 | `network-rail` × `stage-band-pastel` | 多阶段系统、课程学习、分治协议 |
| 控制环 + 工具/API/检索/执行器 | `agent-loop` × `agent-panel` | Agent、DB playbook、机器人 skill 环 |
| 监督微调 → 强化学习 / 组采样奖励 | `two-stage-train` × `rl-grpo-chain` | RLHF、组相对优化；也含非 LLM policy |
| 左基线 vs 右本文 / 多范式对比 | `dual-stream` × `paradigm-compare` | 旧协议 vs 新协议 |
| 数据集/基准**构建**框架（非结果表） | `dual-stream` × `benchmark-dense` | generation+evaluation 面板 |
| 结构暂时说不清 | `network-rail` × `method-overview-flat` | 先画骨干；**禁止**默认塞 Agent/GRPO |

### 2. 快捷信号（命中且与结构吻合时）

| 快捷信号 | 锁定组合 |
|----------|---------|
| Agent+Tool+轨迹（**Type A**） | `agent-loop` × `agent-panel`（奶油/蓝/紫三壳） |
| SFT→组奖励（无控制环） | `two-stage-train` × `rl-grpo-chain` |
| 对比/双塔/适配 | `dual-stream` × `dual-modality-gradient` |
| 纯模块/Transformer（**Type B**） | `network-rail` × `morandi-pipeline` |
| 多 Stage 流水线 | `network-rail` × `stage-band-pastel` |
| RAG/证据推理 | `agent-loop` × `agent-panel`（落笔可开 `retrieval-augment`） |
| 范式对比 | `dual-stream` × `paradigm-compare` |
| 基准构建框架 | `dual-stream` × `benchmark-dense` |

双 Agent → 别名 `dual-agent-split`；样本卡主视觉 → `sample-card-reward`——**对外仍报核心 id**。

多信号时：先定 composition；若 Tool 环与 GRPO 样本卡**同等重要** → **主动问**  
`agent-panel` vs `rl-grpo-chain`（或其它命中项），不要擅自永远锁死其中一种。

---

## 质量门

- 学 `DESIGN_GRAMMAR.md` / `LOOK.md` 的**语法**；模块名必须来自**当前** Method。  
- 非 LLM 图：**禁止**无中生有 Think-Call-Obs、Tool Bank、无关人脸样本。  
- 决策面保持 **≤8 核心**；落笔时一篇 Method = 一套组合（对比导出可多套并存）。  
- 项目示例照抄优先；否则自选或主动问适配子集。  
- **禁止**把风格选择缩成「永远两种」或「等用户先说换风格」。
