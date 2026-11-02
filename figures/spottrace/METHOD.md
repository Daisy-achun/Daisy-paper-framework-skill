# SpotTrace (invented demo Method)

**Spot-then-Trace grounded artifact reasoning for AI-generated image detection.**

## Pipeline
1. **Stage 1 Cold-Start (Spot SFT):** Frozen CLIP-ViT + LoRA; Region Head predicts artifact boxes; SFT on trajectories `<spot>…</spot><think>…</think><answer>…</answer>` with preference over vague spots.
2. **Stage 2 Trace-GRPO:** Group sample \(o_1…o_G\); reward \(R=R_{acc}+R_{iou}+R_{fmt}\); KL to frozen reference; obtain SpotTrace policy.

## Style
`compositions/veritas-iclr` × `looks/sample-card-iclr`
