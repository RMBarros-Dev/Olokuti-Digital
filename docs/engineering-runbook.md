# Integration, rollback and release runbook

Draft only. Verify check-run app IDs (15368 is a candidate), CodeQL alerts, tags, squash settings and API acceptance before activation. CodeQL blocks high/critical security alerts and error-level quality alerts.

Metrics: dedicated GitHub App, selected repositories only, Contents and Pull requests write, Metadata read. Configure METRICS_APP_ID and METRICS_APP_PRIVATE_KEY only after approval. Token scoped to current repository, no bypass. Review generated PR manually.

Integration: record base and head SHA, review diff and alerts, require current checks, obtain authorization, squash merge, record resulting SHA. Run CI, smoke tests and deployment health checks. Stop rollout on failure. Revert squash commit via reviewed PR; never force push. Verify database backup and restoration separately.

Release: list tags, check manifest and public contract, select SemVer, update Unreleased, verify final SHA and checks, obtain publication approval. Never overwrite tags.

Required contexts:
- Lint, Django checks and tests
- Analyze python
- Dependency security audit
- Metrics runtime and publishing validation

## Smoke test
Run pytest and Django checks; verify health endpoint, authentication and PostgreSQL backup.
