#!/bin/bash
# Runs inside the test container (see run.sh). Follows the README install
# steps on a clean Ubuntu and checks each result. Artifacts go to /out.
set -u
OUT=/out
SRC=~/ibus-bamboo
HERE=/src/tests/distro
ENGINE=/usr/lib/ibus-bamboo/ibus-engine-bamboo
PASS=0 FAIL=0
exec > >(tee "$OUT/log.txt") 2>&1

pass() { echo "PASS $*"; PASS=$((PASS + 1)); }
fail() { echo "FAIL $*"; FAIL=$((FAIL + 1)); }
known() { echo "KNOWN $*"; }
check() { local name=$1; shift; if "$@"; then pass "$name"; else fail "$name"; fi; }
section() { echo; echo "=== $*"; }
quiet() { "$@" >>"$OUT/commands.txt" 2>&1; }
wait_for() { for _ in $(seq 1 30); do "$@" >/dev/null 2>&1 && return 0; sleep 0.5; done; return 1; }
engine_proc() { pgrep -a -f 'ibus-engine-bamboo --ibus' | awk '{print $2}'; }
usr_engine_running() { test "$(engine_proc)" = "$ENGINE"; }
bamboo_components() { ibus read-cache 2>/dev/null | grep -c '<exec>[^<]*ibus-engine-bamboo'; }
one_component() { test "$(bamboo_components)" = 1; }
activate_bamboo() { wait_for bash -c 'ibus engine Bamboo; test "$(ibus engine)" = Bamboo'; }
reactivate_usr_engine() {
    pkill -f 'ibus-engine-bamboo --ibus'; sleep 0.5
    activate_bamboo && wait_for usr_engine_running
}
tray_running() { pgrep -f 'python3 .*bin/bamboo-tray' >/dev/null; }
no_tray() { ! tray_running; }
no_bamboo_files() {
    test ! -e /usr/lib/ibus-bamboo -a ! -e /usr/share/ibus-bamboo -a ! -e /usr/bin/bamboo-panel \
         -a ! -e /usr/share/ibus/component/bamboo.xml -a ! -e /etc/xdg/autostart/bamboo-tray.desktop
}

typing() {  # typing NAME KEYS EXPECTED [known]
    pkill -f 'ibus-engine-bamboo --ibus'; sleep 0.5
    activate_bamboo || { fail "$1 (Bamboo not active)"; return; }
    # The engine loads its config and macros asynchronously (go engine.init());
    # keys typed in its first second can be handled with defaults. Warm it up.
    sleep 1; python3 "$HERE/typing_check.py" "a" >/dev/null 2>&1
    local got
    got=$(python3 "$HERE/typing_check.py" "$2" 2>>"$OUT/commands.txt")
    if [ "$got" = "$3" ]; then pass "$1: '$2' -> '$got'"
    elif [ "${4:-}" = known ]; then known "$1: '$2' -> '$got', expected '$3'"
    else fail "$1: '$2' -> '$got', expected '$3'"; fi
}

set_mode() {  # write DefaultInputMode into the engine config
    python3 - "$1" <<'EOF'
import json, sys, pathlib
p = pathlib.Path.home() / '.config/ibus-bamboo/ibus-bamboo.config.json'
c = json.loads(p.read_text()) if p.exists() else {}
c['DefaultInputMode'] = int(sys.argv[1])
p.parent.mkdir(parents=True, exist_ok=True)
p.write_text(json.dumps(c))
EOF
}

fake_old_user_install() {  # what the removed scripts/install-user used to leave behind
    local l=~/.local
    mkdir -p $l/lib/ibus-bamboo $l/share/ibus/component $l/bin ~/.config/autostart
    cp $ENGINE $l/lib/ibus-bamboo/
    sed "s|/usr/|$l/|g" /usr/share/ibus/component/bamboo.xml > $l/share/ibus/component/bamboo.xml
    cp /usr/bin/bamboo-panel /usr/bin/bamboo-tray $l/bin/
    printf '[Desktop Entry]\nType=Application\nExec=%s/bin/bamboo-tray\n' $l > ~/.config/autostart/bamboo-tray.desktop
    IBUS_COMPONENT_PATH="/usr/share/ibus/component:$l/share/ibus/component" ibus write-cache
}

section "Environment"
. /etc/os-release; echo "$PRETTY_NAME"

export DISPLAY=:99 GTK_IM_MODULE=ibus QT_IM_MODULE=ibus XMODIFIERS=@im=ibus NO_AT_BRIDGE=1
export XDG_CURRENT_DESKTOP=X-Cinnamon
Xvfb :99 -screen 0 1600x1000x24 >/dev/null 2>&1 &
wait_for xdpyinfo
eval "$(dbus-launch --sh-syntax)"

cp -a /src "$SRC"
git config --global --add safe.directory '*'
cd "$SRC" && rm -f ibus-engine-bamboo && rm -rf build

section "./install.sh on a clean system, IBus not running yet"
check "install.sh exits 0 (installs packages, builds, installs)" quiet ./install.sh
go version; dpkg-query -W -f='${Package} ${Version}\n' ibus gir1.2-xapp-1.0 gir1.2-ayatanaappindicator3-0.1 2>/dev/null
check "engine installed" test -x $ENGINE
check "panel, tray, login helper installed" test -x /usr/bin/bamboo-panel -a -x /usr/bin/bamboo-tray -a -x /usr/bin/bamboo-login
check "IBus 'Preferences' opens the panel" grep -q '<setup>/usr/bin/bamboo-panel</setup>' /usr/share/ibus/component/bamboo.xml
check "application menu entry" grep -q 'Exec=/usr/bin/bamboo-panel' /usr/share/applications/ibus-setup-Bamboo.desktop
check "tray and login autostart for every user" test -f /etc/xdg/autostart/bamboo-tray.desktop -a -f /etc/xdg/autostart/bamboo-login.desktop
check "login autostart skipped on GNOME" grep -q '^NotShowIn=GNOME;' /etc/xdg/autostart/bamboo-login.desktop
check "Bamboo added to IBus engines" bash -c "gsettings get org.freedesktop.ibus.general preload-engines | grep -q \"'Bamboo'\""

section "./install.sh again with IBus running"
ibus-daemon --xim --daemonize --replace
check "ibus-daemon starts" wait_for ibus engine
check "install.sh exits 0" quiet ./install.sh
check "IBus registers one Bamboo" wait_for one_component
check "Bamboo can be activated" activate_bamboo
check "running engine is the /usr one" wait_for usr_engine_running
check "tray started by install.sh" wait_for tray_running
check "bamboo-login selects Bamboo" bash -c 'ibus engine xkb:us::eng; /usr/bin/bamboo-login && test "$(ibus engine)" = Bamboo'
# Pre-edit under xdotool + Xvfb sometimes drops the key next to a space. Upstream
# v0.8.5 (49e03d7) shows the same rate, so it is reported but not counted.
typing "typing, mode 1 (pre-edit)" "tieengs vieetj " "tiếng việt " known
set_mode 3
typing "typing, mode 3" "tieengs vieetj " "tiếng việt "

section "Upgrade from the old per-user install (~/.local)"
fake_old_user_install
check "old install visible to IBus (setup)" test "$(bamboo_components)" = 2
check "install.sh exits 0" quiet ./install.sh
check "~/.local copy removed" test ! -e ~/.local/lib/ibus-bamboo -a ! -e ~/.local/share/ibus/component/bamboo.xml -a ! -e ~/.local/bin/bamboo-panel
check "old ~/.local autostart removed" test ! -e ~/.config/autostart/bamboo-tray.desktop
check "IBus registers one Bamboo" wait_for one_component
check "running engine is the /usr one" reactivate_usr_engine

section "Other options"
check "install.sh refuses to run as root" bash -c '! sudo ./install.sh >>/out/commands.txt 2>&1'
check "install.sh --build exits 0" quiet ./install.sh --build
check "unknown option prints usage, exits 2" bash -c './install.sh --nope >/dev/null; test $? = 2'
if gsettings list-keys org.gnome.desktop.input-sources >/dev/null 2>&1; then
    check "GNOME: install.sh adds Bamboo to Input Sources" bash -c \
        'XDG_CURRENT_DESKTOP=ubuntu:GNOME ./install.sh >>/out/commands.txt 2>&1 && gsettings get org.gnome.desktop.input-sources sources | grep -q "(.ibus., .Bamboo.)"'
fi

section "Control panel and tray"
check "bamboo-panel starts and stays up" bash -c 'timeout 5 /usr/bin/bamboo-panel 2>>/out/commands.txt; test $? = 124'
check "bamboo-tray (XApp, Cinnamon) stays up" bash -c 'timeout 5 /usr/bin/bamboo-tray 2>>/out/commands.txt; test $? = 124'
check "bamboo-tray (AppIndicator, GNOME) stays up" bash -c 'XDG_CURRENT_DESKTOP=ubuntu:GNOME timeout 5 /usr/bin/bamboo-tray 2>>/out/commands.txt; test $? = 124'
echo "--- panel_check.py"
python3 "$HERE/panel_check.py" /usr/bin/bamboo-panel "$OUT" 2>>"$OUT/commands.txt" | tee "$OUT/panel.txt"
PASS=$((PASS + $(grep -c '^PASS' "$OUT/panel.txt"))); FAIL=$((FAIL + $(grep -c '^FAIL' "$OUT/panel.txt")))
grep -q . "$OUT/panel.txt" || fail "panel_check.py produced no output (crashed, see commands.txt)"
typing "typing, mode 3 set in the panel" "tieengs vieetj " "tiếng việt "
typing "typing, macro added in the panel" "tp " "thành phố "
typing "typing, new tone style set in the panel" "hoaf " "hoà "

section "./install.sh --uninstall"
check "uninstall exits 0" quiet ./install.sh --uninstall
check "all installed files removed" no_bamboo_files
check "tray stopped" wait_for no_tray
check "user config kept" test -f ~/.config/ibus-bamboo/ibus-bamboo.config.json

section "Result"
echo "$PASS passed, $FAIL failed"
echo "$PASS $FAIL" > "$OUT/result"
