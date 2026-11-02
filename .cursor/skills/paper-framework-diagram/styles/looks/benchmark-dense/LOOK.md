# Look: `benchmark-dense`


## One-line vibe

(a)(b) 大面板；嵌套 QC / 标注 UI；模型 logo 墙；三色指标砖。

## Design thinking

```text
Only use when Method is about benchmark construction or multi-model evaluation
protocol. Nested rounded panels for generation, QC, human annotation, MLLM hub.
Logo wall is OK here. Metric tiles in semantic colors. Never drop AUC curves or
tables into this look — those are results, not framework.
仅当Method是基准构建/多模型评测协议时使用；嵌套圆角面板+logo墙+指标砖；
禁止塞AUC曲线和结果表。
```

## Prompt keywords

```text
benchmark pipeline framework, nested rounded panels, model logo wall,
human annotation UI chips, metric tiles perception detection hallucination,
generation and evaluation dual bands, flat vector academic
基准构建管线, 嵌套面板, logo墙, 标注UI, 指标砖, 生成+评测双带
```

## Palette

| Role | Fill | Stroke |
|------|------|--------|
| Generation panel | `#EAF2FB` | `#A8BFD4` |
| QC / annotation panel | `#FFF8EC` | `#E0D2B8` |
| Evaluation / hub | `#F0EAF8` | `#D0C4E0` |
| Metric tile OK | `#D8F0D8` | `#5A9A5A` |
| Metric tile warn | `#FAD7C5` | `#C48B6A` |
| Metric tile bad | `#FDECEC` | `#C47A8A` |
| Canvas | `#FFFFFF` | — |

## Forbidden

- 普通单模型 Method 滥用 logo 墙  
- 结果图冒充框架
