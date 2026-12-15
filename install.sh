#!/usr/bin/env bash
# Build and install IBus Bamboo with its GTK control panel and V/E tray icon.
# Same steps on every desktop (Ubuntu GNOME, Linux Mint Cinnamon, ...).
#
#   ./install.sh              install or update (asks for the sudo password)
#   ./install.sh --build      run the tests and build only, no sudo
#   ./install.sh --uninstall  remove everything this script installed
#
# Run it from a normal terminal inside your desktop session.
set -euo pipefail
cd "$(dirname "$0")"

PREFIX=/usr
LIB=$PREFIX/lib/ibus-bamboo
SHARE=$PREFIX/share/ibus-bamboo
BIN=$PREFIX/bin
COMPONENT=$PREFIX/share/ibus/component/bamboo.xml
APP=$PREFIX/share/applications/ibus-setup-Bamboo.desktop
AUTOSTART=/etc/xdg/autostart
TARGET=$LIB/ibus-engine-bamboo
OUT=build/ibus-engine-bamboo
GNOME_IBUS=org.freedesktop.IBus.session.GNOME.service
DEPS=(ibus git make golang-go gcc libx11-dev libxtst-dev libgtk-3-dev
      python3-gi gir1.2-gtk-3.0 gir1.2-ibus-1.0)
# Tray backends: XApp (Cinnamon, MATE, Xfce), AppIndicator (GNOME). Either one works.
TRAY_DEPS=(gir1.2-xapp-1.0 gir1.2-ayatanaappindicator3-0.1)

say() { printf '>> %s\n' "$*"; }
die() { printf '!! %s\n' "$*" >&2; exit 1; }
is_gnome() { [[ "${XDG_CURRENT_DESKTOP:-}" == *GNOME* ]]; }
ibus_running() { pgrep -u "$(id -u)" -x ibus-daemon >/dev/null; }
installed() { dpkg-query -W -f='${Status}' "$1" 2>/dev/null | grep -q 'install ok installed'; }

install_deps() {
    if ! command -v apt-get >/dev/null; then
        say "Không phải hệ apt. Hãy tự cài tương đương: ${DEPS[*]} ${TRAY_DEPS[*]}"
        return
    fi
    local missing=() tray=() p
    for p in "${DEPS[@]}"; do installed "$p" || missing+=("$p"); done
    for p in "${TRAY_DEPS[@]}"; do installed "$p" || tray+=("$p"); done
    ((${#missing[@]} + ${#tray[@]})) || return 0
    say "Cài các gói còn thiếu: ${missing[*]} ${tray[*]}"
    sudo apt-get update -qq
    ((${#missing[@]} == 0)) || sudo apt-get install -y "${missing[@]}"
    for p in "${tray[@]}"; do
        sudo apt-get install -y "$p" || say "Không cài được $p (bỏ qua, chỉ cần một trong hai gói tray)"
    done
}

build() {
    # Linuxbrew's binutils breaks cgo linking against system X11/GTK libs,
    # so build with the system toolchain and only borrow the go binary.
    local go_bin version
    go_bin="$(command -v go)" || die "Không tìm thấy go."
    export PATH="/usr/bin:/bin:$(dirname "$(readlink -f "$go_bin")")"
    export CC=/usr/bin/gcc CGO_ENABLED=1
    version="$(sed -n 's/^version="\(.*\)"/\1/p' scripts/build)-local-$(git rev-parse --short HEAD 2>/dev/null || echo src)"
    say "go test"
    go test -mod=vendor .
    say "go build ($version)"
    mkdir -p build
    go build -mod=vendor -ldflags "-w -s -X main.Version=${version}" -o "$OUT" .
}

restart_ibus() {
    # On GNOME, do NOT use `ibus restart`: on Ubuntu 22.04 it stops the
    # systemd-managed daemon without starting it again.
    if systemctl --user is-active --quiet "$GNOME_IBUS" 2>/dev/null; then
        RESTART="systemctl --user restart $GNOME_IBUS"
    else
        RESTART="ibus restart --type=direct"
    fi
    if ! ibus_running; then
        say "IBus chưa chạy, bỏ qua bước khởi động lại."
        return
    fi
    say "Khởi động lại IBus"
    $RESTART || say "Không khởi động lại được IBus, hãy đăng xuất rồi đăng nhập lại."
    for _ in $(seq 1 20); do ibus engine >/dev/null 2>&1 && return; sleep 0.5; done
}

remove_old_user_install() {
    # Earlier versions installed into ~/.local; IBus would see two Bamboos.
    local l=$HOME/.local f
    [[ -e $l/share/ibus/component/bamboo.xml || -e $l/lib/ibus-bamboo || -e $l/bin/bamboo-panel ]] || return 0
    say "Gỡ bản cài cũ trong ~/.local"
    pkill -u "$(id -u)" -f "$l/bin/bamboo-tray" 2>/dev/null || true
    rm -rf "$l/lib/ibus-bamboo" "$l/share/ibus-bamboo" "$l/share/ibus/component/bamboo.xml" \
           "$l/bin/bamboo-panel" "$l/bin/bamboo-tray" "$l/bin/bamboo-login" \
           "$l/share/applications/ibus-setup-Bamboo.desktop"
    for f in "$HOME/.config/autostart/bamboo-login.desktop" "$HOME/.config/autostart/bamboo-tray.desktop"; do
        if [[ -f $f ]] && grep -q "$l/bin" "$f"; then rm -f "$f"; fi
    done
    ibus write-cache 2>/dev/null || true
}

enable_bamboo() {
    # Add Bamboo to the input methods the desktop cycles through.
    if is_gnome; then
        add_to_list org.gnome.desktop.input-sources sources "('ibus', 'Bamboo')" "('xkb', 'us')"
    else
        add_to_list org.freedesktop.ibus.general preload-engines "'Bamboo'" "'xkb:us::eng'"
    fi
}

add_to_list() {  # add_to_list SCHEMA KEY ITEM FIRST_ITEM_IF_EMPTY
    local current new
    current=$(gsettings get "$1" "$2" 2>/dev/null) || return 0
    new=$(python3 - "$current" "$3" "$4" <<'EOF'
import ast, sys
cur, item, first = sys.argv[1], ast.literal_eval(sys.argv[2]), ast.literal_eval(sys.argv[3])
items = ast.literal_eval(cur.split(' ', 1)[1] if cur.startswith('@') else cur)
if item in items:
    sys.exit(0)
items = (items or [first]) + [item]
print(repr(items))
EOF
)
    [[ -z $new ]] && return 0
    say "Thêm Bamboo vào danh sách bộ gõ ($1 $2)"
    gsettings set "$1" "$2" "$new"
}

write_root() {  # write_root PATH < content
    sudo tee "$1" >/dev/null
}

install_files() {
    BACKUP=""
    if [[ -e $TARGET ]] && ! cmp -s "$OUT" "$TARGET"; then
        BACKUP="$TARGET.bak-$(date +%Y%m%d-%H%M%S)"
        say "Sao lưu engine cũ: $BACKUP"
        sudo cp -p "$TARGET" "$BACKUP"
    fi
    say "Cài vào $PREFIX"
    sudo install -d "$LIB" "$SHARE" "$BIN" "$(dirname "$COMPONENT")" "$(dirname "$APP")" "$AUTOSTART"
    sudo install -m755 "$OUT" "$TARGET"
    sudo cp -R -f icons data "$SHARE/"
    sudo install -m644 ui/bamboo-panel.css "$SHARE/"
    sudo install -m755 ui/bamboo-panel.py "$BIN/bamboo-panel"
    sudo install -m755 ui/bamboo-tray.py "$BIN/bamboo-tray"
    sudo install -m755 scripts/bamboo-login "$BIN/bamboo-login"
    sed "s|<setup>[^<]*</setup>|<setup>$BIN/bamboo-panel</setup>|" data/bamboo.xml | write_root "$COMPONENT"
    write_root "$APP" <<DESKTOP
[Desktop Entry]
Type=Application
Name=Bamboo – Bộ gõ tiếng Việt
Comment=Bảng điều khiển bộ gõ Bamboo
Keywords=UniKey;Telex;VNI;IBus;Vietnamese;
Exec=$BIN/bamboo-panel
Icon=$SHARE/icons/bamboo-panel.svg
Terminal=false
Categories=Settings;
DESKTOP
    write_root "$AUTOSTART/bamboo-tray.desktop" <<DESKTOP
[Desktop Entry]
Type=Application
Name=Bamboo – Biểu tượng Việt / Anh
Exec=$BIN/bamboo-tray
Icon=$SHARE/icons/bamboo-panel.svg
X-GNOME-Autostart-Delay=5
Terminal=false
DESKTOP
    # GNOME picks the input source itself (Settings → Input Sources).
    write_root "$AUTOSTART/bamboo-login.desktop" <<DESKTOP
[Desktop Entry]
Type=Application
Name=Bamboo – Bật tiếng Việt khi đăng nhập
Exec=$BIN/bamboo-login
NotShowIn=GNOME;
X-GNOME-Autostart-Delay=3
Terminal=false
DESKTOP
}

start_tray() {
    [[ -n ${DISPLAY:-}${WAYLAND_DISPLAY:-} ]] || return 0
    pgrep -u "$(id -u)" -f "python3 .*bin/bamboo-tray" >/dev/null && pkill -u "$(id -u)" -f "python3 .*bin/bamboo-tray"
    setsid -f "$BIN/bamboo-tray" </dev/null >/dev/null 2>&1 || true
}

uninstall() {
    say "Gỡ IBus Bamboo khỏi $PREFIX"
    pkill -u "$(id -u)" -f "python3 .*bin/bamboo-tray" 2>/dev/null || true
    sudo rm -rf "$LIB" "$SHARE" "$COMPONENT" "$APP" \
                "$BIN/bamboo-panel" "$BIN/bamboo-tray" "$BIN/bamboo-login" \
                "$AUTOSTART/bamboo-tray.desktop" "$AUTOSTART/bamboo-login.desktop"
    rm -f "$HOME/.config/autostart/bamboo-tray.desktop" "$HOME/.config/autostart/bamboo-login.desktop"
    remove_old_user_install
    restart_ibus
    say "Đã gỡ. Cấu hình trong ~/.config/ibus-bamboo được giữ lại."
}

case "${1:-}" in
    --build) build; exit 0 ;;
    --uninstall) uninstall; exit 0 ;;
    "") ;;
    *) sed -n '2,9p' "$0" | sed 's/^# \{0,1\}//'; exit 2 ;;
esac

[[ $(id -u) != 0 ]] || die "Chạy bằng tài khoản thường, không dùng sudo. Script sẽ tự hỏi mật khẩu khi cần."
if command -v dpkg-query >/dev/null && installed ibus-bamboo; then
    die "Đang có gói ibus-bamboo từ apt/PPA. Gỡ trước: sudo apt remove ibus-bamboo"
fi

install_deps
build
remove_old_user_install
install_files
if ! ibus_running && ! is_gnome && command -v im-config >/dev/null; then
    say "Chọn IBus làm bộ gõ của hệ thống (im-config -n ibus)"
    im-config -n ibus || true
    NEED_RELOGIN=1
fi
restart_ibus
enable_bamboo
start_tray

echo
say "Xong. Mở 'Bamboo – Bộ gõ tiếng Việt' trong menu ứng dụng để chỉnh thiết lập."
[[ -z ${NEED_RELOGIN:-} ]] || say "Hãy đăng xuất rồi đăng nhập lại để IBus khởi động."
say "Mở lại các ứng dụng đang chạy (Zed, trình duyệt...) để chúng kết nối lại với IBus."
if [[ -n $BACKUP ]]; then
    say "Quay lại bản cũ: sudo install -m755 $BACKUP $TARGET && $RESTART"
fi
