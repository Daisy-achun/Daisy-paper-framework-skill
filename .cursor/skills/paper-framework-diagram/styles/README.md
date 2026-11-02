# Style system：构图 × 观感（两轴）

**一个主 skill**（`paper-framework-diagram`）管质量门禁、同源导出、抠图、数学下标。  
**不要**为每个视觉风格复制一整份 `SKILL.md`。

| 轴 | 目录 | 回答的问题 |
|----|------|------------|
| **Composition** | `compositions/` | 盒子怎么摆？ |
| **Look** | `looks/` | 色板、字体、图标、箭头气质？ |

仅换构图、观感不变 → **不算两种风格**。

## 推荐流程

1. 读 Method + [`CORPUS_LEARNED.md`](CORPUS_LEARNED.md)（共享语法与提示词）  
2. [`looks/CATALOG.md`](looks/CATALOG.md)「结构优先」+ [`router.md`](router.md) → **锁定 1 套** 构图×核心观感（非 LLM 同样适用）  
3. 打开 `looks/<id>/LOOK.md`，注入 **Design thinking + Prompt keywords**（只借语法）  
4. 一句话告知后直接画；SVG/PNG/PPTX 同源  

## 语料（用户精选）

| 路径 | 说明 |
|------|------|
| [`refs_real/zotero_framework_only/`](refs_real/zotero_framework_only/) | **41** 张框架裁切（删后同步） |
| `refs_real/01…06_*.png` | 手工精选补充 |
| [`CORPUS_LEARNED.md`](CORPUS_LEARNED.md) | 风格簇 + 设计思路/风格提示词 |
| [`looks/CATALOG.md`](looks/CATALOG.md) | look 表 + Method→组合 |

工程源目录：`references/zotero_framework_figs/framework_only/`

## 新增 pack

复制 `looks/_template`；写清 Design thinking、Prompt keywords、色板、禁止项、canonical 语料文件名。
