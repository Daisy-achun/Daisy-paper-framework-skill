# 回退说明（删语料前的备份）

清理版权语料前已做完整快照，可用下面任一方式恢复。

## 1. Git tag（本仓库）

```bash
# 查看备份点
git show backup/pre-public-corpus --stat | head

# 整库回到删之前（丢弃其后提交时先确认）
git switch -c restore-full-corpus backup/pre-public-corpus

# 或只取出语料目录到工作区
git checkout backup/pre-public-corpus -- \
  .cursor/skills/paper-framework-diagram/styles/refs_real \
  references/zotero_framework_figs
```

备份提交信息：`backup: full workspace before public skill sanitize`

## 2. 本地 git bundle（不依赖远程）

路径：与本项目同级的 `paper-framework-diagram-backup-pre-public.bundle`（约 63MB，在 `Downloads/` 下）

```bash
git clone ~/Downloads/paper-framework-diagram-backup-pre-public.bundle restored-full
cd restored-full
git checkout backup/pre-public-corpus
```

## 3. 远程（需登录后推送）

已创建私有 Cursor Origin 空库：`hx-chen/paper-framework-diagram-backup`  
（`https://origin.cursor.com/hx-chen/paper-framework-diagram-backup.git`）

本地 remote `origin` 已指向该库。登录后执行：

```bash
export PATH="$HOME/.local/bin:$PATH"
origin auth login
git push -u origin main
git push origin backup/pre-public-corpus
```

**注意：** 若将来把**同一仓库**设为公开，历史里仍含语料。公开分享请用**新的干净仓库**，或仅推送清理后的 orphan 分支；完整语料只留在私有备份。
