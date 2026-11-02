# Look: `encoder-lora-rail`

**Canonical refs:** `C2P-CLIP` (a)(b)(c)、`ReAlign` (c)(d)

## One-line vibe

三栏 Caption → Injection/Align → Detect；❄编码器 + 🔥/⌛ LoRA；图例含 token 色块。

## Design thinking

```text
Panelize the story: (a) data/caption prep, (b) concept injection / contrastive
align with frozen text + LoRA image, (c) slim inference. Put a dashed legend for
🔥❄⌛ and visual/text token squares (ReAlign style). Handwriting-like sans is OK
if kept readable.
分栏讲(a)数据 (b)注入/对齐 (c)推理；图例定义🔥❄⌛与黄绿token方块。
```

## Prompt keywords

```text
three-panel CLIP LoRA figure, caption enhancement, concept injection,
frozen text encoder snowflake, image encoder LoRA fire hourglass,
contrastive loss, linear classifier, inference Real/Fake, token square legend
三栏CLIP+LoRA, 标题增强, 概念注入, ❄文本🔥图像, token方块图例
```

## Forbidden

- 把三栏画成 Agent 轨迹
