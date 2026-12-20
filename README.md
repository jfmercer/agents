# Agents

These are my agents and skills.

## Repository settings

[`.github/repository.json`](.github/repository.json) defines the merge defaults
and repository features for `jfmercer/agents`. The script always targets that
repository, even from a fork. Branch rulesets are managed separately.

Use Python 3 and an authenticated GitHub CLI. Run `scripts/repository-settings check`
to see differences. After reviewing them, an administrator can run
`scripts/repository-settings apply` to update GitHub and verify the result.

The read-only workflow checks for drift on pushes to `master`, daily at
06:17 UTC, and on manual runs. Run `python3 scripts/test_repository_settings.py`
to test the script offline.

## License

This repository itself is licensed under [`MIT`](LICENSE).

