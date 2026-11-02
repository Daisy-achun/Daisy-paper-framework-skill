# PlotRoute — Confidence-Gated Scientific Plot Agent

Synthetic Method for style-skill smoke test (not a real paper).

## Problem
VQA over scientific figures mixes easy caption reads, hard chart digitization, and
dense table extraction. A single always-tool policy is slow; a never-tool VLM fails
on precise numeric questions.

## Inference
1. Input figure crop \(x\) + question \(q\); probe uncertainty \(u_x\).
2. Policy VLM (Qwen2.5-VL + LoRA) runs **Route → Call → Observe**.
3. Routes by \(u_x\):
   - `go_easy` — low \(u_x\); direct decode, no tools.
   - `go_plot` — mid \(u_x\); call chart/table tools, fuse briefs.
   - `go_caption` — high \(u_x\); OCR + caption align, then answer.
4. Tool Bank (frozen external experts): T1 ChartDigitize, T2 TableExtract, T3 OCR, T4 Re-ask.
5. Emit JSON `{route, tools, answer}`.

## Stage 1 · SFT
Demonstrate schema-valid trajectories for easy / plot / caption; teach reject on
tool spam; freeze tools, short LoRA on policy.

## Stage 2 · GRPO
Group sample trajectories; reward
\[
R=\alpha R_{\mathrm{acc}}+\rho R_{\mathrm{route}}+\gamma R_{\mathrm{select}}-\lambda R_{\mathrm{cost}}
\]
with \(\alpha \gg \rho,\ \gamma > \lambda\).
