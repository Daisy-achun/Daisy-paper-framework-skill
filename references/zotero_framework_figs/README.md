# Zotero 论文框架图截取库

从本机 Zotero（`~/Zotero/storage` + `zotero.sqlite`）读取 PDF。

## 主产物（请用这个）

**`framework_only/`** — **扁平单文件夹**，**每篇论文仅 1 张**：

- 按图注优先：`overview / framework / architecture / pipeline`
- **排除**数据集样例、AUC/消融、定性对比等
- **只裁切图区域**（尽量不含正文），300 DPI

| 文件 | 说明 |
|------|------|
| `*.png` | 框架图裁切 |
| `manifest.json` | 标题、venue、页码、图注、分数 |
| `README.md` | 索引表 |

```bash
cd 论文流程图测试
.venv/bin/python scripts/curate_framework_crops.py
```

## 旧产物（候选页，易混入非框架图）

| 路径 | 说明 |
|------|------|
| `*/pXX_rankN_page.png` | 早期整页候选（勿直接当风格真源） |
| `curated_framework/` | 旧「整页精选」，可能含数据集总览 |

## Skill

风格学习入口：

`.cursor/skills/paper-framework-diagram/styles/looks/CATALOG.md`

语料副本：`styles/refs_real/zotero_framework_only/`
