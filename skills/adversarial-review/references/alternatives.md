# Competing Alternatives

Map the realistic options and test each one against the evidence. The aim is to
find what rules an option out, not to collect support for the favorite.

## Steps

1. **List the options before rating any.** Include the user's proposal, doing
   nothing or the simplest version, and reuse of something that already exists.
   Add an option the user hasn't raised if a credible one exists. Options must
   differ in kind: "React with Redux vs React with Zustand" is one option with
   two variations. Two real options beat five padded ones.
2. **List the evidence.** Hard requirements, soft requirements, existing
   architecture, team skill and time, operating cost, scale, and the known
   failure modes of each option.
3. **Rate one row at a time, across all options.** Rating a whole option at once
   lets the first or favorite option collect generous scores.
4. **Eliminate, then differentiate.** A hard requirement an option cannot meet
   removes it, however well it does elsewhere. Then look only at the rows where
   the remaining options differ. A row where every option scores the same
   decides nothing.
5. **Name the unknowns that could change the answer**, with the cheapest check
   for each.

Ratings: `++` strongly supports, `+` supports, `o` neutral, `-` contradicts,
`--` strongly contradicts, `?` unknown. Every `++` and `--` needs a cited
source. Without one, write `?`. Count contradictions, not supports.

## Example: syncing data from third-party systems

| Evidence | Polling | Webhooks | Change data capture |
|---|---|---|---|
| Hard: no access to the third party's database | ++ | + | -- |
| Updates visible within seconds | -- | ++ | ++ |
| Delivery guaranteed | + | - | ++ |
| 1,000 integrations | - | + | ++ |

The hard requirement eliminates change data capture despite its strong column.
Between the other two, freshness and scale favor webhooks, and delivery favors
polling. Recommendation: webhooks with idempotent processing, plus a slow
reconciliation poll that catches missed deliveries.

## Report

```markdown
### Options
1. [Option]: [one line]. Precedent: [cited, or "none found"]

### What Decides It
- [Evidence that separates the options, with its source]

### Recommendation
[Option X], because [reasons]. Choose [Option Y] instead if [condition].

### Unknown
- [Gap] -> [cheapest check]
```

Include the matrix only when it changes what the reader does next. A precedent
is a system you can cite. Never fill that slot from a general impression.
