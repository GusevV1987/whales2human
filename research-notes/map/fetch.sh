#!/usr/bin/env bash
# Run manually in this directory. Public metadata only, no scheduling.
set -euo pipefail
test "$#" = 1 || { echo "Give the external cache directory" >&2; exit 1; }
mkdir -p "$1"
cd "$1"
mkdir -p snapshots
stamp=$(date -u +%Y-%m-%dT%H%M%SZ)
dest="snapshots/$stamp.jsonl"
test ! -e "$dest"
gh api --paginate 'repos/DenisSergeevitch/whales2human/pulls?state=all&per_page=100&sort=created&direction=asc' --jq '.[]|{number,title,author:.user.login,body,created_at,updated_at,draft,state,merged_at,html_url,head:.head.sha,base:.base.sha,repo:.head.repo.full_name}' > "$dest.part"
python3 -I - "$dest.part" <<'PY'
import json,sys
items=list(map(json.loads,open(sys.argv[1])))
numbers=[r["number"] for r in items]
if len(items)==0 or len(set(numbers))!=len(items):raise ValueError("Incomplete or repeated rows")
print(len(items),"unique PRs in snapshot, largest number",max(numbers),file=sys.stderr)
PY
mv "$dest.part" "$dest"
printf "%s/%s\n" "$PWD" "$dest"
