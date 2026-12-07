#!/usr/bin/env bash
# TermKata — one-command dev setup for Termux, Linux and macOS.
# Usage: bash setup.sh [--profile base|web|python|full] [--dry-run] [--doctor] [--git-name N --git-email E]
set -euo pipefail
PROFILE=base; DRY=0; DOCTOR=0; GN=""; GE=""
while [ $# -gt 0 ]; do case "$1" in
  --profile) PROFILE="${2:?}"; shift;; --dry-run) DRY=1;; --doctor) DOCTOR=1;;
  --git-name) GN="${2:?}"; shift;; --git-email) GE="${2:?}"; shift;;
  -h|--help) sed -n '2,3p' "$0"; exit 0;; *) echo "Unknown option: $1"; exit 1;; esac; shift; done

say() { printf '\033[1;32m==>\033[0m %s\n' "$*"; }
run() { if [ "$DRY" = 1 ]; then echo "[dry-run] $*"; else "$@"; fi; }
have() { command -v "$1" >/dev/null 2>&1; }

if [ -n "${TERMUX_VERSION:-}" ] || [ -d /data/data/com.termux ]; then OS=termux
elif [ "$(uname -s)" = Darwin ]; then OS=macos
else OS=linux; fi
SUDO=""; [ "$OS" = linux ] && [ "$(id -u)" -ne 0 ] && have sudo && SUDO=sudo

doctor() {
  say "Environment: $OS ($(uname -m))"
  for t in git curl node npm python3 pip ssh; do
    if have "$t"; then printf '  ok   %-8s %s\n' "$t" "$("$t" --version 2>&1 | head -1)"; else printf '  MISSING %s\n' "$t"; fi
  done
  [ -f "$HOME/.ssh/id_ed25519" ] && echo "  ok   ssh key" || echo "  MISSING ssh key (run setup without --doctor)"
  git config --global user.email >/dev/null 2>&1 && echo "  ok   git identity" || echo "  MISSING git identity"
}
[ "$DOCTOR" = 1 ] && { doctor; exit 0; }

pm_install() {
  case "$OS" in
    termux) run pkg install -y "$@";;
    macos)  have brew || { echo "Install Homebrew first: https://brew.sh"; exit 1; }; run brew install "$@";;
    linux)
      if have apt-get; then run $SUDO apt-get install -y "$@"
      elif have dnf; then run $SUDO dnf install -y "$@"
      elif have pacman; then run $SUDO pacman -S --noconfirm "$@"
      else echo "No supported package manager found"; exit 1; fi;;
  esac
}
name() { # map generic names to per-platform package names
  case "$1:$OS" in
    python:termux|python:macos) echo python;; python:linux) echo python3;;
    pip:linux) have pacman && echo python-pip || echo python3-pip;; pip:*) echo "";;
    ssh:termux) echo openssh;; ssh:linux) have pacman && echo openssh || echo openssh-client;; ssh:macos) echo "";;
    node:macos) echo node;; node:*) echo nodejs;; npm:termux|npm:macos) echo "";; npm:linux) have pacman && echo npm || echo npm;;
    *) echo "$1";;
  esac
}
install_list() { local p=(); for g in "$@"; do n=$(name "$g"); [ -n "$n" ] && p+=("$n"); done; [ ${#p[@]} -gt 0 ] && pm_install "${p[@]}" || true; }

say "TermKata setup — $OS, profile: $PROFILE"
case "$OS" in termux) run pkg update -y && run pkg upgrade -y;; linux) have apt-get && run $SUDO apt-get update -y;; esac
install_list git curl ssh
case "$PROFILE" in
  base) ;;
  web) install_list node npm;;
  python) install_list python pip;;
  full) install_list node npm python pip;;
  *) echo "Unknown profile: $PROFILE"; exit 1;;
esac

if [ -n "$GN" ] && [ -n "$GE" ]; then
  say "Configuring git identity"; run git config --global user.name "$GN"; run git config --global user.email "$GE"
fi
if [ ! -f "$HOME/.ssh/id_ed25519" ] && [ -n "$GE" ]; then
  say "Generating SSH key"; run mkdir -p "$HOME/.ssh"; run ssh-keygen -t ed25519 -C "$GE" -f "$HOME/.ssh/id_ed25519" -N ""
  [ "$DRY" = 0 ] && { echo "Add this public key to GitHub:"; cat "$HOME/.ssh/id_ed25519.pub"; }
fi
[ "$OS" = termux ] && [ ! -d "$HOME/storage" ] && say "Tip: run termux-setup-storage to access phone files"
say "Done. Check anytime with: bash setup.sh --doctor"; [ "$DRY" = 1 ] || doctor
