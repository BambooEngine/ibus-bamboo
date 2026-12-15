#!/bin/bash
# Test the README install steps on clean Ubuntu containers.
#
#   tests/distro/run.sh                 # 22.04 24.04 26.04
#   tests/distro/run.sh 24.04           # one release
#
# Needs Docker. Results and screenshots: tests/distro/out/<release>/
set -u
cd "$(dirname "$0")/../.."
VERSIONS=("${@:-22.04 24.04 26.04}")
read -r -a VERSIONS <<<"${VERSIONS[*]}"
SUMMARY=()
for v in "${VERSIONS[@]}"; do
    out="tests/distro/out/$v"
    rm -rf "$out" && mkdir -p "$out" && chmod 777 "$out"
    echo ">> ubuntu:$v: building image"
    if ! docker build -q --build-arg UBUNTU="$v" -t "bamboo-test:$v" tests/distro >"$out/build.txt" 2>&1; then
        echo "   image build FAILED (README packages not installable?), see $out/build.txt"
        SUMMARY+=("$v: image build failed")
        continue
    fi
    echo ">> ubuntu:$v: running scenario"
    docker run --rm -v "$PWD:/src:ro" -v "$PWD/$out:/out" "bamboo-test:$v" \
        bash /src/tests/distro/scenario.sh | grep -E '^(PASS|FAIL|KNOWN|===)' | sed 's/^/   /'
    if [ -f "$out/result" ]; then
        read -r p f <"$out/result"
        SUMMARY+=("$v: $p passed, $f failed")
    else
        SUMMARY+=("$v: scenario did not finish, see $out/log.txt")
    fi
done
echo
printf '%s\n' "${SUMMARY[@]}"
