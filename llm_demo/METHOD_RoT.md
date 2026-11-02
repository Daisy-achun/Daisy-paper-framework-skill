# 论文主方法 — Router-of-Thoughts (RoT)

> **虚构 Demo 论文**（仅用于 skill 画图测试，非真实投稿稿）  
> **标题设想**：Router-of-Thoughts: Confidence-Gated Switching between Fast, Slow, and Tool Reasoning  
> **领域**：大语言模型推理 / 自适应计算

---

## 0. 问题设定

同一 LLM 面对简单事实题、多步推理题、以及需要外部知识/代码的题时，固定「一律 CoT」或「一律直接答」都会浪费算力或损害正确率。  
RoT 的主张：**先估计不确定性，再选推理通路**，而不是把工具调用或长 CoT 写成默认主路径。

| 题型直觉 | 期望通路 | 说明 |
|----------|----------|------|
| 低不确定事实 / 短答 | `think_fast` | 直接生成最终答案 |
| 中等不确定多步题 | `think_slow` | CoT + 小样本自洽 |
| 高不确定 / 知识缺口 | `think_tool` | 检索或代码工具后再答 |

检测头目标：**Policy LLM = Qwen2.5-7B-Instruct + LoRA Router**；工具侧检索器与代码沙箱 **冻结外挂**。

---

## 1. 推理架构（投稿 Fig.1 主流程）

**主叙事**：按题选对推理深度与证据源，不是「先堆工具再拒绝」。

1. 输入问题 \(x\)，冻结骨干编码，LoRA Router 产出不确定性 \(u(x)\in[0,1]\)。  
2. **Step A 选路**（粗）：`think_fast` / `think_slow` / `think_tool`。  
3. **Step B 执行**（细）：通路内 `call_tool(t)`（仅 tool 路）、`self_consist(k)`（仅 slow 路）、或直接 `answer`。  
4. **Consolidate**：多草案可 `fuse`；仅当证据冲突时 `abstain`（刹车，非主技能）。

### 动作空间

| 级别 | 动作 | 含义 |
|------|------|------|
| Step A | `think_fast` | 短解码，直接答 |
| Step A | `think_slow` | CoT；可选 \(k\) 路自洽 |
| Step A | `think_tool` | 先工具后答 |
| Step B | `call_tool(t)` | `T1` 检索 / `T2` 代码 / `T3` 计算器 |
| Step B | `self_consist(k)` | 采样 \(k\) 条 CoT 再投票 |
| Step B | `fuse` / `abstain` | 融合或多源冲突弃权 |

### Tool Bank（外挂，不进权重）

| 工具 | 作用 |
|------|------|
| T1 Dense Retriever | top-\(m\) 段落 → evidence brief |
| T2 Code Sandbox | 执行短 Python → stdout brief |
| T3 Calculator | 精确算术 → 数值 brief |

---

## 2. 训练协议

### Stage 1 — SFT（短，只教协议）

- 教 `think_*` / `call_tool` / `self_consist` / `fuse` / `abstain` 的 JSON schema。  
- **主示范**：低 \(u\) → `think_fast`；中 \(u\) → `think_slow`；高 \(u\) 或显式缺口 → `think_tool` + 合适工具。  
- **辅示范**（少量）：多源冲突 → `abstain`。  
- **禁止**把检索分数当最终标签做行为克隆。

### Stage 2 — GRPO

\[
R = \alpha R_{\mathrm{acc}} + \rho R_{\mathrm{route}} + \gamma R_{\mathrm{cal}} - \lambda R_{\mathrm{cost}}
\]

| 项 | 权重直觉 | 作用 |
|----|----------|------|
| \(R_{\mathrm{acc}}\) | 最大 \(\alpha\) | 最终答案正确 |
| \(R_{\mathrm{route}}\) | 大 \(\rho\) | 选对 fast/slow/tool；惩罚塌成单一路径 |
| \(R_{\mathrm{cal}}\) | 中 \(\gamma\) | \(u(x)\) 与错误率校准 |
| \(R_{\mathrm{cost}}\) | 小 \(\lambda\) | 惩罚多余 tool / 过大 \(k\) / 滥 `think_tool` |

设计原则：日常轨迹应是「估不确定 → 选路 → 执行 → 作答」；`abstain` 频率应低。

---

## 3. 示例轨迹（写入 Fig.1）

| 域 | 路径 | 简述 |
|----|------|------|
| TriviaQA 易 | `think_fast` | \(u\) 低 → 直接答，跳过工具 |
| GSM8K 中 | `think_slow` | CoT + `self_consist(3)` → 投票 |
| HotpotQA 难 | `think_tool` | T1 检索两跳 → fuse → 答 |

成功标准（文内声称，本 demo 不造假表）：难集超过「一律 CoT」与「一律检索」；易集保持 fast 占比高且准确率不掉。
