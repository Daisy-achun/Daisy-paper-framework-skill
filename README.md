# Daisy Paper Framework Skill

把计算机科学论文的 Method、算法、系统描述、公式和参考图，整理成技术语义准确、适合论文排版的
framework / pipeline / architecture / system figure。覆盖系统与软件、算法与理论、数据库、网络、
安全、分布式系统、HCI、AI/ML/CV 等方向。优先产出可编辑 PPTX，必要时再提供 SVG、PDF 和高分辨率 PNG/TIFF。

## 设计原则：一份技能，多端安装

本仓库遵循 [Agent Skills](https://agentskills.io/) 开放标准。**技能正文只维护一份**，不需要为
Claude Code、Codex、Cursor 各写一套提示词。

| 层 | 说明 |
|---|---|
| 技能内容（`skills/*/SKILL.md`） | 通用；改这里即可 |
| 安装目录 | 各产品扫描路径不同，用安装脚本复制同一份内容 |
| 可选元数据（如 `agents/openai.yaml`） | 仅提升某端发现/调用体验，不是第二套方法 |

```text
skills/                         ← canonical source（唯一编辑处）
  paper-framework-diagram/
  paper-architecture-diagram/
.claude/skills/                 ← Claude Code 镜像（由 sync 生成）
.agents/skills/                 ← Codex 镜像（由 sync 生成）
.cursor/skills/                 ← Cursor 镜像（由 sync 生成）
scripts/install-skill.sh
scripts/sync-skills.sh
scripts/validate-skills.sh
```

修改 `skills/` 后务必运行：

```bash
./scripts/sync-skills.sh
./scripts/validate-skills.sh
```

不要只改某个宿主镜像目录，下次同步会被覆盖。

> 仓库曾用名 `Daisy-cv-arch-skill`；技能曾用名 `cv-paper-architecture-diagram`，
> 现已改为 `paper-architecture-diagram`（范围本就不限 CV）。

## 包含的技能

| 技能 | 作用 | 调用 |
|---|---|---|
| `paper-framework-diagram` | 质量门槛：排版、公式、芯片、可编辑交付 | Claude/Cursor `/paper-framework-diagram` · Codex `$paper-framework-diagram` |
| `paper-architecture-diagram` | 端到端画图流程（原 `cv-paper-architecture-diagram`） | Claude/Cursor `/paper-architecture-diagram` · Codex `$paper-architecture-diagram` |

可一起安装：第二个管流程，第一个管质量门槛。只装一个时优先 `paper-framework-diagram`。

## 快速安装

```bash
git clone https://github.com/Daisy-achun/Daisy-paper-framework-skill.git
cd Daisy-paper-framework-skill
```

### 按产品安装到你的项目

```bash
# Claude Code → <project>/.claude/skills/
./scripts/install-skill.sh --target claude --project /path/to/your-project

# Codex → <project>/.agents/skills/
./scripts/install-skill.sh --target codex --project /path/to/your-project

# Cursor → <project>/.cursor/skills/
./scripts/install-skill.sh --target cursor --project /path/to/your-project

# 一次装到三个产品
./scripts/install-skill.sh --target all --project /path/to/your-project
```

也可复制到个人全局目录：`~/.claude/skills/`、`~/.agents/skills/`、`~/.cursor/skills/`。

Cursor 还兼容读取 `.agents/skills/` 与 `.claude/skills/`，因此同一仓库可被多产品共享。

## 推荐请求模板

```text
使用 paper-framework-diagram，把下面的计算机科学论文 Method / 系统描述 / 算法转成 Fig. 1。
先建立 content truth table，严格按照 Method，不要补写模块、损失、数据集或指标。
参考我提供的论文图的视觉语言，但不要强行套用某一种布局。
优先交付可编辑 PPTX，并在可用时同时导出 SVG/PDF/600-dpi PNG。
检查文字是否越界、芯片是否遮挡文字、公式是否使用真正的上下标，最后报告
实际生成的文件、画布尺寸、假设和工具限制。
```

## 技能保证

- Method 是唯一事实来源，不臆造模块、损失、数据集、数字或结果。
- 正文硬下限 10 pt；能删字就不缩小字号。
- 文字不得与芯片/图片/连线重叠，不得裁切溢出。
- 数学符号用真正下标；代码 token 与 JSON key 才保留下划线。
- PPTX 必须是原生文字和形状，不能用整页截图冒充可编辑源文件。
- 芯片只表达真实输入/注意力/ELA/mask/residual 等角色，图内不烘焙技术标签。

## 工具限制

不假设宿主一定有 PowerPoint、Computer Use、图像生成或 PDF 转换器。可用则用；不可用则走
确定性 SVG/PDF/PPTX，并在交付说明中写明缺什么。未检查磁盘文件前，不得声称导出成功。

## 官方文档

- [Agent Skills open standard](https://agentskills.io/)
- [Claude Code skills](https://code.claude.com/docs/en/skills)
- [Codex skills](https://developers.openai.com/codex/skills/)
- [Cursor Agent Skills](https://cursor.com/docs/context/skills)
