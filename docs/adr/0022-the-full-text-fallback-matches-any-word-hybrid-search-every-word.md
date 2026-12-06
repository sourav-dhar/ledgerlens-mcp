# The full-text fallback matches any word; hybrid search requires every word

When the query cannot be embedded, `/v1/kb/search` answers by words alone (resilience LLD §8). Its query was `websearch_to_tsquery`, which requires every word. The RAG evaluation's ablation showed what that costs: the golden questions are asked in full, as an agent asks them, and a question shares only some of its words with the passage that answers it. Words alone scored a recall@5 of **0.026**: the expected sections were almost never in the top five. So the "degraded, but still answering" path answered almost nothing.

The fallback now matches **any** word of the question. `ts_rank_cd` ranks by how densely the matched words occur (a word repeated counts again, so this is not a count of distinct words matched); quoted phrases stay phrases; a dash on its own or before a number is treated as punctuation; and a query that excludes a word keeps websearch's meaning, because "or not this word" would match nearly everything. On the same questions the fallback's recall@5 is **0.575** (MRR 0.47).

Hybrid search keeps requiring every word. Making its words half match any word too lowered hybrid recall@5 from 0.894 to about 0.80 (0.799 to 0.807, depending on how ties fell, at the time of the measurement): reciprocal-rank fusion weighs both lists equally, and the broad words list pushed good vector hits out of the top five. A sweep of the words list's weight found nothing better than ignoring it, apart from a 0.1 weight that moved recall@5 from 0.894 to 0.895. A gain that small would be fitted to these 135 questions, so it was not taken. Requiring every word keeps the words half as a precision signal, for the keyword queries the golden set underrepresents: error codes, document codes, defined terms.

## Considered Options

- **Any word in both paths, equal weights**: the simplest, but it lowers hybrid recall@5 by 0.09.
- **Any word in both, the words list weighted lower in the fusion**: no weight beat requiring every word by more than noise on this set.
- **Requiring every word in both** (as built before): it leaves the fallback nearly useless for questions asked in full.

## Consequences

- When OpenAI is unavailable, search still finds the answer in the top five for most questions, and says it is `degraded`.
- The two paths rank differently by design. The evaluation reports both: `hybrid`, and `fallback` among the ablations.
- If the golden set gains keyword-style questions, the weighting should be measured again; the ablation and the sweep are cheap to rerun.
