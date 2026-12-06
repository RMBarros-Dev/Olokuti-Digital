#!/usr/bin/env bash
# Runs only from the metrics workflow with an already-generated working tree.
set -euo pipefail

git add -- README.md assets/metrics/repository-languages.svg
if [[ -f README.pt-BR.md ]]; then
  git add -- README.pt-BR.md
fi
if git diff --cached --quiet; then
  echo "Metrics already current."
  exit 0
fi

: "${GH_TOKEN:?Configure METRICS_APP_ID and METRICS_APP_PRIVATE_KEY before publishing metrics PRs.}"
: "${BASE_BRANCH:?Missing default branch.}"
open_heads=$(gh pr list --base "$BASE_BRANCH" --state open --json headRefName --jq '.[].headRefName')
if grep -q '^chore/metrics-refresh-' <<< "$open_heads"; then
  echo "Existing metrics PR awaiting review."
  exit 0
fi

base=$(git rev-parse HEAD)
tree=$(git write-tree)
branch="chore/metrics-refresh-${base:0:12}-${tree:0:12}"
ref="refs/heads/$branch"
gh auth setup-git
remote=$(git ls-remote --refs origin "$ref")
if [[ -z "$remote" ]]; then
  git switch -c "$branch"
  git -c user.name=metrics-bot -c user.email=metrics-bot@users.noreply.github.com \
    commit -m "chore: refresh repository engineering metrics"
  # Expect the remote ref not to exist; never overwrite a pre-existing branch.
  if ! git push --force-with-lease="$ref:" origin "HEAD:$ref"; then
    echo "::error::Could not confirm creation of $branch. Rerun to check and reuse it safely."
    exit 1
  fi
else
  expected=$(cut -f1 <<< "$remote")
  git fetch --no-tags origin "$ref"
  actual=$(git rev-parse FETCH_HEAD)
  [[ "$actual" == "$expected" && "$(git show -s --format=%P "$actual")" == "$base" &&
    "$(git show -s --format=%T "$actual")" == "$tree" ]] || {
    echo "::error::Existing $branch does not match the generated revision. It was not changed."
    exit 1
  }
fi

if ! gh pr create --base "$BASE_BRANCH" --head "$branch" \
  --title "chore: refresh repository engineering metrics" \
  --body "Generated metrics only. Review and merge manually after checks pass."; then
  # A lost response can hide a successfully created PR. Do not delete the ref
  # based on a negative or failed lookup. Reuse by base + tree on the next run.
  if url=$(gh pr list --base "$BASE_BRANCH" --head "$branch" --state open --limit 1 \
    --json url --jq '.[].url') && [[ -n "$url" ]]; then
    printf 'Metrics PR already exists: %s\n' "$url"
  else
    echo "::error::Could not confirm the metrics PR. Preserved $branch; rerun to reuse the same revision or inspect it manually."
    exit 1
  fi
fi
