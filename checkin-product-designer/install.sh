#!/usr/bin/env bash
# 把本技能装到所有检测到的 AI agent 技能目录。
#
# 用法：
#   ./install.sh              # 装到所有已检测到的目录
#   ./install.sh --dry-run    # 只显示会装到哪，不实际复制
#   ./install.sh --target ~/.agents/skills   # 只装到指定目录
#   ./install.sh --uninstall  # 从所有目录移除

set -euo pipefail

SKILL_NAME="checkin-product-designer"
SRC_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DRY_RUN=0
UNINSTALL=0
CUSTOM_TARGET=""

while [[ $# -gt 0 ]]; do
  case "$1" in
    --dry-run)   DRY_RUN=1; shift ;;
    --uninstall) UNINSTALL=1; shift ;;
    --target)    CUSTOM_TARGET="$2"; shift 2 ;;
    -h|--help)
      sed -n '2,8p' "${BASH_SOURCE[0]}" | sed 's/^# \{0,1\}//'
      exit 0 ;;
    *) echo "未知参数: $1" >&2; exit 1 ;;
  esac
done

# 已检测到的目录 → 目标。存在即装；不存在但父目录在的，也装（覆盖主流工具）
TARGETS=()
if [[ -n "$CUSTOM_TARGET" ]]; then
  TARGETS=("$CUSTOM_TARGET")
else
  # 标准路径：装了任何遵循 Agent Skills 标准的工具都会用到
  for d in "$HOME/.agents/skills" "$HOME/.codex/skills" "$HOME/.claude/skills" "$HOME/.cursor/skills"; do
    TARGETS+=("$d")
  done
  # WorkBuddy（如果存在）
  if [[ -d "$HOME/.workbuddy/skills" ]]; then
    TARGETS+=("$HOME/.workbuddy/skills")
  fi
fi

if [[ $UNINSTALL -eq 1 ]]; then
  echo "移除 $SKILL_NAME"
  for t in "${TARGETS[@]}"; do
    if [[ -d "$t/$SKILL_NAME" ]]; then
      if [[ $DRY_RUN -eq 1 ]]; then
        echo "  [dry-run] 会删除 ${t}/${SKILL_NAME}"
      else
        rm -rf "$t/$SKILL_NAME"
        echo "  ✅ 已删除 ${t}/${SKILL_NAME}"
      fi
    fi
  done
  exit 0
fi

echo "安装 ${SKILL_NAME}"
echo "来源: ${SRC_DIR}"
echo ""

installed=0
for t in "${TARGETS[@]}"; do
  parent="$(dirname "$t")"
  # 工具主目录存在才装，避免给没装的工具造垃圾目录
  if [[ ! -d "$parent" ]]; then
    echo "  ⏭  跳过 ${t}（${parent} 不存在，该工具可能未安装）"
    continue
  fi

  if [[ $DRY_RUN -eq 1 ]]; then
    echo "  [dry-run] 会装到 ${t}/${SKILL_NAME}"
    installed=$((installed+1))
    continue
  fi

  mkdir -p "$t"
  rm -rf "$t/$SKILL_NAME"
  # 只复制技能本体，排除仓库元数据和生成物
  mkdir -p "$t/$SKILL_NAME"
  ( cd "$SRC_DIR" && \
    for item in SKILL.md references scripts assets README.md LICENSE; do
      [[ -e "$item" ]] && cp -R "$item" "$t/$SKILL_NAME/"
    done )
  echo "  ✅ ${t}/${SKILL_NAME}"
  installed=$((installed+1))
done

echo ""
if [[ $installed -eq 0 ]]; then
  echo "⚠️  没有检测到任何目标目录。"
  echo "   请先确认已安装 Codex / Claude Code / Cursor / WorkBuddy 之一，"
  echo "   或手动指定：./install.sh --target ~/你的目录/skills"
  exit 1
fi

echo "装好了 ${installed} 处。重开对应的 agent 会话即可生效。"
echo ""
echo "验证（Codex 示例）:"
echo "  codex exec --skip-git-repo-check \"你现在有哪些 skill 可用？\""
echo ""
echo "⚠️ 注意：部分 agent 默认沙箱为只读，读不到技能文件。"
echo "   若技能未生效，需在 config 里放开技能目录读取权限。"
