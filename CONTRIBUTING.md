# Contributing

Thanks for helping improve `pixel-sign-skill`.

This project values small, reviewable contributions with clear verification.

## Issues

Before opening an issue:

- Search existing issues.
- Confirm the issue applies to `pixel-sign-skill`.
- Include enough context for maintainers to understand or reproduce the request.

Bug reports should include:

- What happened.
- What you expected.
- Steps to reproduce.
- Relevant logs, screenshots, or files.
- The smallest verification step that demonstrates the issue.

Feature requests should include:

- The use case.
- Why the current project does not solve it.
- Risks or compatibility concerns.
- Suggested files or behavior that may need to change.

## Pull Requests

Pull requests should:

- Focus on one reviewable intent.
- Use a branch.
- Follow Conventional Commits.
- Include tests or verification appropriate to the change.
- Update documentation when behavior or usage changes.
- Avoid unrelated formatting or dependency churn.
- Avoid secrets, private contact details, and project-specific sensitive information.

## Review Pack

Use this format for meaningful changes:

```md
## Review Pack
Repo:
Branch:
PR:
Task:
Status: done / blocked / needs review
Summary:
Commits:
Files changed:
Verification:
Risk level:
Rollback plan:
Human decision needed:
Next recommended task:
```

## Verification

Every contribution should include verification.

```bash
pip install pillow
bash scripts/validate.sh
```

The tests use a pretend clock, so no hardware is needed. If you changed how the skill talks to the clock, say whether you tried it on a real TC002 and which firmware it runs.

For new signs or sounds:

- Attach a preview made with `scripts/make_signs.py NAME --theme THEME --out DIR --preview DIR`.
- Only submit original characters and tunes, not ones from real games, shows or brands.

If verification cannot be run, explain why and provide the exact command maintainers should run.

## Maintainer Review

Maintainers may request narrower scope, clearer verification, additional tests, or safer defaults before merging.
