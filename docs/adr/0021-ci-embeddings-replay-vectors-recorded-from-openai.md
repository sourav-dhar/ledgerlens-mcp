# CI embeddings replay vectors recorded once from OpenAI

Hybrid retrieval and the RAG evaluations need embeddings, and ADR 0009 chose OpenAI's `text-embedding-3-large` at 1024 dimensions. Calling OpenAI from every pull request's CI would cost money on every run, fail on rate limits, and could not run on forks, which have no secrets; a stand-in embedder (hashed words, a local model) would make every retrieval test and evaluation measure the stand-in instead of the system. So the local stack and PR CI embed through `embeddings-sim`, an OpenAI-compatible `/v1/embeddings` that answers from vectors **recorded once from the real API and committed**: every corpus passage with its contextual prefix and every golden question, keyed by the SHA-256 of model, dimensions and text, stored as float16 (a cosine changes by well under a thousandth) in 16 shards of about 240 KB.

`poe embeddings-record` embeds only the inputs not yet recorded (the whole corpus costs a few US cents and 20 seconds) and drops what nothing uses; a test fails while any corpus passage or golden question lacks its recording, so a corpus edit cannot silently degrade retrieval. Text the simulator never recorded, such as an ad-hoc query typed locally, gets a deterministic hashed stand-in, flagged in a response header. Separately, an evaluation workflow (`.github/workflows/evals.yml`) calls the real API with the repository's `OPENAI_API_KEY` secret, on `main` and on demand, so drift between the recordings and the live model shows up: it fails when any golden question's live vector falls below 0.99 cosine of its recording (measured: 0.9989 at the least).

## Considered Options

- **Real OpenAI in every CI run**: the most faithful, but paid per run, flaky at rate limits, and unavailable to fork PRs.
- **A hashed bag-of-words embedder in CI**: free and deterministic, but vector search becomes a second lexical search, and the evaluation of hybrid against full text measures nothing.
- **A local open embedding model** (for example a small sentence-transformers model): real semantics, but a different model and dimension from the one deployed, a heavy image, and results that would not transfer.

## Consequences

- PR CI retrieves with the deployed model's real vectors for every passage and every golden question, at no cost and with no network call to OpenAI.
- Changing a passage's text, the contextual prefix, the model or the dimensions requires `poe embeddings-record` (with `OPENAI_API_KEY`) before CI passes; the failing test names the command.
- The simulator also carries chaos knobs (a throttle naming any `Retry-After`, added latency, an error rate), so the degradation to full text is tested against the running stack, through the gateway.
- Only text that was recorded is meaningful as a query; end-to-end tests use golden questions, not ad-hoc text.
