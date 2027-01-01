#!/usr/bin/env bash
# Keep a real second filesystem available for the whole pytest session.
set -euo pipefail
: "${RUNNER_TEMP:?CI runner scratch directory is required}"
: "${GITHUB_STEP_SUMMARY:?CI job summary is required}"
ffmpeg -version >/dev/null
ffprobe -version >/dev/null
file --version

scratch=$(mktemp -d "$RUNNER_TEMP/pymo-ci.XXXXXXXX")
case "$(uname -s)" in
  Darwin)
    mountpoint="$scratch/volume"
    mkdir "$mountpoint"
    hdiutil create -size 128m -fs APFS -volname PymoSynthetic "$scratch/test.dmg"
    hdiutil attach -nobrowse -mountpoint "$mountpoint" "$scratch/test.dmg"
    trap 'hdiutil detach "$mountpoint"' EXIT
    export PYMO_TEST_CROSS_DEVICE_ROOT="$mountpoint"
    ;;
  Linux)
    export PYMO_TEST_CROSS_DEVICE_ROOT=/dev/shm
    ;;
  *)
    echo "No CI cross-device fixture for this runner" >&2
    exit 1
    ;;
esac

uv run --locked pytest --cov=pymo --cov-report=term-missing \
  --durations=20 --durations-min=0.1 --junitxml="$scratch/results.xml"
uv run --locked python .github/scripts/test_summary.py "$scratch/results.xml" \
  | tee -a "$GITHUB_STEP_SUMMARY"
