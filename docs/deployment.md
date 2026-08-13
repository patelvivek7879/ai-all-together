# Deployment Process

## Standard Deploy Flow

Merges to `main` trigger a build, then a deploy to staging automatically.
Production deploys require a manual approval step from a second engineer
and are gated behind the `#deploys` Slack channel bot, which posts a
summary of the changes and links to the diff.

## Rollback Procedure

If a production deploy causes an incident, run `devctl rollback <service>`
to revert to the last known-good build. Rollbacks do not require the
second-approver step since they are treated as incident mitigation, not a
new change.

## Freeze Windows

No production deploys are permitted during the last 48 hours of the
fiscal quarter, except for security patches classified as critical
severity. Freeze exceptions require sign-off from the on-call lead.
