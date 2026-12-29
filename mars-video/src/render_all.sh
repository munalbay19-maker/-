#!/bin/bash
# render_all.sh <python> <outdir> <width> <samples>: two workers walk the shot list; finished frames are skipped, so it can be resumed.
cd "$(dirname "$0")"; PY=$1; OUT=$2; W=$3; SP=$4
"$PY" - <<'P' > "$OUT.jobs"
import json
for s in json.load(open("timeline.json"))["shots"]:
    for a in range(0, s["frames"], 60): print(s["scene"], s["dur"], f'{a}:{min(a + 60, s["frames"])}')
P
xargs -P 2 -L 1 sh -c '"$0" render.py "$4" "$5" "$1/$4" --frames "$6" --w "$2" --samples "$3" --threads 2 2>&1 | grep -E "^FRAME|Error"' "$PY" "$OUT" "$W" "$SP" < "$OUT.jobs"
