# Evaluation summary

Embedding model: sentence-transformers/all-MiniLM-L6-v2

Questions: 37. Questions with a relevant document: 34.

Retrieval hit rate @4: 100.0% (34/34 eligible questions).

Answer faithfulness: 100.0% (39/39 claims supported).

Question counts by judge status: scored = 34, abstained = 3.

Retrieval misses: none.

## Abstention and coverage

All 34 answerable questions received answers. All 39 cited quotes matched the corresponding retrieved source passages. Each of the three unanswerable questions returned `insufficient_context` and contributed zero claims to the faithfulness denominator.

| Question | Best cosine score | Observed behavior |
| --- | ---: | --- |
| q35 · Sourdough baking time | 0.166 | All passages fell below the 0.30 threshold. The application abstained before generation. |
| q36 · Production Redis memory limit | 0.482 | Gemini received matching passages and returned an empty claims list. |
| q37 · Site-specific PostgreSQL replication-slot retention | 0.400 | Gemini received matching passages and returned an empty claims list. |

## Requests and limitations

The free-tier run completed 36 generation calls and 34 judging calls. Eight connection errors and two HTTP 503 responses recovered on retry. There were zero HTTP 429 responses, skipped questions, or unresolved errors. [Request log](requests.jsonl)

The same Gemini model generated and judged the answers. Faithfulness measures support for the claims an answer makes. For q14 the judge supported both claims, yet the answer omitted that an in-flight reader can put stale data back into the cache. [Per-question answers, passages, and verdicts](results.json)
