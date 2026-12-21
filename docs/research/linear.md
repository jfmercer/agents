# Coordinating concurrent work in Linear

Use Linear to record ownership and dependencies. If two workers must never start the same issue, give one dispatcher authority over starts or require an external atomic claim keyed by issue UUID.

## Identity and scope

- [Linear assigns one human owner](https://linear.app/docs/assigning-issues). Delegation keeps that person accountable and requires the agent to have team access. [OAuth](https://linear.app/developers/oauth-2-0-authentication) can act for a user or as an app. [Agent installation](https://linear.app/developers/agents) requires an admin. The `app:assignable` scope permits delegation. Agents cannot be project leads or members, and app actors cannot request admin scope.
- [Projects can span teams](https://linear.app/docs/projects). The [GraphQL schema](https://github.com/linear/linear/blob/master/packages/sdk/src/schema.graphql) requires a project's teams to include the issue's team when setting `projectId`. An issue can also move teams and retain its UUID. Enforce a narrower mandate by checking the workspace, project and allowed teams on each fresh read, including both endpoints of a proposed link. Hold ambiguous or inaccessible cases for human review.

## Dependencies and claims

- A [parent](https://linear.app/docs/parent-and-sub-issues) groups work. New sub-issues can inherit an assignee, so ownership alone is weak evidence that someone started. The [schema](https://github.com/linear/linear/blob/master/packages/sdk/src/schema.graphql#L17814-L17816) forbids self-ancestry. [Blocking relations](https://linear.app/docs/issue-property) flag dependencies. If A blocks B, check A before starting B. The documentation describes indicators and gives no general guarantee that a blocked transition will fail. Escalate cycles or unclear cancellation outcomes.
- [issueUpdate](https://github.com/linear/linear/blob/master/packages/sdk/src/schema.graphql#L21490-L21501) takes an identifier and [partial input](https://github.com/linear/linear/blob/master/packages/sdk/src/schema.graphql#L17764-L17893). Neither exposes an expected version, an unassigned precondition or a retry key. Two workers can each write and verify in succession and both start. Serialize decisions, send only changed fields, prefer label deltas over list replacement, and recheck for intervening human edits. Pause on conflict.

## Recovery and connector checks

Inspect [GraphQL errors even on HTTP 200](https://linear.app/developers/graphql). Respect [Retry-After on rate limiting](https://linear.app/developers/rate-limiting). After a timeout, reconcile against a durable operation record and current state before replaying a write. Ask a human if the outcome remains unclear.

[Webhooks](https://linear.app/developers/webhooks) retry failed deliveries after one minute, one hour and six hours, then may be disabled. Verify signatures and timestamps, deduplicate by Linear-Delivery, persist before acknowledging within five seconds, and periodically reconcile from fresh reads.

These are API findings. Inspect the connector's advertised tools separately for relation reads, partial writes, identity selection, response headers and event subscriptions. Where only list and update tools exist, use paginated reconciliation and keep exclusive dispatch outside the connector.
