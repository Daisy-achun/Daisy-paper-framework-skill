# 回退说明

清理不宜公开的第三方图之前，已做完整快照。

## 1. Git tag

```bash
git show backup/pre-public-corpus --stat | head

git switch -c restore-full backup/pre-public-corpus

# 或只恢复参考图目录
git checkout backup/pre-public-corpus -- \
  .cursor/skills/paper-framework-diagram/styles/refs_real \
  references/zotero_framework_figs
```

## 2. 本地 git bundle

与本项目同级：`~/Downloads/paper-framework-diagram-backup-pre-public.bundle`

```bash
git clone ~/Downloads/paper-framework-diagram-backup-pre-public.bundle restored-full
cd restored-full
git checkout backup/pre-public-corpus
```

## 3. 远程私有备份

`hx-chen/paper-framework-diagram-backup`（Cursor Origin，private）  
已含 `main` 与 tag `backup/pre-public-corpus`。

**勿把含历史快照的同一仓库直接公开**；对外分享用清理后的树或新的干净仓库。
