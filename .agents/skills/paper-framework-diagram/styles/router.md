# Style router（构图 × 观感）

先读 [`DESIGN_GRAMMAR.md`](DESIGN_GRAMMAR.md) 与 [`looks/CATALOG.md`](looks/CATALOG.md)。

## 决策流程（强制）

```text
读 Method / 附图
    │
    ├─ 用户已点名 look / 「照这张图」 → 跟用户，开 LOOK.md，画
    │
    ├─ 图结构唯一命中 1 个核心 look → AI 自选，一句话告知，直接画
    │     （这是默认；不要等用户说「换风格」）
    │
    └─ 图结构同时命中 ≥2 个合理核心 → AI 主动问用户
          只列「本次适配」的 2–3 个候选（从 8 心里筛）
          每项：核心 id + 一句为何适合本 Method
          用户选定后再画
```

**路由顺序：用户指定 → 图结构表 → 快捷信号（仅作确认）。**  
**禁止**固定只问奶油 / 莫兰迪；**禁止**把 8 个无关 look 全甩成菜单。

## 构图 packs（`compositions/`）

| Pack | 骨架 | 用法 |
|------|------|------|
| `network-rail` | L→R 模块轨 + 右侧 inset | 默认骨干；多 Stage 时配 `stage-band-pastel` |
| `dual-stream` | 上下/左右双塔汇合 | 双路径、范式对比、基准双面板 |
| `agent-loop` | 控制环 + Tool 浮层 + 轨迹 | 任意「决策→调用→观察」环 |
| `two-stage-train` | 两阶段训练 + 样本/奖励侧栏 | 监督→强化学习叙事 |

## 观感 packs（核心 8 · 完整决策面）

| 核心 | 何时用（AI 按 Method 判断） |
|------|------|
| `agent-panel` | 控制环 + Tool/轨迹 +（常有）SFT/GRPO 底栏 |
| `morandi-pipeline` | L→R 模块/网络/系统轨，无 Agent 环 |
| `rl-grpo-chain` | 组采样 / 奖励公式为主（无 Tool 环） |
| `stage-band-pastel` | 明确多 Stage 色带叙事 |
| `dual-modality-gradient` | 双塔 / 双模态汇合 + ❄/🔥 |
| `paradigm-compare` | 左基线 vs 右本文 / 多范式 |
| `benchmark-dense` | 数据集/基准**构建**双面板 |
| `method-overview-flat` | 结构暂不清时的兜底（少用） |

结构 → 组合表见 [`looks/CATALOG.md`](looks/CATALOG.md)。粗分 Type 见 [`TYPE_RECIPES.md`](TYPE_RECIPES.md)。

## 输出格式

**唯一匹配（自选后）：**
```text
选用风格：compositions/<x> + looks/<core-y>
— 依据：Method 结构「…」→ 命中该 look；开始绘制。
```

**多解（主动问，示例）：**
```text
这篇 Method 有两种合适画法，你更想要哪一种？
1) agent-loop × agent-panel — 有 Tool 调用与轨迹，奶油壳更贴 Agent 叙事
2) two-stage-train × rl-grpo-chain — 若更想突出 GRPO 奖励与样本卡
（也可指定其他核心 look；定了我再画。）
```

用户事后要换：换一套合法组合并另存，勿覆盖已交付文件。
