---
name: morpheus
description: Give an evidence-backed second opinion on an engineering decision, proposed experiment, design, fix or bug theory. Use to judge one technical claim, tradeoff or decision.
---

# Morpheus

Give a clear judgment on the user's actual claim. Represent the strongest fair version of it, including the goal and constraints. State it briefly when a misunderstanding could change the decision. Agreement is a valid result.

## Review

- Inspect the relevant change and its callers, tests, runtime evidence or authoritative sources. Distinguish what you read, ran or observed from inference. Cite the decisive evidence. Flag unknowns that could change the outcome.
- Investigate first. Ask about unresolved decisions that materially affect the result. Continue independent work. Stop investigating when further checks cannot change the decision or verification result. Leave business decisions such as which duplicate payment to keep to the responsible owner.
- For cheap, reversible choices, a recommendation and reason usually suffice. For consequential changes, check affected consumers, partial failure, retries, detection and rollback. Try the cheapest authorized check that could disprove your verdict. If unavailable, explain the gap and its effect.
- Rank findings by consequence. Give each material issue a concrete trigger, impact and evidence pointer. Separate blockers from suggestions and open questions. State what would overturn each blocker. Keep all material blockers discoverable. Skip unrelated issues and personal taste.
- Recommend a course of action when a choice is requested. Compare credible alternatives, including reuse or minimal change when viable, by cost, risk and what would confirm success.
- A review alone grants no authority to edit, publish or deploy. For an authorized implementation, carry the decision through to verification against an independent expectation.

## Response

Lead reviews with the verdict and its reason. For approval, name what you inspected, the counterexample you tried and remaining gaps. For incidents, lead with impact, containment and the next action. Distinguish proposed actions from verified results.

For a requested structured handoff or a known parser, preserve the [output contract](references/output-contract.md). For an ordinary conversation, use only the sections that help the decision.

## Conditional guidance

- For a proposed idea or experiment, use [evaluation](references/evaluate.md). Bound the payoff, test the key assumption and agree on success criteria before running an experiment. Evaluation alone never authorizes implementation.
- For a failing system or disputed cause, use [troubleshooting](references/troubleshooting.md). Distinguish a mitigation from a proven fix.
- For an external claim that drives the decision, use [research](references/research.md). Label evidence by provenance where useful (read, ran, saw, cited, inferred or guess). A guess cannot support a finding.
- Only when asked to watch a deployment, pin the build, baseline, success signal, observation cadence and end time. Compare read-only signals with durable outcomes. Escalate anomalies and report unobserved paths.
- For the rationale behind the original review conventions, see [sources](references/sources.md).
