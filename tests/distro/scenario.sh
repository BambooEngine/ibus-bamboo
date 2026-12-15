#!/bin/bash
# Runs inside the test container (see run.sh). Follows the README install
# steps on a clean Ubuntu and checks each result. Artifacts go to /out.
set -u
OUT=/out
SRC=~/ibus-bamboo
HERE=/src/tests/distro
PASS=0 FAIL=0
exec > >(tee "$OUT/log.txt") 2>&1

pass() { echo "PASS $*"; PASS=$((PASS + 1)); }
known() { echo "KNOWN $*"; }
fail() { echo "FAIL $*"; FAIL=$((FAIL + 1)); }
check() { local name=$1; shift; if "$@"; then pass "$name"; else fail "$name"; fi; }
section() { echo; echo "=== $*"; }
quiet() { "$@" >>"$OUT/commands.txt" 2>&1; }
wait_for() { for _ in $(seq 1 30); do "$@" >/dev/null 2>&1 && return 0; sleep 0.5; done; return 1; }
bamboo_exec() { ibus read-cache 2>/dev/null | grep -o '<exec>[^<]*bamboo[^<]*</exec>' | sed 's/<[^>]*>//g'; }
engine_proc() { pgrep -a -f 'ibus-engine-bamboo --ibus' | awk '{print $2}'; }
usr_engine_running() { test "$(engine_proc)" = /usr/lib/ibus-bamboo/ibus-engine-bamboo; }
activate_bamboo() { wait_for bash -c 'ibus engine Bamboo; test "$(ibus engine)" = Bamboo'; }

restart_ibus() {
    ibus restart --type=direct >/dev/null 2>&1 || ibus-daemon --xim --daemonize --replace
    sleep 1
    wait_for ibus engine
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

section "Environment"
. /etc/os-release; echo "$PRETTY_NAME"
go version; dpkg-query -W -f='${Package} ${Version}\n' ibus libgtk-3-0t64 libgtk-3-0 python3-gi 2>/dev/null

export DISPLAY=:99 GTK_IM_MODULE=ibus QT_IM_MODULE=ibus XMODIFIERS=@im=ibus NO_AT_BRIDGE=1
Xvfb :99 -screen 0 1600x1000x24 >/dev/null 2>&1 &
wait_for xdpyinfo
eval "$(dbus-launch --sh-syntax)"
gsettings set org.freedesktop.ibus.general preload-engines "['xkb:us::eng', 'Bamboo']" 2>/dev/null
ibus-daemon --xim --daemonize --replace
check "ibus-daemon starts" wait_for ibus engine

cp -a /src "$SRC"
git config --global --add safe.directory '*'
cd "$SRC" && rm -f ibus-engine-bamboo && rm -rf build

section "Build (make, make test)"
check "make" quiet make
check "make test (go test)" quiet make test

section "Ubuntu GNOME flow: scripts/local-install.sh"
check "local-install.sh exits 0" quiet scripts/local-install.sh
check "engine installed in /usr" test -x /usr/lib/ibus-bamboo/ibus-engine-bamboo
check "Bamboo can be activated" activate_bamboo
check "running engine is the /usr one" wait_for usr_engine_running
# Pre-edit under xdotool + Xvfb sometimes drops the key next to a space. Upstream
# v0.8.5 (49e03d7) shows the same rate, so it is reported but not counted.
typing "typing, /usr engine, mode 1 (pre-edit)" "tieengs vieetj " "tiếng việt " known
set_mode 3
typing "typing, /usr engine, mode 3" "tieengs vieetj " "tiếng việt "
check "rerun local-install.sh is a no-op" quiet scripts/local-install.sh
check "install-user refuses while /usr install exists" bash -c '! scripts/install-user >>/out/commands.txt 2>&1'

section "Mint flow / 'Lỡ cài cả hai cách' recovery"
check "sudo make uninstall PREFIX=/usr" quiet sudo make uninstall PREFIX=/usr
check "/usr component removed" test ! -e /usr/share/ibus/component/bamboo.xml
check "scripts/install-user exits 0" quiet scripts/install-user
check "ibus restart --type=direct" restart_ibus
check "IBus registry points at ~/.local engine" wait_for test "$(bamboo_exec)" = "$HOME/.local/lib/ibus-bamboo/ibus-engine-bamboo --ibus"
check "Bamboo can be activated" activate_bamboo
check "running engine is the ~/.local one" test "$(engine_proc)" = "$HOME/.local/lib/ibus-bamboo/ibus-engine-bamboo"
check "local-install.sh refuses while per-user install exists" bash -c '! scripts/local-install.sh >>/out/commands.txt 2>&1'
check "bamboo-login selects Bamboo" bash -c 'ibus engine xkb:us::eng; ~/.local/bin/bamboo-login && test "$(ibus engine)" = Bamboo'

section "Control panel and tray"
check "bamboo-panel starts and stays up" bash -c 'timeout 5 ~/.local/bin/bamboo-panel 2>>/out/commands.txt; test $? = 124'
check "bamboo-tray starts and stays up" bash -c 'timeout 5 ~/.local/bin/bamboo-tray 2>>/out/commands.txt; test $? = 124'
echo "--- panel_check.py"
if python3 "$HERE/panel_check.py" "$HOME/.local/bin/bamboo-panel" "$OUT" 2>>"$OUT/commands.txt" | tee "$OUT/panel.txt"; then :; fi
PASS=$((PASS + $(grep -c '^PASS' "$OUT/panel.txt"))); FAIL=$((FAIL + $(grep -c '^FAIL' "$OUT/panel.txt")))
grep -q . "$OUT/panel.txt" || fail "panel_check.py produced no output (crashed, see commands.txt)"
typing "typing, ~/.local engine, mode 3 from panel" "tieengs vieetj " "tiếng việt "
typing "typing, macro from panel" "tp " "thành phố "
typing "typing, new tone style from panel" "hoaf " "hoà "

section "Result"
echo "$PASS passed, $FAIL failed"
echo "$PASS $FAIL" > "$OUT/result"
