#!/usr/bin/env bash
# verify_all.sh: one-command exact verification of all Merino-Welsh treewidth <= 3 certificates.
set -euo pipefail

usage() {
  cat <<'EOF'
Usage: ./verify_all.sh [--no-latex] [--help]

Runs the independent zero-shared-code exact-integer Python verification suite:
  1. verify/verify_tw3.py links       (18 gadget + 3 special + 46 K4-torso exact certificates)
  2. verify/verify_tw3.py small       (4,096 K4 cores + 10 two-link cores + bundle/cycle bound)
  3. verify/verify_tw3.py pieces 0 2  (shard 0/2 of all 28,166 distinct 3-terminal certificates)
  4. verify/verify_tw3.py pieces 1 2  (shard 1/2 of all 28,166 distinct 3-terminal certificates)
  5. verify/verify_tw3.py xcheck      (60 random gluings vs from-scratch Tutte sums + brute force)
  6. verify/verify_tw3.py controls    (112/112 corrupted or misapplied negative controls rejected)
  7. verify/lemma_checks.py           (600 random graphs checking the 16/17 subdivision lemma)
  8. Temp-directory LaTeX build of paper/paper.tex (if tectonic is on PATH, unless --no-latex)
EOF
}

RUN_LATEX=1
while [[ $# -gt 0 ]]; do
  case "$1" in
    --no-latex) RUN_LATEX=0 ;;
    -h|--help) usage; exit 0 ;;
    *) echo "Unknown option: $1" >&2; usage >&2; exit 2 ;;
  esac
  shift
done

DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PYTHON="${PYTHON:-python3}"
unset PYTHONOPTIMIZE

echo "=== [1/7] Two-terminal link, special, and K4-torso exact certificates"
"$PYTHON" -B -W error "$DIR/verify/verify_tw3.py" links

echo "=== [2/7] Base closed cores (4,096 K4 cores + 10 two-link cores)"
"$PYTHON" -B -W error "$DIR/verify/verify_tw3.py" small

echo "=== [3/7] Three-terminal exact certificates (shard 0 of 2)"
"$PYTHON" -B -W error "$DIR/verify/verify_tw3.py" pieces 0 2

echo "=== [4/7] Three-terminal exact certificates (shard 1 of 2)"
"$PYTHON" -B -W error "$DIR/verify/verify_tw3.py" pieces 1 2

echo "=== [5/7] Cross-check against from-scratch Tutte state sums and brute-force orientations"
"$PYTHON" -B -W error "$DIR/verify/verify_tw3.py" xcheck

echo "=== [6/7] Negative controls (112 corrupted or misapplied certificates)"
"$PYTHON" -B -W error "$DIR/verify/verify_tw3.py" controls

echo "=== [7/7] Subdivision 16/17 lemma sanity checks"
"$PYTHON" -B -W error "$DIR/verify/lemma_checks.py"

if [[ "$RUN_LATEX" -eq 1 ]]; then
  if command -v tectonic >/dev/null 2>&1; then
    echo "=== [LaTeX] Compiling paper/paper.tex in a temporary directory"
    TMP="$(mktemp -d)"
    trap 'rm -rf "$TMP"' EXIT
    cp "$DIR/paper/paper.tex" "$TMP/paper.tex"
    (cd "$TMP" && tectonic -X compile paper.tex >/dev/null)
    test -s "$TMP/paper.pdf"
    echo "  PASS: paper/paper.tex compiled cleanly with tectonic"
  else
    echo "=== [LaTeX] tectonic not found on PATH; skipping PDF build check"
  fi
fi

echo
echo "ALL MERINO-WELSH TREEWIDTH <= 3 CHECKS PASSED."
