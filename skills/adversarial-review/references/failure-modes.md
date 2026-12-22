# Failure Analysis

Ask what specifically fails, how bad it is, and whether anyone would notice.

**The invented-number rule.** This lens was once measured producing eighteen
fabricated probability figures on a codebase with no telemetry, then reasoning
from the totals it had invented. The template did that: a table with a slot for
every factor gets every slot filled. So use words, not scores. An analysis that
says `UNDETERMINED` for likelihood in every row is a good analysis if no row had
data.

## 1. Name the failure modes

Be specific. Not "the database fails" but "write timeout on the invoices table
when batch processing overlaps with API traffic".

## 2. Rate each one

| Factor | Values | Read it from |
|---|---|---|
| **Severity** | high / medium / low | Blast radius. High is data or money loss, a security breach, or a full outage. |
| **Visibility** | silent / delayed / loud | The log, metric, alert, or reconciliation that would catch it. No such thing means silent. |
| **Likelihood** | what the source says, or `UNDETERMINED` | Incident history, traffic volume, or error rates, cited. Never "similar systems usually", never how bad it would be. |

Order the work by severe and silent first. A database going down is loud. Data
quietly corrupted for weeks is worse. A sourced likelihood can raise a finding.
It never lowers one: "unlikely" is not a reason to skip a silent, severe failure.

## 3. Trace the dependency chain

Follow the operation from trigger to result. At each link ask:

- What happens if it fails, and what if it is only 10x slower?
- Is the caller's timeout longer than the downstream timeout, including every
  downstream retry? If not, the caller gives up while the work continues.
- Can a retry repeat a side effect?
- If step 2 of 3 fails, are steps 1 and 3 still consistent?
- What happens when the link comes back: a queue drain, a reconnect surge, a
  consistent state?

Two chain-level failures that a link-by-link reading misses:

- **Timeouts that don't shrink down the chain.** The gateway gives up while the
  services below it still hold connections. Pass the remaining deadline along,
  and cancel downstream work when the caller stops waiting.
- **Retries at every layer.** Three layers retrying three times is 27 requests.
  One layer owns retries: the one that knows the failure is transient, the
  operation is idempotent, and enough of the deadline remains.

## 4. Check the fixes people get wrong

- **Write, then publish.** If the process dies between the commit and the
  publish, what sends the message? Use a transactional outbox, or change data
  capture from the committed write, with idempotent consumers. Publishing first
  only reverses the bug: consumers act on a record that may never commit.
- **Two leaders.** A lock with a TTL is not enough alone: a paused holder can
  resume after its lock expires. Use fencing tokens checked by the resource
  itself, or a single writer.

## Output

Group by the decision the reader has to make. Leave out empty groups.

```markdown
### Blocks release
- **<failure mode>**: <what happens>. Severity: <why>. Visibility: <what would or
  would not catch it>. Likelihood: <source, or UNDETERMINED>. Fix: <action>.

### Ship only with detection added
<severe and silent, where the full fix is larger than this release: add the log,
metric, or reconciliation that makes it loud, then ship>

### Accept, with the risk stated
<why it is tolerable, and who accepts it>

### What I could not determine
<each missing input, and the one artifact that would settle it>
```

Report the conclusions through the output contract in SKILL.md.
