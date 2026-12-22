# Local System Operations

Safe patterns for file management, processes, and environment setup.

## File Operations

### Create / Edit (L2)

Use scoped repository edits normally. Before copy, move or rename, inspect the
exact source and destination. A destination that exists is not a backup slot:
stop or choose a new unique slot; never silently overwrite it.

### Bulk cleanup (L3-L4)

Resolve and show exact task-owned targets first. Never flatten a set of files
into one dated directory: duplicate basenames overwrite each other.

For **quiescent regular files**, use the bundled Python 3 helper:

```bash
python3 <skill-dir>/scripts/safe-trash.py /absolute/backup-parent /absolute/a/notes.txt /absolute/b/notes.txt
# After approval of those exact targets and recovery location:
python3 <skill-dir>/scripts/safe-trash.py /absolute/backup-parent /absolute/a/notes.txt /absolute/b/notes.txt --apply
```

Preview is read-only. Apply creates a unique private run directory, saves original
paths and SHA-256 digests, copies each file to its own slot, verifies it and only
then removes the source. Missing/nonregular/duplicate sources fail preflight.
Requires enough backup space. After helper changes, run
`python3 <skill-dir>/scripts/acceptance.py` (isolated fixtures). This is not an atomic snapshot of files with active
writers; stop writers or use the platform's supported snapshot/backup facility.

On failure, preserve the reported recovery directory, inspect its map and
payloads plus remaining originals, and stop. Never delete a backup on error.
To restore, verify each payload digest and original path from `restore-map.json`;
copy it back only if the original is absent. Resolve conflicts explicitly.
Backups containing secrets stay private and out of Git and shared logs.

For directories, inspect the exact tree and archive requirements separately.
Use a unique private destination outside the source tree and retain an original
path map. Verify preservation before removal. Do not pass a broad root, home,
workspace root, unresolved variable or glob to a recursive delete.

## Stopping a process (L3)

Show the exact PID, command and owner first. Send SIGTERM. Use SIGKILL (L4) only if
that fails. Recheck the PID's identity right before stopping it. Never reselect every
PID on a port after a different preview was approved.

## Environment Management

### View (L1)
```bash
# Inspect variable names/presence through a parser without displaying values.
# Never dump env, .env, credentials or browser-token stores.
```

### Modify (L2 local, L3 shared)
```bash
# Local .env changes (L2)
# Preview: name the key and intended non-secret effect; never print its value.

# Edit with backup
# Copy into a fresh private backup directory, verify it, then modify.
# Do not use a same-day filename that can overwrite the previous backup.

# Shell environment (L2 — session only)
export <VAR>=<value>
```

### Secrets Handling
- NEVER echo or log secret values
- NEVER commit .env files
- When showing env vars, redact sensitive values:
  ```
  DATABASE_URL=postgres://user:****@host:5432/db
  API_KEY=[REDACTED]
  ```

## Cleanup

### Temp Files (L4 — recursive delete)
```bash
# Preview: show age and size
find /tmp -mindepth 1 -maxdepth 1 -mtime +7 -exec ls -ld {} \;

# rm -rf is L4 by definition: explicit approval, with the recovery path or its absence stated.
# Prefer a unique recoverable archive; do not flatten paths.
# Resolve exact task-owned directories from the preview; obtain approval.
# Move only those named paths to a unique backup, preserving their locations.
# Do not execute a broad age-based move over /tmp.

# Recovery: verify the original-path map and payload before restoring.
```
