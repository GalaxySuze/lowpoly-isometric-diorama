#!/usr/bin/env bash
# LowPoly Isometric Diorama 技能安装脚本
# 支持工具：WorkBuddy（~/.workbuddy/skills）、Codex（~/.codex/skills）、Claude Code（~/.claude/skills）
#
# 用法：
#   bash scripts/install.sh                        # 默认安装到全部支持的 Agent（软链）
#   bash scripts/install.sh --tool workbuddy       # 仅安装到指定工具：workbuddy | codex | claude | all
#   bash scripts/install.sh --check [--tool codex] # 只校验不安装
#   bash scripts/install.sh --with-claude-command  # 额外把斜杠命令模板拷入 ~/.claude/commands/
set -euo pipefail

PROJ="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd -P)"
NAME="lowpoly-isometric-diorama"
TOOL="all"
MODE="install"
WITH_CMD=0

while [[ $# -gt 0 ]]; do
  case "$1" in
    --tool)
      [[ $# -ge 2 ]] || { echo "缺少 --tool 参数值" >&2; exit 2; }
      TOOL="$2"; shift 2 ;;
    --check)
      MODE="check"; shift ;;
    --with-claude-command)
      WITH_CMD=1; shift ;;
    *)
      echo "未知参数: $1（可用：--tool workbuddy|codex|claude|all | --check | --with-claude-command）" >&2; exit 2 ;;
  esac
done

case "$TOOL" in
  workbuddy) TOOLS=("workbuddy") ;;
  codex)     TOOLS=("codex") ;;
  claude)    TOOLS=("claude") ;;
  all)       TOOLS=("workbuddy" "codex" "claude") ;;
  *) echo "不支持的 --tool 值: $TOOL（可选 workbuddy | codex | claude | all）" >&2; exit 2 ;;
esac

dir_for_tool() {
  case "$1" in
    workbuddy) printf '%s' "$HOME/.workbuddy/skills" ;;
    codex)     printf '%s' "$HOME/.codex/skills" ;;
    claude)    printf '%s' "$HOME/.claude/skills" ;;
  esac
}

link_one() {
  local target="$1"
  local parent ts
  parent="$(dirname "$target")"
  mkdir -p "$parent"
  if [[ -L "$target" && "$(cd "$target" 2>/dev/null && pwd -P)" == "$PROJ" ]]; then
    echo "  [跳过] 已链接到本包: $target"
    return
  fi
  if [[ -L "$target" ]]; then
    rm -f "$target"
    ln -s "$PROJ" "$target"
    echo "  [更新链接] $target -> $PROJ"
  elif [[ -e "$target" ]]; then
    ts="$(date +%Y%m%d-%H%M%S)"
    mv "$target" "${target}.bak-${ts}"
    ln -s "$PROJ" "$target"
    echo "  [备份后链接] ${target}.bak-${ts} 已备份，$target -> $PROJ"
  else
    ln -s "$PROJ" "$target"
    echo "  [链接] $target -> $PROJ"
  fi
}

bad=0
if [[ "$MODE" == "check" ]]; then
  echo "== 安装状态校验 =="
  for t in "${TOOLS[@]}"; do
    base="$(dir_for_tool "$t")"
    target="$base/$NAME"
    printf '  [%s] %s : ' "$t" "$target"
    if [[ ! -e "$target" && ! -L "$target" ]]; then
      echo "未安装"; bad=1; continue
    fi
    if [[ ! -f "$target/SKILL.md" ]]; then
      echo "异常（未读到 SKILL.md）"; bad=1; continue
    fi
    real="$(cd "$target" && pwd -P)"
    if [[ "$real" == "$PROJ" ]]; then
      echo "正常（指向当前包）"
    else
      echo "已安装，但指向其他副本: $real"
    fi
  done
  if [[ "$WITH_CMD" -eq 1 || "$TOOL" == "claude" ]]; then
    cf="$HOME/.claude/commands/lowpoly-diorama.md"
    if [[ -f "$cf" ]]; then echo "  [claude 命令] $cf 存在"; else echo "  [claude 命令] 未安装（可选，加 --with-claude-command 安装）"; fi
  fi
  [[ "$bad" -eq 0 ]] && echo "校验完成：所选工具技能文件均可正常读取。" || { echo "存在未安装或异常项。" >&2; exit 1; }
  exit 0
fi

echo "== 安装 LowPoly Isometric Diorama Skill =="
for t in "${TOOLS[@]}"; do
  target="$(dir_for_tool "$t")/$NAME"
  link_one "$target"
done

if [[ "$WITH_CMD" -eq 1 ]]; then
  cdir="$HOME/.claude/commands"
  mkdir -p "$cdir"
  cp "$PROJ/templates/lowpoly-diorama.md" "$cdir/lowpoly-diorama.md"
  echo "  [Claude Code 斜杠命令] 已复制到 $cdir/lowpoly-diorama.md"
fi

echo "完成。校验命令：bash scripts/install.sh --check --tool $TOOL"
echo "安装后请新建或重启 AI 会话以加载 Skill。"
