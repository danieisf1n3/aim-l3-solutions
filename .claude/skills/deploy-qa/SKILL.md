---
name: deploy-qa
description: Deploys a tagged build to the qa or staging environment through a fixed script with a dry run first. Use when the user asks to deploy, release or push a version to qa or staging. Not for production deployments, rollbacks, or questions about how deployment works.
license: MIT
metadata:
  owner: yen-nhi
  version: "1.1.0"
allowed-tools: Bash(python3 "${CLAUDE_SKILL_DIR}/scripts/deploy.py" * --dry-run)
---

# Deploy to QA

Degree of freedom: low. Run the script exactly as written. Do not build another deploy command, even if the script refuses.

1. Get the environment (`qa` or `staging`) and the version (`v1.2.3`). Ask for any that is missing. Do not guess the latest version.
2. Run `python3 "${CLAUDE_SKILL_DIR}/scripts/deploy.py" --env <env> --version <version> --dry-run`.
3. Exit code 3 means the request is refused. Tell the user the reason and stop. Production goes through the release manager.
4. Show the dry-run plan and ask the user to confirm this exact environment and version.
5. After a yes, run the same command without `--dry-run`. The permission prompt appears here on purpose.
6. Report the script's last line. If it fails, do not run it again. Give the error to the user.
