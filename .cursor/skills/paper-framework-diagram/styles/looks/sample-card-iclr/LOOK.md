# Look: `sample-card-iclr`

**Canonical refs:**  
- `…/top__Veritas_Generalizable_deepfake_detection_via_pattern-aware_reasoning__p06.png`  
- `…/top__Skyra_AI-generated_video_detection_via_grounded_artifact_reasoning__p05.png`  
- `…/other__AvatarShield_…__p07.png`（底入顶出变体）

## One-line vibe

样本轨迹卡为主：人脸/视频条 + `<tag>`；✓/✗；3D 机器人；灰/桃/薄荷绿分区；虚线奖励侧栏放大公式。

## Design thinking

```text
Split the canvas into Stage-1 (cold start / SFT) and Stage-2 (GRPO/RL) with soft
gray shells. Make sample cards the densest region: real faces or video strips,
XML-like tags, check/cross. Park reward formulas in a large dashed sidebar —
do not bury math in arrows. Model icons are 3D product renders (robots) after
matting; mint pills with fire mark train steps. Optional left video strip with
semantic colors (Fake=blue, Real=orange) like Skyra.
画布上下两Stage灰壳；样本卡做人脸/视频+标签+✓✗成为最密区域；奖励公式放大进虚线侧栏；
3D机器人抠图；薄荷绿训练胶囊带火；可选左视频条蓝橙语义。
```

## Prompt keywords

```text
ICLR two-stage training figure, sample trajectory cards with face or video chips,
XML tags thought reasoning answer planning reflection, green check red cross,
3D robot product icons matted, mint train steps with fire, peach preference panel,
dashed reward sidebar formula hero, gray stage shells, monospace snippets,
KL dashed to frozen reference optional
样本卡+标签轨迹, ✓✗, 3D机器人, 薄荷绿训练步, 虚线奖励侧栏, 两阶段灰壳
```

## Palette

| Role | Fill | Stroke |
|------|------|--------|
| Stage shell | `#F2F2F2` | `#D0D0D0` |
| Preference / MiPO | `#F3E5D8` | `#C4A090` |
| Train / inject | `#C8E6C9` | `#66A86A` |
| Policy / warm | `#FFE0B2` | `#E0A060` |
| Good / bad | `#E3F2FD` / `#FFEBEE` | matching |
| Fake / Real strip | blue / orange accents | |

## Forbidden

- 扁平黄脸 emoji 当样本  
- 无样本卡的空 GRPO 框  
- 绿幕未抠
