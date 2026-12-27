#!/usr/bin/env bash
# Low-Poly 等距微缩景 技能包安装器
#
# 真源由本脚本位置推导（**不写死绝对路径**）：从仓库运行 → 指向仓库；
# 从 ~/Code/AIAgent/releases/lowpoly 运行 → 指向 stable checkout。
# 这是「可发布」的前提——写死路径会让从 release 面安装时仍指回开发面，隔离失效。
#
# 用法：
#   bash scripts/install.sh            # skill 软链 + /lowpoly-diorama 命令
#   bash scripts/install.sh --all      # 额外装 codebuddy / qoder / trae 的命令
#   bash scripts/install.sh --check    # 只校验不安装
#
# 注意：skill 用软链（单一真源）；**斜杠命令是拷贝**（各工具 commands 目录格式不同），
# 改了 templates/lowpoly-diorama.md 必须重跑本脚本，否则命令与 skill 版本不一致。
set -euo pipefail

PROJ="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd -P)"
NAME="lowpoly-isometric-diorama"
CMD="lowpoly-diorama.md"
CMD_SRC="templates/lowpoly-diorama.md"
TS="$(date +%Y%m%d-%H%M%S)"
MODE="install"

case "${1:-}" in
  --check) MODE="check" ;;
  --all)   MODE="install-all" ;;
  "")      MODE="install" ;;
  *) echo "未知参数: $1（可用：--all | --check）" >&2; exit 2 ;;
esac

SKILL_TARGETS=("$HOME/.workbuddy/skills/$NAME" "$HOME/.claude/skills/$NAME")
CMD_TARGETS=("$HOME/.claude/commands")
if [ "$MODE" = "install-all" ]; then
  SKILL_TARGETS+=("$HOME/.codebuddy/skills/$NAME")
  CMD_TARGETS+=("$HOME/.qoder/commands" "$HOME/.trae/commands")
fi

# ---------- 校验 ----------
if [ "$MODE" = "check" ]; then
  bad=0
  for t in "${SKILL_TARGETS[@]}"; do
    printf '%s  ' "$t"
    if [ ! -e "$t" ] && [ ! -L "$t" ]; then
      echo "✗ 未安装"; bad=1; continue
    fi
    if [ -L "$t" ] && [ ! -e "$t" ]; then
      echo "✗ 悬空链接 → $(readlink "$t")"; bad=1; continue
    fi
    if [ ! -f "$t/SKILL.md" ]; then echo "✗ 缺 SKILL.md"; bad=1; continue; fi
    if [ -L "$t" ]; then
      real="$(cd "$t" && pwd -P)"
      case "$real" in
        "$PROJ") echo "✓ symlink → 本包目录（改一处即生效）" ;;
        *) echo "✗ 指向别处 → $real"; bad=1 ;;
      esac
    else
      echo "! 实体目录（不随仓库更新，建议重装为软链）"
    fi
  done

  for dir in "${CMD_TARGETS[@]}"; do
    t="$dir/$CMD"
    printf '%s  ' "$t"
    if [ ! -f "$t" ]; then echo "✗ 未安装"; bad=1; continue; fi
    if cmp -s "$t" "$PROJ/templates/$CMD"; then
      echo "✓ 与本仓库一致"
    else
      echo "! 与 templates/$CMD 不一致（改了命令需重跑安装脚本）"
    fi
  done

  echo ""
  if [ "$bad" -eq 1 ]; then
    echo "不一致：重跑 bash scripts/install.sh 修复" >&2
    exit 1
  fi
  echo "一致：全部正常 ✓"
  exit 0
fi

# ---------- 安装 ----------
backup_then_link() {
  local target="$1"
  local parent
  parent="$(dirname "$target")"
  mkdir -p "$parent"
  if [ -L "$target" ] && [ "$(cd "$target" && pwd -P)" = "$PROJ" ]; then
    echo "  [跳过] 已就位: $target"
  elif [ -L "$target" ]; then
    rm -f "$target"
    ln -s "$PROJ" "$target"
    echo "  [链接] $target -> $PROJ"
  elif [ -e "$target" ]; then
    mv "$target" "${target}.bak-$TS"
    ln -s "$PROJ" "$target"
    echo "  [备份] ${target}.bak-$TS"
    echo "  [链接] $target -> $PROJ"
  else
    ln -s "$PROJ" "$target"
    echo "  [链接] $target -> $PROJ"
  fi
}

install_cmd() {
  local dir="$1"
  mkdir -p "$dir"
  local target="$dir/$CMD"
  if [ -e "$target" ] && [ ! -L "$target" ]; then
    if cmp -s "$target" "$PROJ/templates/$CMD"; then
      echo "  [跳过] 已是最新: $target"
      return
    fi
    mv "$target" "${target}.bak-$TS"
    echo "  [备份] $target"
  fi
  cp "$PROJ/templates/$CMD" "$target"
  echo "  [命令] $target"
}

echo "== 安装 Low-Poly 等距微缩景 技能包 =="
echo "真源: $PROJ"
echo

echo "-- Skill（软链接，保证单一真源）--"
for t in "${SKILL_TARGETS[@]}"; do backup_then_link "$t"; done

echo "-- Command（斜杠命令 /lowpoly-diorama）--"
for d in "${CMD_TARGETS[@]}"; do install_cmd "$d"; done

# WorkBuddy 目前没有 commands 目录（2026-10-07 实测不存在）；若未来支持则顺手装上
if [ -d "$HOME/.workbuddy/commands" ]; then
  echo "-- WorkBuddy 命令目录（存在才装）--"
  install_cmd "$HOME/.workbuddy/commands"
else
  echo "  [跳过] ~/.workbuddy/commands 不存在 —— WorkBuddy 侧走 skill 软链，不装命令"
fi

echo
echo "完成。校验：bash scripts/install.sh --check"
echo "  python3 $PROJ/scripts/gen_prompt.py --subject '蒙德风车小镇'"
