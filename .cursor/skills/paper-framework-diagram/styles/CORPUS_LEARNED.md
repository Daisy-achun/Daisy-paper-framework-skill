# 从用户精选语料学到的设计语法（41 张）

语料：`styles/refs_real/zotero_framework_only/`（与 `references/zotero_framework_figs/framework_only/` 同步）。  
用户已删掉不符合要求的裁切；**只以现存 PNG 为真源**。画任意 Method 时：先读本文件共享语法，再按 Method 信号选 `CATALOG.md` 里的 look，套用对应 **设计思路提示词 + 风格提示词**。

---

## 0. 共享顶会语法（几乎每张都遵守）

| 维度 | 规律 |
|------|------|
| 背景 | 纯白或极浅灰；**不用**深色底、紫光晕、渐变大海报 |
| 容器 | 大圆角矩形；**虚线描边** = 阶段壳 / 逻辑分组；**实线** = 可执行模块 |
| 色板 | 低饱和 pastel；一阶段一色（绿/蓝/橙/紫）；同一语义跨图一致 |
| 状态符号 | 🔥 可训 / ❄ 冻结 / ⚙ LoRA；**右上角或图例虚线框只出现一次** |
| 证据 | 真人脸/视频条/真实缩略图；`<think>` 轨迹；✓✗；token 色块 |
| 公式 | 真下标 \(L_{clip}, o_G\)；奖励框用虚线大 inset，不挤进正文箭头 |
| 箭头 | 细黑/深灰实线主路径；虚线 = 旁路、反馈、阶段过渡；少用粗彩箭头 |
| 字号 | 模块名最大；壳标题次之；snippet ≥10pt 等效；宁删字不缩小 |
| 禁止 | AUC/表/词云当框架；抄无关论文模块名；绿幕未抠图图标 |

**设计思路总提示词（任何 Method 先过一遍）：**

```text
publication-ready CS method figure, white canvas, pastel semantic color roles,
rounded modules, dashed stage shells vs solid operator boxes,
one legend for fire/snowflake/LoRA, concrete I/O evidence chips,
true math subscripts, sparse clean arrows, no text overlap, readable ≥10pt,
faithful to the user's Method only
顶会方法图, 白底pastel分区, 虚线阶段壳+实线模块, 🔥❄图例一次,
真实样本证据, 真下标公式, 不抄无关模块
```

---

## 1. 语料 → 风格簇（认真归类）

### A. Agent / Tool / 轨迹面板

| 文件 | 学到什么 |
|------|----------|
| `…Agentic_Tool-Augmented…` (ATAR) | 奶油黄推理主壳 + 蓝虚线 Think→Call→Obs 环；底栏蓝 SFT / 紫 RL；右侧 Tools 浮层；彩色标签时间线 |
| `…UniShield…` | 顶栏双 Agent 横轨 + 底栏 zoom-in；红标题点缀；贴纸风图标；Toolbox 色标签墙 |

**设计思路：** 先画「运行时推理环」，再挂「训练底栏」；轨迹必须有真实 crop + 伪代码标签，不能只画空环。

**风格提示词 → look `agent-panel` / `dual-agent-split`：**

```text
cream-yellow agent main panel, soft drop shadow cards, blue dashed Think-Call-Observe loop,
floating Tools UI panel with search and bbox crop, trajectory timeline with colored XML tags,
photo evidence crops and heatmaps, pastel blue SFT + lavender RL footers,
sticker-flat icons after green-screen matting, JSON final answer chip
淡黄Agent主面板, Tools浮层, 轨迹时间线, 蓝紫训练底栏, 双Agent横轨+细节下探
```

---

### B. 两阶段训练 + 样本卡 + 奖励侧栏（ICLR 训练图）

| 文件 | 学到什么 |
|------|----------|
| `…Veritas…` | 上下 Stage；人脸+`<tag>` 样本卡；✓✗；3D 机器人；薄荷绿训练胶囊；虚线奖励侧栏 |
| `…Skyra…` | 左视频条 Fake蓝/Real橙；CoT 模板气泡；SFT→RL；奖励公式独立框 |
| `…AvatarShield…` | 底入顶出；双抽取器+LLM 横条；`<think>` 气泡；KL+GRPO；黄虚线多奖励 |

**设计思路：** 样本与奖励是主视觉，模型图标是配角；Stage 用灰壳分隔，不要糊成一块。

**风格提示词 → `sample-card-iclr` / `stage-band-pastel`：**

```text
two-tier training pipeline, gray stage shells, face or video chips with XML tags,
green check red cross preference cards, 3D robot product icons matted,
mint train pills with fire, dashed green reward sidebar with formula hero,
soft peach MiPO or cold-start band, KL dashed to frozen reference
两阶段训练, 样本轨迹卡, ✓✗, 3D机器人抠图, 奖励虚线侧栏, 视频条蓝橙语义
```

---

### C. GRPO / 组采样主视觉

| 文件 | 学到什么 |
|------|----------|
| `…GoT-R1…` | 左推理生成 / 右 GRPO；token 方块条；🍑 peach MLLM；❄奖励模型 |
| `…Perception-R1…` | 极简：珊瑚 token + 薰衣草 prompt；rollout o1…og；GT 对齐；回环虚线 |
| `…ReAlign…(a)` | 竖向 Vision橙/Text绿；GRPO trainer 顶盒；token 黄绿方块图例 |
| `…MIRAGE…` | 三色带：范式对比绿 / 训练橙 / 推理蓝；熵分支 |

**设计思路：** 把「一组回答卡片」画大；奖励公式单独成框；SFT 只占短条。

**风格提示词 → `rl-grpo-chain`：**

```text
GRPO group sampling cards o1..oG as hero, reward formula in dashed inset,
SFT warm-start strip then RL stage, frozen reward model snowflake,
peach MLLM block, coral or lavender token squares, entropy branch optional,
policy dashed loop back to model
组采样卡片主视觉, 奖励公式放大, SFT短条+RL主舞台, token色块, 虚线回环
```

---

### D. 冻结双塔 / CLIP / LoRA 轨

| 文件 | 学到什么 |
|------|----------|
| `…SAFE…` | 上蓝 Text❄ / 下橙 Image🔥LoRA；竖条编码器；\(L_{clip}\) 绿虚线夹住 |
| `…C2P-CLIP…` | (a)(b)(c) 三栏；Caption→Concept Injection→Detect；❄编码器+🔥LoRA |
| `…Break_visual-linguistic…` | 上下 Visual绿/Text灰镜像；Shallow|Deep；橙 MFA🔥 + 紫 AGI 桥 |
| `…HAMLET-FFD…` | 主轨+右侧 zoom-in；绿 Vision / 黄 Text；粉条件模块 |
| `…BLIP…` | 四竖塔 Encoder/Decoder；功能色块一致复用；Nx 灰壳 |

**设计思路：** 模态颜色锁死（Vision暖 / Text冷）；冻结与可训必须图例化；对比损失画在两塔之间。

**风格提示词 → `dual-modality-gradient` / `frozen-encoder-rail` / `encoder-lora-rail`：**

```text
dual-stream CLIP figure, blue text tower snowflake, orange image tower LoRA fire,
vertical encoder bars, contrastive loss dashed bridge, classification head oval,
panel (a)(b)(c) optional, shallow-deep dashed split, pastel fills no heavy shadow
蓝橙双塔, ❄文本🔥图像LoRA, 竖条编码器, 对比损失桥, 浅层深层虚线分隔
```

---

### E. 模块堆叠 / 网络轨 / 残差

| 文件 | 学到什么 |
|------|----------|
| `…Attention_is_all_you_need…` | 双柱 Encoder/Decoder；pastel 功能色；Nx 灰壳；残差弯箭；⊕ |
| `…ASAP…` | 左主轨+右 MGCA inset；热力图；多任务头分叉 |
| `…Fakeshield…` | 底入顶出汇入中央 LLM；SAM 绿；火焰/齿轮/雪花三态图例 |
| `…DeepAgent…`（CNN） | 等距 3D 方块 Conv/Pool；蛇形折返；Block 色底分组 |

**设计思路：** 同类算子同色；重复层用 Nx 外壳；细节放右侧 inset，主轨保持疏。

**风格提示词 → `modular-pastel-stack` / `method-overview-flat`：**

```text
modular pastel architecture, rounded operator blocks thin black stroke,
Nx gray stack shell, residual curved skip arrows, circled plus ops,
optional right dashed inset zoom, isometric CNN blocks only if Method is CNN,
bottom-up or left-right rail, white background
pastel功能色模块, Nx灰壳, 残差弯箭, 右侧虚线inset, CNN才用等距方块
```

---

### F. 多 Stage 虚线色壳（流水线总览）

| 文件 | 学到什么 |
|------|----------|
| `…X2-DFD…` | 绿→蓝→橙三阶段虚线厚壳；粗透明过渡箭；小🔥微调 |
| `…PRPO…` | 底部分段色条；Logo 墙多模型；prompt 文本盒为主 |
| `…TriDF…` | (a)生成标注 (b)评测；Logo 墙；嵌套圆角；指标三色卡 |

**设计思路：** 阶段色 = 壳色 = 标题色；内部模块浅一号；过渡用宽箭头或 `>>>`。

**风格提示词 → `sidebar-stage` / `stage-band-pastel` / `benchmark-dense`：**

```text
multi-stage pipeline, thick dashed colored stage shells green blue orange,
wide soft transition arrows, nested rounded cards, optional model logo wall,
metric tiles, human-annotation UI chips, flat academic vector
多阶段彩色虚线壳, 宽过渡箭, 嵌套圆角卡, 可选logo墙与指标砖
```

---

### G. 检索增强 / 可解释推理步骤

| 文件 | 学到什么 |
|------|----------|
| `…VRAG-DFD…` | 左检索库圆柱；Top-k 证据脸+框；中央竖直 MLLM 柱；右 Critical Reasoning 四步；语义高亮同色 |
| `…Locate-then-examine…` | 左右范式对比；Locate/Examine 深蓝按钮；token 紫方块；放大镜 crop |

**设计思路：** 证据与推理文字用**同色高亮**绑定；对比基线时用竖虚线对开。

**风格提示词 → `retrieval-augment` / `paradigm-compare`：**

```text
retrieval-augmented MLLM pipeline, cylinder database icon, top-k evidence faces with boxes,
vertical blue MLLM pillar, numbered critical reasoning steps, color-linked highlights,
side-by-side paradigm compare with dashed divider, locate-examine action chips
检索证据墙, 竖直MLLM柱, 分步推理, 同色高亮绑定, 左右范式对比
```

---

### H. Prompt 模块网格 / 聊天式单元

| 文件 | 学到什么 |
|------|----------|
| `…Towards_Explainable…` | P1–P6 虚线模块网格；System/User/Assistant；底栏 ROI 缩略图；Fusion 米黄 |

**风格提示词 → `compact-column` / 可作 `prompt-module-grid` 气质：**

```text
dashed module grid P1..Pn, chat-turn cards System User Assistant,
payload pills, ROI thumbnail strip, fusion summary beige card, monospaced snippets
虚线模块网格, 对话回合卡, ROI底栏, Fusion汇总
```

---

## 2. Method 信号 → 选包（画图前 10 秒）

**先按图结构锁定**（完整表：`looks/CATALOG.md`「结构优先」）。大模型词只是快捷入口；别名仅落笔细化。

| 若 Method **结构**是… | 锁定核心 look | 配 composition |
|----------------------|---------------|----------------|
| L→R 模块 / Nx / 管线 | `modular-pastel-stack` | `network-rail` |
| 双路汇合 | `dual-modality-gradient` | `dual-stream` |
| 多 Stage 色带 | `stage-band-pastel` | `network-rail` |
| 控制环 + 工具/API | `agent-panel` | `atar-agent` |
| 监督→RL / 组奖励（无控制环） | `rl-grpo-chain` | `veritas-iclr` |
| a vs b 对比 | `paradigm-compare` | `dual-stream` |
| 基准构建双面板 | `benchmark-dense` | `dual-stream` |
| 说不清 | `method-overview-flat` | `network-rail` |

快捷词（Agent / GRPO / CLIP / RAG…）命中且与结构一致时，结果同上。  
非 LLM：**禁止**无中生有 Think-Call-Obs、Tool Bank、LoRA🔥、deepfake 脸。

**硬规则：** 一篇 Method **只出一套**；结构优先于领域时髦词。

---

## 3. 生成时自检清单

1. 色角色是否全程一致？  
2. 🔥❄ 是否只在图例定义一次？  
3. 有没有真实 I/O 证据（图/视频条/标签）？  
4. 虚线壳 vs 实线盒是否分工清楚？  
5. 字是否可读、有无叠字出框？  
6. 模块是否都能在 Method 里找到出处？
