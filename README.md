# Computer Science Paper Framework Diagram Skill

把计算机科学论文的 Method、算法、系统描述、公式和参考图，整理成技术语义准确、适合论文排版的
framework / pipeline / architecture / system figure。覆盖系统与软件、算法与理论、数据库、网络、
安全、分布式系统、HCI、AI/ML/CV 等方向。技能会优先产出可编辑的 PPTX，必要时
再提供 SVG、PDF 和高分辨率 PNG/TIFF。

这个仓库按 Agent Skills 开放标准组织，同一套核心指令可以直接用于 **Claude Code、
Codex 和 Cursor**。三个产品读取的目录不同，技能内容保持一致；不需要为每个产品维护
一套不同的提示词。

## 包含的技能

| 技能 | 适用场景 | 直接调用 |
|---|---|---|
| `paper-framework-diagram` | 质量门槛、排版、公式、芯片、可编辑交付 | Claude `/paper-framework-diagram` · Codex `$paper-framework-diagram` · Cursor `/paper-framework-diagram` |
| `cv-paper-architecture-diagram` | 计算机论文端到端流程；名字为兼容旧调用保留，范围涵盖系统、算法、数据库、网络、安全、HCI、AI/ML/CV | Claude `/cv-paper-architecture-diagram` · Codex `$cv-paper-architecture-diagram` · Cursor `/cv-paper-architecture-diagram` |

两个技能可以一起安装。第二个技能负责端到端流程，第一个技能提供必须遵守的质量门槛。
如果只安装一个，`paper-framework-diagram` 是更小、更通用的选择。

## 快速安装

先把仓库克隆到本地：

```bash
git clone https://github.com/Daisy-achun/Daisy-cv-arch-skill.git
cd Daisy-cv-arch-skill
```

### Claude Code

安装到当前项目：

```bash
./scripts/install-skill.sh --target claude --project /path/to/your-project
```

等价目录是 `/path/to/your-project/.claude/skills/`。也可以把某个技能复制到
`~/.claude/skills/`，作为个人技能全局使用。启动 Claude Code 后，可输入
`/paper-framework-diagram` 或让 Claude 根据任务自动调用。

### Codex

安装到当前项目：

```bash
./scripts/install-skill.sh --target codex --project /path/to/your-project
```

Codex 的项目级目录是 `/path/to/your-project/.agents/skills/`；个人技能目录是
`~/.agents/skills/`。Codex 支持 `$paper-framework-diagram` 显式调用，也会根据
frontmatter 的 `description` 自动匹配。修改技能后如果列表没有刷新，重启 Codex。

### Cursor

安装到当前项目：

```bash
./scripts/install-skill.sh --target cursor --project /path/to/your-project
```

Cursor 的项目级目录是 `/path/to/your-project/.cursor/skills/`；个人技能目录是
`~/.cursor/skills/`。在 Agent 对话中输入 `/paper-framework-diagram`，或者直接描述
需求让 Agent 自动选择技能。Cursor 也兼容 `.agents/skills/`、`.claude/skills/` 和
`.codex/skills/`，因此同一仓库可以由多个产品共享。

### 一次安装到三个产品

```bash
./scripts/install-skill.sh --target all --project /path/to/your-project
```

如果直接在这个仓库里使用，三套项目级镜像已经包含在 `.claude/skills/`、
`.agents/skills/` 和 `.cursor/skills/` 中。

## 推荐请求模板

把 Method 文本或 PDF、参考图、已有 PPT、目标 venue、论文栏宽和期望语言一起提供：

```text
使用 paper-framework-diagram，把下面的计算机科学论文 Method / 系统描述 / 算法转成 Fig. 1。
先建立 content truth table，严格按照 Method，不要补写模块、损失、数据集或指标。
参考我提供的论文图的视觉语言，但不要强行套用某一种布局。
优先交付可编辑 PPTX，并在可用时同时导出 SVG/PDF/600-dpi PNG。
检查文字是否越界、芯片是否遮挡文字、公式是否使用真正的上下标，最后报告
实际生成的文件、画布尺寸、假设和工具限制。
```

如果需要保留已有 deck，可以补充：

```text
请先保存版本化副本，保留原有页面和 speaker notes，只修改目标图所在页面。
```

## 技能保证的内容

- Method 是唯一事实来源，不臆造模块、损失、数据集、数字或结果。
- 画布按论文阅读尺寸设计，正文硬下限为 10 pt；能删字就不缩小字号。
- 不允许文字与芯片、图片、连线或卡片边界重叠，也不允许裁切和溢出。
- 数学符号使用真正的下标，例如 `Rₜₐₛₖ` 或 PPTX 的 subscript run；代码 token
  和 JSON key 才保留下划线。
- PPTX 必须由原生文字和形状组成；截图或单张 PNG 不能伪装成可编辑源文件。
- 生成的芯片只表达真实的输入、注意力图、ELA、mask、residual 或输出示例，且不在
  图片中烘焙技术标签。
- 交付前检查最密集 panel、最小字号、箭头方向、导出尺寸和可编辑性。

## 仓库结构

```text
skills/                                  # canonical source，修改这里
  paper-framework-diagram/
    SKILL.md
    references/
    agents/openai.yaml
  cv-paper-architecture-diagram/
    SKILL.md
    references/
.claude/skills/                           # Claude Code 镜像
.agents/skills/                           # Codex / Agent Skills 镜像
.cursor/skills/                           # Cursor 镜像
scripts/install-skill.sh                  # 安装到任意项目
scripts/sync-skills.sh                    # 同步三套镜像
scripts/validate-skills.sh                # 校验 frontmatter、引用和镜像
references/                               # 根目录阅读副本
```

修改 `skills/` 下的 canonical 文件后运行：

```bash
./scripts/sync-skills.sh
./scripts/validate-skills.sh
```

不要只修改某个宿主目录，否则下一次同步会覆盖该改动。

## 工具限制与降级策略

技能不假设宿主一定有 PowerPoint、Computer Use、图像生成或 PDF 转换器。可用时使用
宿主提供的 GUI 和导出工具；不可用时继续使用确定性的 SVG/PDF/PPTX 路径，并在交付说明
中明确哪些文件无法生成。任何产品都不能在没有检查磁盘文件的情况下声称导出成功。

## 官方格式说明

- [Claude Code skills](https://code.claude.com/docs/en/skills)
- [Codex build skills](https://developers.openai.com/codex/skills/)
- [Cursor Agent Skills](https://cursor.com/docs/context/skills)
- [Agent Skills open standard](https://agentskills.io/)

## License

详见仓库许可证文件（如有）。
