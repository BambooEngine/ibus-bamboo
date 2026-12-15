#!/usr/bin/env bash
# Build ibus-bamboo from this checkout and install the engine binary locally.
#
#   scripts/local-install.sh          # test + build + install + restart ibus
#                                     # (full install if bamboo is not installed yet)
#   scripts/local-install.sh --build  # test + build only (no sudo)
#
# Needs a real terminal (sudo asks for a password).
set -euo pipefail

cd "$(dirname "$0")/.."

TARGET=/usr/lib/ibus-bamboo/ibus-engine-bamboo
GNOME_IBUS=org.freedesktop.IBus.session.GNOME.service
OUT=build/ibus-engine-bamboo
VERSION="$(sed -n 's/^version="\(.*\)"/\1/p' scripts/build)-local-$(git rev-parse --short HEAD)"

# Linuxbrew's binutils breaks cgo linking against system X11/GTK libs,
# so build with the system toolchain and only borrow the go binary.
GO_BIN="$(command -v go)"
export PATH="/usr/bin:/bin:$(dirname "$(readlink -f "$GO_BIN")")"
export CC=/usr/bin/gcc CGO_ENABLED=1

echo ">> go test"
go test -mod=vendor .

echo ">> go build ($VERSION)"
mkdir -p build
go build -mod=vendor -ldflags "-w -s -X main.Version=${VERSION}" -o "$OUT" .
echo "   built $OUT"

[[ "${1:-}" == "--build" ]] && exit 0

# Both installs register org.freedesktop.IBus.bamboo; IBus would only use one.
if [[ -e "$HOME/.local/share/ibus/component/bamboo.xml" ]]; then
    echo "!! Bamboo is already installed per-user by scripts/install-user." >&2
    echo "   Keep that install (rerun scripts/install-user to update it), or remove it first:" >&2
    echo "   rm -rf ~/.local/share/ibus/component/bamboo.xml ~/.local/lib/ibus-bamboo ~/.local/share/ibus-bamboo" >&2
    exit 1
fi

if [[ ! -e "$TARGET" ]]; then
    # Fresh machine: install engine + icons + data + ibus component file.
    echo ">> bamboo not installed yet, doing a full install into /usr"
    # scripts/install expects the binary here; keep one left by `make`.
    [[ -e ./ibus-engine-bamboo ]] && KEEP=1 || KEEP=""
    cp -f "$OUT" ./ibus-engine-bamboo
    sudo sh scripts/install /usr ""
    [[ -n "$KEEP" ]] || rm -f ./ibus-engine-bamboo
    BACKUP=""
elif cmp -s "$OUT" "$TARGET"; then
    echo ">> installed binary is already identical, nothing to do"
    exit 0
else
    BACKUP="${TARGET}.bak-$(date +%Y%m%d-%H%M%S)"
    echo ">> backup $TARGET -> $BACKUP"
    sudo cp -p "$TARGET" "$BACKUP"
    echo ">> install $OUT -> $TARGET"
    sudo install -m755 "$OUT" "$TARGET"
fi

# On GNOME, do NOT use `ibus restart`: on Ubuntu 22.04 it stops the
# systemd-managed daemon without starting it again. Other desktops
# (e.g. Linux Mint Cinnamon) start ibus-daemon directly, without that unit.
echo ">> restart ibus"
if systemctl --user is-active --quiet "$GNOME_IBUS" 2>/dev/null; then
    RESTART="systemctl --user restart $GNOME_IBUS"
else
    RESTART="ibus restart --type=direct"
fi
$RESTART

echo "Done. Restart Zed (and other XIM apps) so they reconnect to ibus."
if [[ -n "$BACKUP" ]]; then
    echo "Rollback: sudo install -m755 $BACKUP $TARGET && $RESTART"
fi
