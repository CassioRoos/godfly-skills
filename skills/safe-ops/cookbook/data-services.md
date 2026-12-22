# Data and service operations

Apply [Safe Ops](../SKILL.md) to the named environment, service, dataset and affected users. Identify the target with a non-sensitive label. Treat unknown environments as production. An example or an available connection does not authorize an action.

## Data handling

Keep reads authorized, selective and bounded by scope, time and volume. Use synthetic data for tests. Prefer counts, redacted shapes and non-sensitive identifiers over full rows, raw payloads or connection strings. Never expose credentials or store operational records in personal memory. Sanitize output, logs and artifacts before display or storage. Keep customer data out of external services, public reports and PRs. If an internal task genuinely requires identifiable records, establish the specific authorization and approved destination first. QA evidence stays sanitized.

## Databases

- Reads (L1). Confirm the target and relevant schema. Select only necessary fields. Prefer an appropriate read replica when available, accounting for lag. Use read-only transactions and timeouts where supported. Check the cost of counts or scans before running them.
- Writes (L3). Preview the exact predicate, expected count and sanitized effect before executing. Use transactions for multi-step writes where supported. For bulk operations, bound batches by stable keys. Check affected counts and resulting state before committing. Roll back and inspect discrepancies. Read back the committed result.
- Deletions and schema changes (L4). Show the exact targets, migration or deletion, dependencies, loss, recovery and limits. Obtain explicit approval of that preview. Verify an authorized, protected recovery path before changing data. Treat backup creation, restoration and eventual removal as scoped operations. Never assume permission to drop a backup.

## APIs

Verify the environment, endpoint, method, sanitized payload and meaningful side effects. Bound reads (L1). Preview writes (L3) and use a supported dry run when available. For deletion (L4), confirm identity, recovery limits and explicit approval of the exact preview. Respect rate limits. After a timeout, check for a completed effect before retrying any non-idempotent call. Read back authoritative state.

## Caches and queues

- Inspect bounded metadata, key scope or queue depth (L1). Avoid dumping message bodies.
- Preview the exact keys for targeted invalidation (L3). Check ownership and effects on shared users. Escalate to L4 if loss is destructive.
- For a flush or purge (L4), establish what can be rebuilt or replayed, what would be lost and the recovery load. Verify the backup or replay plan and obtain approval of the exact preview. Do not assume every key is disposable.

## Logs

Bound the time range and volume. Check retention requirements and active investigations before any rotation. Treat destructive truncation as L4. Never decide to delete audit or access logs. A documented retention action requires an explicit user decision and a recorded basis.
