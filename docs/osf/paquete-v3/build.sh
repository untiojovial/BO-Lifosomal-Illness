#!/usr/bin/env bash
# Builds the OSF preregistration package of protocol v3 around the registered
# commit (development closure). Every study file is taken from git at that
# commit; only the registration texts in this folder may come from later
# commits, and the build records from which one.
#
# Usage: docs/osf/paquete-v3/build.sh CLOSURE OUTDIR [PYTHON]
#   CLOSURE  full hash of the development closure commit
#   OUTDIR   where the package folder and its ZIP are written (outside the repo)
#   PYTHON   interpreter whose environment is recorded (default: python3)
# Needs: git, pandoc (>= 3) with pdflatex, zip, sha256sum.
# It never runs ORB-SLAM3 or any test-phase command.
set -euo pipefail

REG=$1
D10=117a68c
SEAL=19f4b49
OUT=$(realpath -m "$2"); PY=${3:-python3}
REPO=$(git -C "$(dirname "$0")" rev-parse --show-toplevel)
SRC=$REPO/docs/osf/paquete-v3
BUILT_FROM=$(git -C "$REPO" rev-parse HEAD)
case "$OUT" in "$REPO"|"$REPO"/*) echo "OUTDIR must be outside the repository" >&2; exit 1;; esac
cd "$REPO"
REG=$(git rev-parse "$REG"); SHORT=${REG:0:7}
NAME=PRISM-BO_OSF_prereg_v3_$SHORT
show() { git show "$REG:$1"; }

# ----------------------------------------------------------------- checks
fail() { echo "CHECK FAILED: $*" >&2; exit 1; }
PROTOCOL_SHA=$(show docs/protocolo-v3.md | sha256sum | cut -d' ' -f1)
[ "$(git show "$SEAL:docs/protocolo-v3.md" | sha256sum | cut -d' ' -f1)" = "$PROTOCOL_SHA" ] || fail "protocol changed since $SEAL"
[ "$(show docs/osf/sello-v3.txt | cut -d' ' -f1)" = "$PROTOCOL_SHA" ] || fail "sello-v3.txt"
for c in $D10 $SEAL; do git merge-base --is-ancestor $c $REG || fail "$c not before $REG"; done
git merge-base --is-ancestor $REG HEAD || fail "$REG not in history"
git diff --quiet $REG HEAD -- experiments/phase5.py experiments/phase5_analysis.py experiments/phase3.py prism pilot \
  || fail "study code changed since $REG"
[ -z "$(git ls-tree -r --name-only $REG results/fase5/test 2>/dev/null)" ] || fail "results/fase5/test exists at $REG"
[ -z "$(git ls-tree -r --name-only $REG docs/osf/registro-v3.txt 2>/dev/null)" ] || fail "registro-v3.txt exists at $REG"
ETA_EUROC=$(show experiments/phase5.py | sed -n 's/^ETA = {"tum": 0.010, "euroc": \([0-9.]*\)}.*/\1/p')
[ -n "$ETA_EUROC" ] || fail "eta for EuRoC is not fixed at $REG"

PKG=$OUT/$NAME
rm -rf "$PKG" "$OUT/$NAME.zip"
mkdir -p "$PKG"/{02_protocol,04_units,05_development,06_verification,07_repository_snapshot,08_attachments_for_osf_fields}

# ----------------------------------------------------------------- files
cp "$SRC/LEEME.md" "$PKG/00_LEEME.md"
show docs/protocolo-v3.md > "$PKG/02_protocol/protocolo-v3_SEALED_es.md"
show docs/osf/sello-v3.txt > "$PKG/02_protocol/sello-v3.txt"
cp "$SRC/protocol-v3-translation-en.md" "$PKG/02_protocol/protocol-v3_translation_en.md"
sed -e "s/{{CLOSURE}}/$REG/g" -e "s/{{CLOSURE_SHORT}}/$SHORT/g" -e "s/{{ETA_EUROC}}/$ETA_EUROC/g" \
    -e "s/{{PROTOCOL_SHA}}/$PROTOCOL_SHA/g" "$SRC/osf-fields-en.md" > "$PKG/03_osf_fields_en.md"
grep -q '{{' "$PKG/03_osf_fields_en.md" && fail "unfilled placeholder in the OSF fields"
show results/fase5/units.json > "$PKG/04_units/units.json"
"$PY" - "$PKG/05_development/D10_and_deviations_es.md" "$REG" <<'EOF'
# D10 and the appendix of deviations from protocol v3, verbatim from docs/decisiones.md at the closure.
import re, subprocess, sys
text = subprocess.check_output(["git", "show", f"{sys.argv[2]}:docs/decisiones.md"], text=True)
keep = [p for p in re.split(r"(?m)^(?=## )", text)
        if p.startswith("## D10 ") or p.startswith("## Apéndice · Desviaciones del protocolo v3")]
assert len(keep) == 2, "D10 or the v3 appendix not found"
open(sys.argv[1], "w", encoding="utf-8").write("# D10 y desviaciones del protocolo v3 (texto literal)\n\n" + "\n".join(keep))
EOF
for f in analysis.json reference-receipt.json; do show results/fase5/dev/$f > "$PKG/05_development/$f"; done
show results/fase5/dev/eta.json > "$PKG/05_development/eta.json"
show docs/resultados-fase5-desarrollo.md > "$PKG/05_development/resultados-fase5-desarrollo.md"
git archive --format=zip --prefix=BO-Lifosomal-Illness-$SHORT/ $REG > "$PKG/07_repository_snapshot/BO-Lifosomal-Illness-$SHORT.zip"
show experiments/phase5.py > "$PKG/08_attachments_for_osf_fields/phase5.py"
show experiments/phase5_analysis.py > "$PKG/08_attachments_for_osf_fields/phase5_analysis.py"
cp "$PKG/04_units/units.json" "$PKG/08_attachments_for_osf_fields/"

# ----------------------------------------------------------------- automatic checks, recorded
{
  echo "Automatic checks, $(date -u +%Y-%m-%dT%H:%M:%SZ), built from $BUILT_FROM"
  echo "protocol SHA-256 at $SEAL and at $REG: $PROTOCOL_SHA  OK"
  echo "commit chain: $D10 -> $SEAL -> $REG -> HEAD  OK"
  echo "study code unchanged since $REG  OK"
  echo "results/fase5/test and docs/osf/registro-v3.txt at $REG: none  OK"
  echo "eta EuRoC at $REG: $ETA_EUROC m"
  echo "snapshot: $(unzip -Z1 "$PKG/07_repository_snapshot/BO-Lifosomal-Illness-$SHORT.zip" | wc -l) entries"
  echo "snapshot entries that look like images or reference trajectories (expected: none):"
  unzip -Z1 "$PKG/07_repository_snapshot/BO-Lifosomal-Illness-$SHORT.zip" \
    | grep -E -i '\.(png|jpe?g|pgm|ppm|tgz)$|groundtruth|state_groundtruth|/poses/[0-9]{2}\.txt$|(^|/)(image_[0-3]|rgb|depth|cam[01])/' \
    | sed 's/^/  /' || echo "  none"
  echo "environment:"; "$PY" -V
  "$PY" -m pip freeze 2>/dev/null | grep -i -E '^(numpy|scipy|pillow|pyorbslam3|opencv)' | sed 's/^/  /' || true
  echo "  CPU: $(lscpu | sed -n 's/^Model name: *//p'), $(nproc) cores"
} > "$PKG/06_verification/comprobaciones.txt"

# ----------------------------------------------------------------- PDF
TMP=$(mktemp -d); trap 'rm -rf "$TMP"' EXIT
cat > "$TMP/head.tex" <<EOF
\usepackage{fancyhdr}\pagestyle{fancy}\fancyhf{}
\fancyhead[L]{\footnotesize PRISM-BO · protocol v3 · OSF registration}
\fancyhead[R]{\footnotesize commit $SHORT}
\fancyfoot[C]{\footnotesize\thepage}
\renewcommand{\headrulewidth}{0.3pt}
\usepackage{etoolbox}\AtBeginEnvironment{longtable}{\small}
\setlength{\emergencystretch}{3em}\sloppy
\usepackage{newunicodechar}
\newunicodechar{Δ}{\ensuremath{\Delta}}\newunicodechar{α}{\ensuremath{\alpha}}
\newunicodechar{π}{\ensuremath{\pi}}\newunicodechar{σ}{\ensuremath{\sigma}}
\newunicodechar{ε}{\ensuremath{\varepsilon}}\newunicodechar{η}{\ensuremath{\eta}}
\newunicodechar{→}{\ensuremath{\rightarrow}}\newunicodechar{≤}{\ensuremath{\le}}
\newunicodechar{≥}{\ensuremath{\ge}}\newunicodechar{−}{\ensuremath{-}}
\newunicodechar{×}{\ensuremath{\times}}\newunicodechar{–}{--}
\newunicodechar{…}{\ldots}
EOF
{
cat <<EOF
---
title: "PRISM-BO · Protocol v3"
subtitle: "Preregistration package for OSF — registered commit $SHORT"
author: "Eduardo Pérez González"
lang: en
---

| | |
|---|---|
| Registered commit (development closure) | \`$REG\` |
| Design (decision D10) | \`$D10\` |
| Protocol sealing commit | \`$SEAL\` |
| η for EuRoC, from the development rule | $ETA_EUROC m |
| Package built from | \`$BUILT_FROM\` |

SHA-256 of the protocol \`docs/protocolo-v3.md\`:

\`$PROTOCOL_SHA\`

**Contents.** Part A: English translation of the protocol. Part B: the sealed Spanish protocol, verbatim and authoritative. Part C: decision D10 and the deviations recorded up to the registered commit (Spanish original).

No test data existed when this package was built.

EOF
echo '\newpage'; echo
echo '# Part A · English translation of the protocol'; echo
sed '1d' "$SRC/protocol-v3-translation-en.md" | sed 's/^#/##/'
echo; echo '\newpage'; echo
echo '# Part B · Sealed protocol (Spanish original, verbatim)'; echo
echo "Verbatim content of \`docs/protocolo-v3.md\` at commit \`$REG\` (SHA-256 \`$PROTOCOL_SHA\`). Only its heading levels are shifted for this document."; echo
show docs/protocolo-v3.md | sed '1d' | sed 's/^#/##/'
echo; echo '\newpage'; echo
echo '# Part C · Decision D10 and recorded deviations'; echo
sed '1,2d' "$PKG/05_development/D10_and_deviations_es.md" | sed 's/^#/##/'
} > "$TMP/protocol.md"
"$PY" - "$TMP/protocol.md" <<'EOF'
# Layout only: relative links become plain text, and a blank line goes before a list that follows a paragraph.
import re, sys
path = sys.argv[1]
item = re.compile(r"^\s*(?:[-*+]|\d+\.)\s")
out = []
for line in open(path, encoding="utf-8").read().splitlines():
    line = re.sub(r"\[([^]]+)\]\((?:\.\./)?[A-Za-z0-9_./#-]+\.(?:md|json|txt)(?:#[^)]*)?\)", r"\1", line)
    prev = out[-1] if out else ""
    if item.match(line) and prev.strip() and not item.match(prev) and not prev.startswith((" ", "|")):
        out.append("")
    out.append(line)
open(path, "w", encoding="utf-8").write("\n".join(out) + "\n")
EOF
pandoc "$TMP/protocol.md" -o "$PKG/02_protocol/PRISM-BO_protocol_v3.pdf" --pdf-engine=pdflatex \
  -V fontsize=10pt -V geometry:margin=2.2cm -V colorlinks=true -V toc-depth=2 --toc -H "$TMP/head.tex"
cp "$PKG/02_protocol/PRISM-BO_protocol_v3.pdf" "$PKG/08_attachments_for_osf_fields/"

# ----------------------------------------------------------------- hashes and ZIP
{
  echo "PRISM-BO · protocol v3 · OSF preregistration package"
  echo
  echo "Registered commit (exactly):   $REG"
  echo "  GitHub ZIP:                  https://github.com/untiojovial/BO-Lifosomal-Illness/archive/$REG.zip"
  echo "Design D10:                    $(git rev-parse $D10)"
  echo "Protocol sealing commit:       $(git rev-parse $SEAL)"
  echo "Protocol docs/protocolo-v3.md: SHA-256 $PROTOCOL_SHA"
  echo "eta EuRoC:                     $ETA_EUROC m"
  echo "Package built from:            $BUILT_FROM"
  echo
  echo "Verify (in a clone of the repository):"
  echo "  git show $REG:docs/protocolo-v3.md | sha256sum      # -> $PROTOCOL_SHA"
  echo "  sha256sum -c SHA256SUMS.txt                          # inside this folder"
} > "$PKG/01_COMMIT_AND_HASHES.txt"
(cd "$PKG" && find . -type f ! -name SHA256SUMS.txt | sort | sed 's|^\./||' | xargs sha256sum > SHA256SUMS.txt)
(cd "$OUT" && zip -q -r -X "$NAME.zip" "$NAME")
echo "$OUT/$NAME.zip"
