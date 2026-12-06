#!/usr/bin/env bash
set -uo pipefail
repo="${1:-RMBarros-Dev/Olokuti-Digital}"
status=0
for endpoint in tags 'code-scanning/alerts?state=open' 'dependabot/alerts?state=open' 'secret-scanning/alerts?state=open'; do
  printf '\n=== %s ===\n' "$endpoint"
  if [[ "$endpoint" == tags ]]; then
    gh api --paginate "repos/$repo/$endpoint" --jq '.[].name' || status=1
  else
    gh api --paginate "repos/$repo/$endpoint" --jq '.[] | {number,state,html_url}' || status=1
  fi
done
exit "$status"
