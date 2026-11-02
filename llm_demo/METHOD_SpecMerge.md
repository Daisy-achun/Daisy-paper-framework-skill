# 论文主方法 — SpecMerge（虚构 Demo）

> **用途**：skill 画图测试 · **构图**：Type B 网络轨（非 Agent 循环）  
> **标题设想**：SpecMerge: Parallel Speculative Decoding with Cross-Draft Arbitration  
> **领域**：大模型推理加速 / speculative decoding

---

## 0. 问题

标准 speculative decoding：一个 draft 模型串行提候选，target 模型逐 token 验收。  
多 draft 并行可提高接受率，但草稿冲突时简单多数投票会伤质量。

**SpecMerge 主张**：K 个并行 draft → target 并行验 → **Cross-Draft Arbitration** 按 token 位做接受/改写，而不是整段弃稿。

---

## 1. 推理流水线（Fig.1 主轨 L→R）

1. **Prompt Encoder**（冻结 backbone）：编码 \(x\) 得前缀状态 \(h_0\)。  
2. **Draft Bank**（可训小模型 ×K，共享词表）：并行生成候选序列 \(\tilde y^{(1)},\ldots,\tilde y^{(K)}\)。  
3. **Target Verifier**（冻结大模型）：对每位 token 给出接受概率 \(p_{\mathrm{tgt}}\)。  
4. **Cross-Draft Arbitration**（**新颖模块 / peach hero**）：  
   - 对齐 K 条草稿的位置 \(t\)；  
   - 用 \(a_t=\mathrm{softmax}(W[h_t;\{e_t^{(k)}\}])\) 做跨草稿注意力；  
   - 输出合并 token \(\hat y_t\) 或回退到 target 自回归一步。  
5. **LM Output**：拼出最终序列 \(y\)；统计接受率 \(\rho_{\mathrm{acc}}\) 与加速比。

数据流：**实线** = token/hidden；**虚线** = 验收信号。

---

## 2. 训练（底部窄条，非 Agent 轨迹墙）

| 阶段 | 内容 |
|------|------|
| Distill | 用 target 教师分布训 K 个 draft（KL） |
| Arb-SFT | 只在冲突位上监督 Arbitration 头 |
| 可选 | 对 Arbitration 做轻量 REINFORCE：奖 \(\rho_{\mathrm{acc}}\)，罚多余回退 |

损失（主）：

\[
\mathcal{L} = \underbrace{\sum_k \mathrm{KL}\big(p_{\mathrm{tgt}}\|p_{\mathrm{draft}}^{(k)}\big)}_{\mathcal{L}_{\mathrm{distill}}} + \beta\,\mathcal{L}_{\mathrm{arb}}
\]

---

## 3. 不画进本图的内容

- 不画 Trivia/GSM 轨迹卡片  
- 不画 Tool Bank / go_* 选路环  
- 重点是 **L→R 模块轨 + 右侧 Arbitration inset**
