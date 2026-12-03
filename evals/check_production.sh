#!/usr/bin/env bash
# Production check for one verdict: does the live site serve tonight's version?
#
#   evals/check_production.sh <appid> [phrase ...]
#
# 1. Fetches /verdicts/<appid>.json and compares its generated_at with the local
#    file in site/public/verdicts/ (AGENTS.md post-batch step 7: by real
#    generated_at, not by name).
# 2. Fetches /verdict/<appid> (the rendered page) and counts each phrase in it.
#
# Every fetch FAILS LOUDLY before any content is judged (BACKLOG 2026-12-03).
# The old check was `curl -s URL | grep -c PHRASE`: -s hides every curl error,
# and grep -c prints 0 on an empty or cut-off body, so a failed fetch read as
# "the page lacks the claim". Here curl runs with -sS -f -m: errors print, an
# HTTP error status is a failure, and a stalled fetch times out. curl itself
# exits 18 when a body ends short of its Content-Length. The HTTP code, byte
# count and ETag of every fetch print before anything is searched.
#
# Exit: 0 = served and matching; 1 = fetched fine but content wrong
# (generated_at differs, phrase absent); 2 = a fetch failed, so nothing about
# the content is known.
#
# Env: WORTHIT_BASE (default https://worthit-gg.vercel.app),
#      CHECK_TIMEOUT seconds per fetch (default 10).

set -u
appid="${1:?usage: evals/check_production.sh <appid> [phrase ...]}"
shift
base="${WORTHIT_BASE:-https://worthit-gg.vercel.app}"
timeout="${CHECK_TIMEOUT:-10}"
repo="$(cd "$(dirname "$0")/.." && pwd)"
tmp="$(mktemp -d)"
trap 'rm -rf "${tmp:?}"' EXIT

# fetch <label> <url> <outfile>: prints "code bytes etag", returns curl's rc
fetch() {
  local label="$1" url="$2" out="$3" meta rc etag
  meta="$(curl -sS -f -m "$timeout" -D "$out.h" -o "$out" \
          -w '%{http_code} %{size_download}' "$url" 2>"$out.err")"
  rc=$?
  etag="$(tr -d '\r' <"$out.h" 2>/dev/null | awk 'tolower($1)=="etag:"{print $2}' | tail -1)"
  printf '%-5s %s  http=%s bytes=%s etag=%s\n' "$label" "$url" \
    "${meta% *}" "${meta#* }" "${etag:-none}"
  if [ "$rc" -ne 0 ]; then
    printf '      FETCH FAILED: curl rc=%s: %s\n' "$rc" "$(tr '\n' ' ' <"$out.err")"
  fi
  return "$rc"
}

status=0

local_file="$repo/site/public/verdicts/$appid.json"
if fetch json "$base/verdicts/$appid.json" "$tmp/json"; then
  live="$(jq -r '.generated_at // "none"' "$tmp/json" 2>/dev/null || echo unparseable)"
  want="$(jq -r '.generated_at // "none"' "$local_file" 2>/dev/null || echo "no local file")"
  if [ "$live" = "$want" ]; then
    printf '      generated_at %s  MATCH\n' "$live"
  else
    printf '      generated_at live=%s local=%s  MISMATCH\n' "$live" "$want"
    status=1
  fi
else
  status=2
fi

if fetch page "$base/verdict/$appid" "$tmp/page"; then
  for phrase in "$@"; do
    n="$(grep -cF -- "$phrase" "$tmp/page")"
    if [ "$n" -gt 0 ]; then
      printf '      phrase x%s  "%s"\n' "$n" "$phrase"
    else
      printf '      phrase ABSENT  "%s"\n' "$phrase"
      [ "$status" -eq 0 ] && status=1
    fi
  done
else
  status=2
fi

case "$status" in
  0) echo "RESULT: served and matching" ;;
  1) echo "RESULT: CONTENT WRONG (every fetch succeeded)" ;;
  2) echo "RESULT: FETCH FAILED - content not judged" ;;
esac
exit "$status"
