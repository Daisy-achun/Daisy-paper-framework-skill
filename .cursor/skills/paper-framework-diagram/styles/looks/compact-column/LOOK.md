# Look: `compact-column`

**Canonical ref (name only):** Towards Explainable Fake Image Detection（对话/模块网格语法）

## One-line vibe

虚线模块网格 P1…Pn；System/User/Assistant 对话卡；底栏 ROI 缩略图；Fusion 汇总卡。

## Design thinking

```text
Tile prompt modules in a grid of dashed rounded cards. Each card = chat turns +
verdict. Bottom strip of sample/ROI thumbnails grounds the prompts. Final fusion
card in beige. Monospaced feel for template slots {class_name}.
虚线圆角卡网格铺Prompt模块；每卡对话回合+裁决；底栏ROI缩略图；米黄Fusion收束。
```

## Prompt keywords

```text
dashed module grid, chat-turn System User Assistant cards, payload pills,
ROI thumbnail strip, fusion beige summary, template slots braces,
technical documentation aesthetic
虚线模块网格, 对话回合卡, ROI底栏, Fusion汇总, 模板占位符
```

## Forbidden

- 强行加 GRPO 组采样  
- 无缩略图的纯文字墙
