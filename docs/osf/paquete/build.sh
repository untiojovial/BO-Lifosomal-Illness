#!/usr/bin/env bash
# Builds the OSF preregistration package of protocol v2 around the registered
# commit. Every study file is taken from git at that commit (git show / git
# archive); only the registration texts in this folder and addenda D6/D7 come
# from later commits, and they are labelled as such.
#
# Usage: docs/osf/paquete/build.sh OUTDIR [PYTHON]
#   OUTDIR  where the package folder and its ZIP are written (outside the repo)
#   PYTHON  interpreter whose environment is recorded (default: python3)
# Needs: git, pandoc (>= 3) with pdflatex, zip, sha256sum.
# It never runs ORB-SLAM3, Open3D or any test-phase command.
set -euo pipefail

REG=c81b9637da429bdca8377eb7b3f7e33ba3ebdaf8   # registered commit (development closure)
SEAL=e467e468b0e665e1969258dea51a6ae19c2c23bf  # protocol sealing commit
LOTTERY=d18185bd3629296ad3bb08840fad160b90c82396
GATE=b1ec92c3d78f7217ca5a9fce66d4c94ffa36a20d
D6=7d76ac7eb372c350c82f76c69d75b3a0bc81ea07
D7=73a2e5e695d914fac12cd14294e1d9026faabb05
PROTOCOL_SHA=1ffd95f3c65841bca0bfb2e23c9186350749215067702f715d1939d74cf1058f
NAME=PRISM-BO_OSF_prereg_c81b963

OUT=$(realpath -m "$1"); PY=${2:-python3}
REPO=$(git -C "$(dirname "$0")" rev-parse --show-toplevel)
SRC=$REPO/docs/osf/paquete
BUILT_FROM=$(git -C "$REPO" rev-parse HEAD)
case "$OUT" in "$REPO"|"$REPO"/*) echo "OUTDIR must be outside the repository" >&2; exit 1;; esac
cd "$REPO"
show() { git show "$REG:$1"; }

# ----------------------------------------------------------------- checks
fail() { echo "CHECK FAILED: $*" >&2; exit 1; }
[ "$(show docs/protocolo-v2.md | sha256sum | cut -d' ' -f1)" = "$PROTOCOL_SHA" ] || fail "protocol hash at $REG"
[ "$(git show "$SEAL:docs/protocolo-v2.md" | sha256sum | cut -d' ' -f1)" = "$PROTOCOL_SHA" ] || fail "protocol hash at $SEAL"
[ "$(show docs/osf/sello.txt | cut -d' ' -f1)" = "$PROTOCOL_SHA" ] || fail "sello.txt"
for c in $SEAL $LOTTERY; do git merge-base --is-ancestor $c $REG || fail "$c not before $REG"; done
for c in $REG $GATE $D6 $D7; do git merge-base --is-ancestor $c HEAD || fail "$c not in history"; done
git diff --quiet $REG HEAD -- experiments/phase3.py experiments/phase3_analysis.py prism pilot || fail "study code changed"
[ -z "$(git ls-tree -r --name-only HEAD results/fase4 2>/dev/null)" ] || fail "results/fase4 exists"

PKG=$OUT/$NAME
rm -rf "$PKG" "$OUT/$NAME.zip"; mkdir -p "$PKG"/{02_protocol,05_data_split,06_addenda,07_development_report,08_verification,09_repository_snapshot,10_attachments_for_osf_fields}

# ----------------------------------------------------------------- files
cp "$SRC/LEEME.md" "$PKG/00_LEEME.md"
show docs/protocolo-v2.md > "$PKG/02_protocol/protocolo-v2_SEALED_es.md"
show docs/osf/sello.txt > "$PKG/02_protocol/sello.txt"
cp "$SRC/protocol-v2-translation-en.md" "$PKG/02_protocol/protocol-v2_translation_en.md"
cp "$SRC/registration-summary-en.md" "$PKG/03_registration_summary_en.md"
cp "$SRC/osf-fields-en.md" "$PKG/04_osf_fields_en.md"
"$PY" - "$SRC/osf-fields-en.md" "$PKG/04_osf_fields_en.txt" <<'EOF'
# Plain-text twin of the field file: headings and pasteable blocks only.
import re, sys
md = open(sys.argv[1], encoding="utf-8").read()
out, fence = [], False
for line in md.splitlines():
    if line.startswith("```"):
        fence = not fence
        out.append("-" * 72 if not fence else "")
        continue
    if fence:
        out.append(line)
    elif line.startswith("#"):
        title = line.lstrip("#").strip()
        out.append("")
        out.append(title.upper() if line.startswith("## ") or line.startswith("# ") else "[" + title + "]")
    elif line.strip() and not line.startswith("---"):
        out.append(re.sub(r"[`*]", "", line))
open(sys.argv[2], "w", encoding="utf-8").write("\n".join(out).strip() + "\n")
EOF
for f in units.json place-check.json eta.json; do show results/fase3/$f > "$PKG/05_data_split/$f"; done
show results/fase3/open3d/eta.json > "$PKG/05_data_split/open3d-eta.json"
cp "$SRC/data-split-en.md" "$PKG/05_data_split/data-split_en.md"
cp "$SRC/addenda-en.md" "$PKG/06_addenda/D6_D7_en.md"
"$PY" - "$PKG/06_addenda/D6_D7_es.md" <<'EOF'
# The Spanish text of D6 and D7, verbatim from docs/decisiones.md at HEAD.
import re, sys
text = open("docs/decisiones.md", encoding="utf-8").read()
parts = re.split(r"(?m)^(?=## )", text)
keep = [p for p in parts if p.startswith(("## D6 ", "## D7 "))]
assert len(keep) == 2, "D6/D7 sections not found"
head = "# Anexos D6 y D7 (texto literal de docs/decisiones.md)\n\n"
open(sys.argv[1], "w", encoding="utf-8").write(head + "\n".join(p.rstrip() + "\n" for p in keep))
EOF
show docs/decisiones.md > "$PKG/06_addenda/decisiones_at_c81b963.md"
cp docs/decisiones.md "$PKG/06_addenda/decisiones_current.md"
show docs/resultados-fase3.md > "$PKG/07_development_report/resultados-fase3_at_c81b963.md"
cp docs/resultados-fase3.md "$PKG/07_development_report/resultados-fase3_corrected.md"
show results/fase3/analysis.json > "$PKG/07_development_report/analysis.json"
show results/fase3/open3d/analysis.json > "$PKG/07_development_report/open3d-analysis.json"
cp "$SRC/ERRATAS.md" "$PKG/07_development_report/ERRATAS.md"
cp "$SRC/VERIFICACION.md" "$PKG/08_verification/VERIFICACION.md"
git archive --format=zip --prefix=BO-Lifosomal-Illness-c81b963/ $REG > "$PKG/09_repository_snapshot/BO-Lifosomal-Illness-c81b963.zip"
show experiments/phase3_analysis.py > "$PKG/10_attachments_for_osf_fields/phase3_analysis.py"
cp "$PKG/05_data_split/units.json" "$PKG/05_data_split/data-split_en.md" "$PKG/10_attachments_for_osf_fields/"

# ----------------------------------------------------------------- automatic checks, recorded
{
  echo "Automatic checks, $(date -u +%Y-%m-%dT%H:%M:%SZ), built from $BUILT_FROM"
  echo "protocol SHA-256 at $REG and at $SEAL: $PROTOCOL_SHA  OK"
  echo "commit chain: $SEAL -> $LOTTERY -> $REG -> $GATE -> $D6 -> $D7 -> HEAD  OK"
  echo "experiments/phase3.py, experiments/phase3_analysis.py, prism/, pilot/ unchanged since $REG  OK"
  echo "experiments/phase3_study.py since $REG:"; git diff --stat $REG HEAD -- experiments/phase3_study.py
  echo "results/fase4 in HEAD: none  OK"
  echo "replay folders in HEAD:"; git ls-tree -d --name-only HEAD results/fase3/replays/kitti/ results/fase3/replays/tum/ results/fase3/open3d/replays/tum/ | sed 's/^/  /'
  echo "snapshot: $(unzip -Z1 "$PKG/09_repository_snapshot/BO-Lifosomal-Illness-c81b963.zip" | wc -l) entries"
  echo "snapshot entries that look like images or reference trajectories (expected: none):"
  unzip -Z1 "$PKG/09_repository_snapshot/BO-Lifosomal-Illness-c81b963.zip" \
    | grep -E -i '\.(png|jpe?g|pgm|ppm|tgz)$|groundtruth|/poses/[0-9]{2}\.txt$|(^|/)(image_[0-3]|rgb|depth)/' | sed 's/^/  /' || echo "  none"
  echo "environment:"; "$PY" -V; "$PY" -m pip freeze 2>/dev/null | grep -i -E '^(numpy|scipy|pillow|pyorbslam3|axisforge|open3d|opencv)' | sed 's/^/  /' || true
  echo "  CPU: $(lscpu | sed -n 's/^Model name: *//p'), $(nproc) cores"
} > "$PKG/08_verification/comprobaciones.txt"

# ----------------------------------------------------------------- PDF
TMP=$(mktemp -d); trap 'rm -rf "$TMP"' EXIT
D6S=$(git log -1 --format=%cI $D6); D7S=$(git log -1 --format=%cI $D7); RS=$(git log -1 --format=%cI $REG)
cat > "$TMP/head.tex" <<EOF
\usepackage{fancyhdr}\pagestyle{fancy}\fancyhf{}
\fancyhead[L]{\footnotesize PRISM-BO · protocol v2 · OSF registration}
\fancyhead[R]{\footnotesize commit c81b9637da42}
\fancyfoot[C]{\footnotesize\thepage}
\renewcommand{\headrulewidth}{0.3pt}
\usepackage{etoolbox}\AtBeginEnvironment{longtable}{\small}
\setlength{\emergencystretch}{3em}\sloppy
\usepackage{newunicodechar}
\newunicodechar{Δ}{\ensuremath{\Delta}}\newunicodechar{α}{\ensuremath{\alpha}}
\newunicodechar{β}{\ensuremath{\beta}}\newunicodechar{γ}{\ensuremath{\gamma}}
\newunicodechar{δ}{\ensuremath{\delta}}\newunicodechar{ε}{\ensuremath{\varepsilon}}
\newunicodechar{η}{\ensuremath{\eta}}\newunicodechar{ν}{\ensuremath{\nu}}
\newunicodechar{→}{\ensuremath{\rightarrow}}\newunicodechar{∈}{\ensuremath{\in}}
\newunicodechar{≈}{\ensuremath{\approx}}\newunicodechar{≤}{\ensuremath{\le}}
\newunicodechar{≥}{\ensuremath{\ge}}\newunicodechar{−}{\ensuremath{-}}
\newunicodechar{⁶}{\textsuperscript{6}}\newunicodechar{⁻}{\textsuperscript{\ensuremath{-}}}
EOF
{
cat <<EOF
---
title: "PRISM-BO · Protocol v2"
subtitle: "Preregistration package for OSF — registered commit c81b963"
author: "Eduardo Pérez González"
date: "6 December 2026"
lang: en
---

| | |
|---|---|
| Registered commit (development closure) | \`$REG\` ($RS) |
| Protocol sealing commit | \`$SEAL\` |
| Protocol \`docs/protocolo-v2.md\`, SHA-256 | \`$PROTOCOL_SHA\` |
| Addendum D6 (venue rule) | \`$D6\` ($D6S) |
| Addendum D7 (pre-registration clarifications) | \`$D7\` ($D7S) |
| Registration gate | \`$GATE\` |
| Package built from | \`$BUILT_FROM\` |

**Contents.**
- **Part A:** registration summary, in English.
- **Part B:** English translation of the protocol.
- **Part C:** the sealed Spanish protocol, verbatim and authoritative.
- **Part D:** addenda D6 and D7 (English and the Spanish original), and the records of deviations and concretizations at the registered commit.

No confirmatory (test) data existed when this package was built.

EOF
echo '\newpage'; echo
echo '# Part A · Registration summary'; echo
sed '1d' "$SRC/registration-summary-en.md" | sed 's/^#/##/'
echo; echo '\newpage'; echo
echo '# Part B · English translation of the protocol'; echo
sed '1d' "$SRC/protocol-v2-translation-en.md" | sed 's/^#/##/'
echo; echo '\newpage'; echo
echo '# Part C · Sealed protocol (Spanish original, verbatim)'; echo
echo "Verbatim content of \`docs/protocolo-v2.md\` at commit \`$REG\` (SHA-256 \`$PROTOCOL_SHA\`). Only its heading levels are shifted for this document."; echo
show docs/protocolo-v2.md | sed '1d' | sed 's/^#/##/'
echo; echo '\newpage'; echo
echo '# Part D · Addenda and recorded deviations'; echo
sed '1d' "$SRC/addenda-en.md" | sed 's/^#/##/'
echo; echo '## Spanish original of D6 and D7'; echo
sed '1d' "$PKG/06_addenda/D6_D7_es.md" | sed 's/^## /### /'
echo; echo '## Records at the registered commit (Spanish original): D4, deviations and D5'; echo
"$PY" - <<'EOF'
import re, subprocess
text = subprocess.check_output(["git", "show", "c81b9637da429bdca8377eb7b3f7e33ba3ebdaf8:docs/decisiones.md"], text=True)
for part in re.split(r"(?m)^(?=## )", text):
    if part.startswith(("## D4 ", "## Apéndice", "## D5 ")):
        print(re.sub(r"(?m)^#", "##", part).rstrip() + "\n")
EOF
} > "$TMP/protocol.md"
# Layout only, the words are untouched: relative links into the repository become
# plain text, and a blank line is put before a list that follows a paragraph line
# (GitHub renders such lists, pandoc does not).
"$PY" - "$TMP/protocol.md" <<'EOF'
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
pandoc "$TMP/protocol.md" -o "$PKG/02_protocol/PRISM-BO_protocol_v2.pdf" --pdf-engine=pdflatex \
  -V fontsize=10pt -V geometry:margin=2.2cm -V colorlinks=true -V toc-depth=2 --toc \
  -H "$TMP/head.tex"
cp "$PKG/02_protocol/PRISM-BO_protocol_v2.pdf" "$PKG/10_attachments_for_osf_fields/"

# ----------------------------------------------------------------- hashes and ZIP
{
  echo "PRISM-BO · protocol v2 · OSF preregistration package"
  echo
  echo "Registered commit (exactly):   $REG"
  echo "  committed:                   $RS"
  echo "  GitHub ZIP:                  https://github.com/untiojovial/BO-Lifosomal-Illness/archive/$REG.zip"
  echo "  tree:                        https://github.com/untiojovial/BO-Lifosomal-Illness/tree/$REG"
  echo "Protocol sealing commit:       $SEAL"
  echo "Protocol docs/protocolo-v2.md: SHA-256 $PROTOCOL_SHA"
  echo "Place check and lottery:       $LOTTERY"
  echo "Registration gate:             $GATE"
  echo "Addendum D6 (venue rule):      $D6  ($D6S)"
  echo "Addendum D7 (clarifications):  $D7  ($D7S)"
  echo "Package built from:            $BUILT_FROM"
  echo
  echo "Verify (in a clone of the repository):"
  echo "  git show $REG:docs/protocolo-v2.md | sha256sum      # -> $PROTOCOL_SHA"
  echo "  git diff $REG $D7 -- experiments/phase3.py experiments/phase3_analysis.py prism pilot   # -> empty"
  echo "  sha256sum -c SHA256SUMS.txt                          # inside this folder"
  echo
  echo "SHA-256 of every file in this package: see SHA256SUMS.txt"
} > "$PKG/01_COMMIT_AND_HASHES.txt"
(cd "$PKG" && find . -type f ! -name SHA256SUMS.txt | sort | sed 's|^\./||' | xargs sha256sum > SHA256SUMS.txt)
(cd "$OUT" && zip -q -r -X "$NAME.zip" "$NAME")
echo "$OUT/$NAME.zip"
