# Failure analysis

## Q14 omitted the consequence of a cache race

The answer correctly advised deleting the cached entry after the database commit and identified a race with an in-flight reader. It stopped before explaining what goes wrong. A reader that fetched the old value can write it back after the deletion, leaving subsequent requests with stale data. The judge supported both stated claims. [Q14 answer, evidence, and verdicts](../evaluation/full-live-2026-12-17/results.json)

## Similarity can favor a related passage

Q16 asked how to prevent simultaneous refreshes of one expired key. A passage on cache invalidation ranked first (0.459). The passage explaining how to coalesce refreshes ranked fourth (0.397). Including four passages recovered the expected document. [Retrieval rankings](../evaluation/baseline/results.json)

For Q36 and Q37, general Redis and PostgreSQL passages cleared the 0.30 similarity threshold despite lacking the requested deployment settings. Gemini abstained on both. The unrelated baking question, Q35, fell below the threshold and the application abstained before generation. [Abstention results](../evaluation/full-live-2026-12-17/summary.md)

## Limits of the faithfulness score

The same Gemini model generated the answers and judged all 39 stated claims as supported. The score therefore reflects that model's assessment of the evidence. Answer completeness requires a separate comparison with the expected facts, as the omitted stale-cache consequence in Q14 shows.
