# Changelog

## [0.6.1](https://github.com/sourav-dhar/ledgerlens-mcp/compare/v0.6.0...v0.6.1) (2026-12-06)


### Continuous Integration

* run the paid evaluation only when retrieval's code or data changes ([df64d5b](https://github.com/sourav-dhar/ledgerlens-mcp/commit/df64d5b5e7ff3bbfd41cc46336ddb4672385d2c4))

## [0.6.0](https://github.com/sourav-dhar/ledgerlens-mcp/compare/v0.5.0...v0.6.0) (2026-12-06)


### Features

* accept a knowledge search question of up to 400 characters ([9b544c4](https://github.com/sourav-dhar/ledgerlens-mcp/commit/9b544c48ec2cf8bb558d4163adf6f05a7d2ce7c1))
* **core-api:** hybrid search, fusing full-text and vector hits by reciprocal rank ([a6780c5](https://github.com/sourav-dhar/ledgerlens-mcp/commit/a6780c5fb7a91861f55877c35fefb2bd261df94c))
* **core-api:** let an evaluation rank by one half of the fusion ([be883cc](https://github.com/sourav-dhar/ledgerlens-mcp/commit/be883ccf97fe02f158d4cd06fca9f4b3cc6c50e1))
* **embeddings-sim:** replay vectors recorded once from OpenAI, so CI retrieves for real ([4416129](https://github.com/sourav-dhar/ledgerlens-mcp/commit/4416129a4f5d8a2cea76dbc760bbdb2f82cf8c9b))
* **ingest-worker:** consume the ingest queue with backoff, a dead-letter queue and dedupe ([04bb718](https://github.com/sourav-dhar/ledgerlens-mcp/commit/04bb718d1e6ae0e5e3467f6361150cdd3fddb51e))
* **ingest-worker:** embed every chunk on its way in, against a shared daily spend cap ([6d24cdf](https://github.com/sourav-dhar/ledgerlens-mcp/commit/6d24cdf1783fa7e7993558aa0e761ffe10a5a072))
* **ingest-worker:** load the corpus through ingestion as its own database role ([fb0bc61](https://github.com/sourav-dhar/ledgerlens-mcp/commit/fb0bc61417c2bcb30436635d3352054ec8d3ab46))
* **ingest-worker:** read every corpus format back into a document and its chunks ([5b57233](https://github.com/sourav-dhar/ledgerlens-mcp/commit/5b57233a0da4cfd4024a17c5f19f3d8cda364f82))
* **ingest-worker:** run the queue path in the local stack and prove it end to end ([47c35bc](https://github.com/sourav-dhar/ledgerlens-mcp/commit/47c35bc8cb088c7535e58ee5d60f0a2f240febec))
* **kosha-corpus:** render the corpus deterministically into five formats ([9864770](https://github.com/sourav-dhar/ledgerlens-mcp/commit/986477083222327336af6e48a31da3a0e194f207))
* **kosha-embeddings:** an OpenAI embeddings client with a breaker, a limiter and a spend cap ([2e443a4](https://github.com/sourav-dhar/ledgerlens-mcp/commit/2e443a44678730879b062a1ae3bf0d6432010b63))
* **kosha-evals:** report retrieval in CI and answer quality with the real API ([e56dff5](https://github.com/sourav-dhar/ledgerlens-mcp/commit/e56dff584289ecf1ab5d87f5278ea8add6871703))
* **kosha-evals:** score a ranking against a golden question's sections ([5850748](https://github.com/sourav-dhar/ledgerlens-mcp/commit/58507489f09789a0fc786e76d54ea47b707806f7))
* mark passages written to steer an AI and warn whoever reads them ([cfa3fba](https://github.com/sourav-dhar/ledgerlens-mcp/commit/cfa3fba3a2ecbeceb84e2f77d0ae96ce8c9f4093))
* **mcp-gateway:** say when a knowledge search ranked by words alone ([74a92ab](https://github.com/sourav-dhar/ledgerlens-mcp/commit/74a92ab5bdf79f367cc42fdbbd8cb9340af5b771))
* run hybrid search in the local stack and prove it end to end ([a0a8dd1](https://github.com/sourav-dhar/ledgerlens-mcp/commit/a0a8dd1e58340af8a38b89c30f5f2c59b8ca655f))


### Bug Fixes

* **core-api:** let the full-text fallback match any word of a question ([e849f4a](https://github.com/sourav-dhar/ledgerlens-mcp/commit/e849f4ab73a350ec10c23e713ebe40c454742319))
* degrade a slow OpenAI promptly and keep documents searchable without it ([af505d3](https://github.com/sourav-dhar/ledgerlens-mcp/commit/af505d31d5793ee85a8207432d4c5806af2e1555))
* **ingest-worker:** bound memory on untrusted files and make the queue's recovery provable ([50aec62](https://github.com/sourav-dhar/ledgerlens-mcp/commit/50aec622daa32581129ee3d0d93497d014590847))
* **ingest-worker:** cap what a child sends back and keep each read inside the invocation ([3ec78d1](https://github.com/sourav-dhar/ledgerlens-mcp/commit/3ec78d1976f3b7b147f6e9fe6f00d2c640e0a1dc))
* **ingest-worker:** read untrusted files in a child process with memory and CPU limits ([10c139f](https://github.com/sourav-dhar/ledgerlens-mcp/commit/10c139f27b7c9bb33b703a723fecfcb13dc119d5))
* **ingest-worker:** refuse what cannot be stored and let ingests of one code take turns ([e8118db](https://github.com/sourav-dhar/ledgerlens-mcp/commit/e8118dbe6e5536a8e4f847afd29f183431ee423a))
* **kosha-embeddings:** never carry a transport error's text into a refusal ([e39e641](https://github.com/sourav-dhar/ledgerlens-mcp/commit/e39e6416eace4560244a1c504a12b98ecf41686f))
* return pending vectors within SQS's limits and only when they can succeed ([1c3ab28](https://github.com/sourav-dhar/ledgerlens-mcp/commit/1c3ab2859d3ea77a0d1a6ff7301fadf0ca2d2668))
* scan headings too, in linear time, and rescan what is stored ([cd33913](https://github.com/sourav-dhar/ledgerlens-mcp/commit/cd3391312ce944eae4ea982414dc00c680b04c87))
* scan the document record too, field by field, within bounded memory ([90bd7e2](https://github.com/sourav-dhar/ledgerlens-mcp/commit/90bd7e293429d787239a07ca01419f0060df13e0))
* score every golden question, and close the review's gaps ([90c96cf](https://github.com/sourav-dhar/ledgerlens-mcp/commit/90c96cfd5e72d126224cd977948ce6cdda2b5733))


### Documentation

* bring the stack logos back to the README ([68c8962](https://github.com/sourav-dhar/ledgerlens-mcp/commit/68c89628cfc8cf8c614319ae88ea34f03d87bee5))
* close P5 with its measured retrieval and the handoff to P6 ([6f47c2c](https://github.com/sourav-dhar/ledgerlens-mcp/commit/6f47c2c0e3c5211ecefa8208c90eb86bf7d56770))
* describe the corpus, ingestion's parsers and its database role in the LLDs and glossary ([600b21a](https://github.com/sourav-dhar/ledgerlens-mcp/commit/600b21a8fca7faffa4023f2383db0ffc9d8491f6))
* **glossary:** add Chunk, Section path, Ingestion and Working day ([e046e94](https://github.com/sourav-dhar/ledgerlens-mcp/commit/e046e943d2892324e2cf5033914a26e404c4bcc1))
* **kosha-corpus:** catalogue the 85 corpus documents and the rules for writing them ([d13a4da](https://github.com/sourav-dhar/ledgerlens-mcp/commit/d13a4da9a761bc0fab684213e0939b737ff12a44))
* **kosha-corpus:** correct what three independent reviews found in the corpus ([c2509f1](https://github.com/sourav-dhar/ledgerlens-mcp/commit/c2509f162bef6270d5ff831f2e88ac43f5a0fd06))
* **kosha-corpus:** write the 85 source documents and draft the golden questions ([5cb413a](https://github.com/sourav-dhar/ledgerlens-mcp/commit/5cb413a0f6683d285ec7a8a55292fb76e02d24db))
* let GitHub render the stack badges ([e450bcd](https://github.com/sourav-dhar/ledgerlens-mcp/commit/e450bcd6f66d902db328be2abef56e1f3ecd256d))
* record the regulatory research behind the P5 corpus ([da3381a](https://github.com/sourav-dhar/ledgerlens-mcp/commit/da3381ae421bced35ac22e9241a857897791b34f))
* show v0.5.0 in the masthead and say P4 is released ([e416678](https://github.com/sourav-dhar/ledgerlens-mcp/commit/e416678cfd31e790458802c12fe5edf0488bc30a))


### Build System

* bump the packages P5 added with every release ([0bd1dea](https://github.com/sourav-dhar/ledgerlens-mcp/commit/0bd1dea1f44e3b2daf6fee70227d1eaf4c37f580))

## [0.5.0](https://github.com/sourav-dhar/ledgerlens-mcp/compare/v0.4.0...v0.5.0) (2026-12-05)


### Features

* **core-api:** refuse a request whose deadline has passed ([271394b](https://github.com/sourav-dhar/ledgerlens-mcp/commit/271394b9ae5cd3edcfb3e7110c01e828ec39ce83))
* **core-api:** shorten the statement timeout to the request deadline ([fcd4065](https://github.com/sourav-dhar/ledgerlens-mcp/commit/fcd4065d283ee5090abc5c2b7f3395ce1f986235))
* **kosha-resilience:** add retry with full jitter and a budget ([a830c8a](https://github.com/sourav-dhar/ledgerlens-mcp/commit/a830c8a72b5884b572c137a0563a2060ab5d6b1f))
* **kosha-resilience:** add the bulkhead ([4844974](https://github.com/sourav-dhar/ledgerlens-mcp/commit/4844974406a80275cd058bb30ff8efa322a754a4))
* **kosha-resilience:** add the circuit breaker ([ea47c1b](https://github.com/sourav-dhar/ledgerlens-mcp/commit/ea47c1b9b363154f655931ae5dec03c5156d279a))
* **kosha-resilience:** add the deadline ([b10a4fb](https://github.com/sourav-dhar/ledgerlens-mcp/commit/b10a4fb6908f7cc6b080573893a5a2a694670424))
* **kosha-resilience:** add the package and a hand-moved test clock ([6f64994](https://github.com/sourav-dhar/ledgerlens-mcp/commit/6f6499418418d2bb4a6aeef9db62e0baeeea48f1))
* **kosha-resilience:** compose the layers into a policy ([d72661d](https://github.com/sourav-dhar/ledgerlens-mcp/commit/d72661d12239ad241b42b1f2ff760fd9c01ee8b4))
* **kosha-resilience:** say how long until a breaker lets a call through ([e4fe0ad](https://github.com/sourav-dhar/ledgerlens-mcp/commit/e4fe0addc9e07313f9fe12f3775671258eeed3a1))
* **mcp-gateway:** add screen_entity, deferred when the vendor cannot be asked ([66cb5b9](https://github.com/sourav-dhar/ledgerlens-mcp/commit/66cb5b993e370ad344241174639d6607402d6e57))
* **mcp-gateway:** add the screening vendor client with its own policy and quota ([8acda00](https://github.com/sourav-dhar/ledgerlens-mcp/commit/8acda00a9675236cbe5bbfd481d45c890670008f))
* **mcp-gateway:** give every tool call a budget and tell core-api when it ends ([ae757e4](https://github.com/sourav-dhar/ledgerlens-mcp/commit/ae757e40fa79d6b0a11e10d80a1c0041f8b51ee3))
* **mcp-gateway:** honour signed chaos headers from operator clients ([5877e73](https://github.com/sourav-dhar/ledgerlens-mcp/commit/5877e734c9ed371d77ce203613a660dcc5d2d1ae))
* **mcp-gateway:** let an operator force core-api's breaker open fleet-wide ([47d08b1](https://github.com/sourav-dhar/ledgerlens-mcp/commit/47d08b19f141b5a31fe2dbd2d15055d8940e72cc))
* **mcp-gateway:** report real dependency state in get_service_health ([b2d518c](https://github.com/sourav-dhar/ledgerlens-mcp/commit/b2d518c2b3dba08dffc960ac435a98b13b396cc5))
* **mcp-gateway:** retry a 429 after the wait core-api asked for ([a4aa250](https://github.com/sourav-dhar/ledgerlens-mcp/commit/a4aa25017e1632a92c12e9e89382749806206cf2))
* **mcp-gateway:** run core-api calls through the resilience policy ([151896d](https://github.com/sourav-dhar/ledgerlens-mcp/commit/151896d820be48c4dc2bb11e34b2ca38dee85c28))
* **screening-sim:** screen names against synthetic lists, with chaos knobs ([c4018c9](https://github.com/sourav-dhar/ledgerlens-mcp/commit/c4018c91f35270e334afd6b0bbec2f3e5e60614e))


### Bug Fixes

* a timeout the caller's budget set is no outcome of the dependency ([eb053fd](https://github.com/sourav-dhar/ledgerlens-mcp/commit/eb053fdf3e9c978f47c3324bc77cdb0c5e689d49))
* **core-api:** count the wait for a connection against the request deadline ([8aedfd0](https://github.com/sourav-dhar/ledgerlens-mcp/commit/8aedfd022293455d88b7d67d7568dc760e8ad417))
* **core-api:** refuse a deadline only when nothing is left after the margin ([bdafee7](https://github.com/sourav-dhar/ledgerlens-mcp/commit/bdafee75fe11db096425f81b5b021a62e27cfbc0))
* keep the evidence a budget-limited retry would have erased ([ab1f03c](https://github.com/sourav-dhar/ledgerlens-mcp/commit/ab1f03c0d8aef5352f4e35b0904c52724f608242))
* **kosha-resilience:** a cancelled probe gives its slot back too ([2915e1d](https://github.com/sourav-dhar/ledgerlens-mcp/commit/2915e1d759a640e46d6b3be1c2f0117537117be3))
* **kosha-resilience:** a spent budget is no outcome of the dependency ([3f71961](https://github.com/sourav-dhar/ledgerlens-mcp/commit/3f71961c616875995a2ddf13672f2ffc9e4cdb67))
* **mcp-gateway:** bound what the screening vendor sends and how it fails ([fd632ba](https://github.com/sourav-dhar/ledgerlens-mcp/commit/fd632bac4c1672e43b80fc01d8676d5858ccf4bd))
* **mcp-gateway:** check the floor again for every attempt, and say what it does not cover ([3f7754c](https://github.com/sourav-dhar/ledgerlens-mcp/commit/3f7754c76d563c3f7dc0f2ee3196ac2a56f60884))
* **mcp-gateway:** harden the chaos stage after security review ([543363b](https://github.com/sourav-dhar/ledgerlens-mcp/commit/543363b92d604f7e4611219ba561f806aac516c0))
* **mcp-gateway:** keep rejected secrets out of the startup error ([6c44879](https://github.com/sourav-dhar/ledgerlens-mcp/commit/6c448799f03384181dfcf0676a662949fc22fd2c))
* **mcp-gateway:** keep vendor text out of the logs and round the circuit wait ([fb2d498](https://github.com/sourav-dhar/ledgerlens-mcp/commit/fb2d4986a0be237b1ccf35dbf76f548395ab958a))
* **mcp-gateway:** never start an attempt core-api is bound to refuse ([0d45e07](https://github.com/sourav-dhar/ledgerlens-mcp/commit/0d45e07ac3d7597cb33ffe5ae191d24bba320bae))
* **screening-sim:** end a hang when the client disconnects ([5ee5be7](https://github.com/sourav-dhar/ledgerlens-mcp/commit/5ee5be772d93662f9e4444e246c061b8fd87e780))
* **screening-sim:** make the OpenAPI contract truthful ([d73cc5c](https://github.com/sourav-dhar/ledgerlens-mcp/commit/d73cc5cf87df46cf68b8c8202d11b6293dc4dd91))
* **screening-sim:** refuse to mount the chaos admin on Lambda ([50f78e6](https://github.com/sourav-dhar/ledgerlens-mcp/commit/50f78e64030364bced2f253c6c05cc56b5dc939e))
* **screening-sim:** stable names, a 400 for no-letters names, bounded latency ([053d1bf](https://github.com/sourav-dhar/ledgerlens-mcp/commit/053d1bf1246daaa2ee3e7e2587801ed7a65a4feb))


### Documentation

* add the screening-sim LLD ([4c17aac](https://github.com/sourav-dhar/ledgerlens-mcp/commit/4c17aac7c58f0f7e386aaa0d13201d8e27e80be6))
* add the worktree-first rule and the chaos operator term ([5633380](https://github.com/sourav-dhar/ledgerlens-mcp/commit/56333800ffe023cd4ce67c9d837a59601a37f291))
* bring the Excalidraw diagrams up to what P4 built ([9116348](https://github.com/sourav-dhar/ledgerlens-mcp/commit/91163489eabda6e27d56e11661cff3ece74993ac))
* close P4 ([e4c49b5](https://github.com/sourav-dhar/ledgerlens-mcp/commit/e4c49b511afa919fcd7ef0bbeaeb1d730c872dd0))
* correct the screening-sim LLD and enable its chaos admin in compose ([8851276](https://github.com/sourav-dhar/ledgerlens-mcp/commit/885127621e322aca9c81c9a4755d6d90a05b9df0))
* describe how core-api honours the request deadline ([afc4f1d](https://github.com/sourav-dhar/ledgerlens-mcp/commit/afc4f1d5a0ad8347c96b71765d2f8bc8c47348cd))
* describe screen_entity's contract and the vendor's outbound quota ([f4781c9](https://github.com/sourav-dhar/ledgerlens-mcp/commit/f4781c90a53b148fda3ef580d05b0b10ee8345ee))
* document the chaos stage, its operator allow-list and the lost fault ([23b1808](https://github.com/sourav-dhar/ledgerlens-mcp/commit/23b1808ea5d5986257f0ab984bdc074fa0d776f0))
* fix what the accuracy review found stale or overstated in the P4 close ([006040b](https://github.com/sourav-dhar/ledgerlens-mcp/commit/006040ba04967a8c7fbb3c471a836209106dc554))
* generate the README's animated diagrams from the repository ([cd1cc00](https://github.com/sourav-dhar/ledgerlens-mcp/commit/cd1cc0049d23b61c265b74785a99bd69610c6543))
* hand over to P4 and record the lessons from the README and end-to-end work ([025d07b](https://github.com/sourav-dhar/ledgerlens-mcp/commit/025d07bcfeced4b206dff41308eecb6201eec97a))
* keep the quick-start comments inside the code block ([dca1028](https://github.com/sourav-dhar/ledgerlens-mcp/commit/dca1028ec5c07b5b6e046fcb99b087bbbdf5c05f))
* keep the README current at the close of every feature ([273091b](https://github.com/sourav-dhar/ledgerlens-mcp/commit/273091bdb12cdb62682783f992bf0d1f902973a1))
* list the chaos settings and the empty-key trap, note how the client is named ([47051e2](https://github.com/sourav-dhar/ledgerlens-mcp/commit/47051e27dcbaa6bd64dc54d5913e53d9d998b4b1))
* point the handoff and the protocol at the new figures ([bfd5ebf](https://github.com/sourav-dhar/ledgerlens-mcp/commit/bfd5ebf2303179c7b2e08f614ed66a99b60ba7f7))
* record the gateway wiring and move the worker rows out of P4 ([faa72d6](https://github.com/sourav-dhar/ledgerlens-mcp/commit/faa72d68b9b21a06b8e30c65fc0e515b5c3a679d))
* record the resilience package's decisions and hand over to the gateway wiring ([b6ee220](https://github.com/sourav-dhar/ledgerlens-mcp/commit/b6ee220de3b36d83f7d22af19cfc0d2cbe7b84c4))
* redraw the README's figures in a quiet editorial style, light and dark ([56e9481](https://github.com/sourav-dhar/ledgerlens-mcp/commit/56e948197e1fd35e800036ec6dc9c0b267619744))
* rewrite the README as a showcase of everything built so far ([81f7a3d](https://github.com/sourav-dhar/ledgerlens-mcp/commit/81f7a3d9561669c6682a7973716a32b241db0706))
* rewrite the README in an editorial register ([178de44](https://github.com/sourav-dhar/ledgerlens-mcp/commit/178de44217e7218917104a2f9070fb41bc393751))
* state the chaos stage's blast radius, operator identity and header binding ([0496ebc](https://github.com/sourav-dhar/ledgerlens-mcp/commit/0496ebcdb3af05c024f8ad69bc416391f7a2d324))
* state the two-hop deadline budget once, with numbers ([228e4f3](https://github.com/sourav-dhar/ledgerlens-mcp/commit/228e4f3289a484d99566ce5eac6baef2b5c868e3))

## [0.4.0](https://github.com/sourav-dhar/ledgerlens-mcp/compare/v0.3.0...v0.4.0) (2026-12-05)


### Features

* **core-api:** list a Customer's Accounts ([e39f806](https://github.com/sourav-dhar/ledgerlens-mcp/commit/e39f8060f2053cae9b8a977ffd26c54c6c77f541))
* **mcp-gateway:** accept a plain-http JWKS only behind an explicit local-only switch ([701b71b](https://github.com/sourav-dhar/ledgerlens-mcp/commit/701b71b69004e60accd148820350b539f2779970))
* **mcp-gateway:** flag a call as pii_unmasked whenever it shows personal data masking would hide ([f9d4746](https://github.com/sourav-dhar/ledgerlens-mcp/commit/f9d4746407db63b33f2c6188ff447c949c021d61))
* **mcp-gateway:** list a Customer's Accounts, and say the flag means what it says ([ff26bcb](https://github.com/sourav-dhar/ledgerlens-mcp/commit/ff26bcbd811fb93e852d2af9cd96c4f01108e561))
* **mcp-gateway:** offer three investigation prompts, held to the data-free, real-tools rule ([fd0f9e6](https://github.com/sourav-dhar/ledgerlens-mcp/commit/fd0f9e6d20acfe2465508ff8e38a054ff85b8e1b))
* **mcp-gateway:** record every tool call in the audit log ([fb9e67e](https://github.com/sourav-dhar/ledgerlens-mcp/commit/fb9e67e7691a04f7e85dd4b4cf91e47162ba0ded))
* **mcp-gateway:** serve a Customer as a resource behind the same gates as the tool ([6a94038](https://github.com/sourav-dhar/ledgerlens-mcp/commit/6a94038bc9541a1dd4d1baa27f34255b623312a6))
* **mcp-gateway:** serve a knowledge-base Document as a resource under the Role's ceiling ([6034a46](https://github.com/sourav-dhar/ledgerlens-mcp/commit/6034a462ed9e310db0ece5b26db53e9aa2e5e0e2))
* **mcp-gateway:** shed requests an instance has no room for before authenticating them ([f86e558](https://github.com/sourav-dhar/ledgerlens-mcp/commit/f86e55831a8acd6da3c539028be38115512412fd))


### Bug Fixes

* **compose:** create the rate-limit table in the region the gateway uses ([a8ba389](https://github.com/sourav-dhar/ledgerlens-mcp/commit/a8ba389c3846c81405d709e4c215aff0a42f4bbb))


### Documentation

* close P3 and hand over to the resilience toolkit ([879d3f1](https://github.com/sourav-dhar/ledgerlens-mcp/commit/879d3f1960402c6846321e0631c23956a2487b6d))
* describe load shedding as built and hand over to resources and prompts ([89496ec](https://github.com/sourav-dhar/ledgerlens-mcp/commit/89496ec9eeaa8b934a7c8415e2b84d53e06312a7))
* describe resources and prompts as built and hand over to the exit run ([199a6b2](https://github.com/sourav-dhar/ledgerlens-mcp/commit/199a6b2c7252d4a5bfef0ee102efeeefca4fb732))
* describe the audit as built and hand over to load shedding ([48fddd4](https://github.com/sourav-dhar/ledgerlens-mcp/commit/48fddd4fb2841d505ee216ad0b38ac0b1a7505fe))
* **plans:** record the list_accounts tool as plan v1.2 and close the two open questions ([2604411](https://github.com/sourav-dhar/ledgerlens-mcp/commit/2604411d2b3548526e012fcb8ae86c015f979f95))
* record three lessons from listing accounts and widening the PII flag ([76afc32](https://github.com/sourav-dhar/ledgerlens-mcp/commit/76afc32007ae9a2f268347ba98b35881927878b0))


### Build System

* **deps:** bump the python-minor-and-patch group across 1 directory with 8 updates ([5193457](https://github.com/sourav-dhar/ledgerlens-mcp/commit/519345715e38e8ec2dd7842e1ea72af9919f5483))


### Continuous Integration

* **deps:** bump github/codeql-action/upload-sarif ([f5ee64b](https://github.com/sourav-dhar/ledgerlens-mcp/commit/f5ee64bfd6540f9cf94539145600c8736772d3fd))
* run the end-to-end suite against the compose stack on every change ([f76153a](https://github.com/sourav-dhar/ledgerlens-mcp/commit/f76153a6e8e6cda91f2b804835f192cd453f3c88))

## [0.3.0](https://github.com/sourav-dhar/ledgerlens-mcp/compare/v0.2.0...v0.3.0) (2026-12-05)


### Features

* **core-api:** accept only requests the gateway signed ([cf39d05](https://github.com/sourav-dhar/ledgerlens-mcp/commit/cf39d05447f9612978b6a60f10c7911f36463e98))
* **core-api:** add Alembic migrations and the foundation revision ([b6a417e](https://github.com/sourav-dhar/ledgerlens-mcp/commit/b6a417eb1ec3da1c3c6b77d780d48e3fca1ad8a5))
* **core-api:** add KYC, risk and operations tables ([3d9a18e](https://github.com/sourav-dhar/ledgerlens-mcp/commit/3d9a18ef108ac414afcf7744ac67490a34696e89))
* **core-api:** add the knowledge base behind row-level security ([24ff28d](https://github.com/sourav-dhar/ledgerlens-mcp/commit/24ff28d38a9616c612ff5676cfa63bcde883490e))
* **core-api:** create core banking and ledger tables ([8c85e5f](https://github.com/sourav-dhar/ledgerlens-mcp/commit/8c85e5fefa297e51739dfbce4430dc7d832c0162))
* **core-api:** enforce balanced, append-only ledger entries ([6de48ac](https://github.com/sourav-dhar/ledgerlens-mcp/commit/6de48ac068a6947dd463d0a966ac4e37d05f0b72))
* **core-api:** enforce status lifecycles in the database ([66b3d4e](https://github.com/sourav-dhar/ledgerlens-mcp/commit/66b3d4e501adee5c45550dcadcbf551654a55089))
* **core-api:** list AML alerts and total spending by month ([e4de23c](https://github.com/sourav-dhar/ledgerlens-mcp/commit/e4de23cb247bbcc4f00270c9e26b5ade7b8fe4a8))
* **core-api:** make the audit write idempotent and mark replays ([c687351](https://github.com/sourav-dhar/ledgerlens-mcp/commit/c68735141e049babdf225d7c62baa848c01322a2))
* **core-api:** raise disputes and flag Transactions idempotently ([accbd3a](https://github.com/sourav-dhar/ledgerlens-mcp/commit/accbd3a3d7d8c217fc2f9e9ca8dbbbbe0802fed7))
* **core-api:** read a Customer's KYC status and document metadata ([a25cb09](https://github.com/sourav-dhar/ledgerlens-mcp/commit/a25cb097d9d8da64682ccf932c02c5089085acb1))
* **core-api:** read Accounts and page through their Transactions ([9b1a553](https://github.com/sourav-dhar/ledgerlens-mcp/commit/9b1a553af24533c09895bc2619175974f155d380))
* **core-api:** reconcile cached balances against the ledger ([f9f6638](https://github.com/sourav-dhar/ledgerlens-mcp/commit/f9f66386907a225472fd37a963205b258067ec44))
* **core-api:** record processed events so consumers apply each one once ([e0c2c39](https://github.com/sourav-dhar/ledgerlens-mcp/commit/e0c2c390b3688e0b90d7e471d866b0af74df38f9))
* **core-api:** run units of work as kosha_app with the caller's context ([1d3a0cf](https://github.com/sourav-dhar/ledgerlens-mcp/commit/1d3a0cf27339730f39981374beddebd5e4b52bb1))
* **core-api:** search Customers and read their profiles ([4ec17d8](https://github.com/sourav-dhar/ledgerlens-mcp/commit/4ec17d88c7b2c062f2f0db82679baa8f6cc5b2df))
* **core-api:** search the knowledge base and record tool calls ([56575b2](https://github.com/sourav-dhar/ledgerlens-mcp/commit/56575b288061083c8fe304803347753fc339fbf6))
* **core-api:** unmask a PAN for kyc:pii and audit it in the same transaction ([5cc2dc8](https://github.com/sourav-dhar/ledgerlens-mcp/commit/5cc2dc842dc8b1b197ddbf097bd70b45de0cb2c6))
* **kosha-datagen:** generate Accounts, cards, VPAs, Beneficiaries and KYC ([7ac755c](https://github.com/sourav-dhar/ledgerlens-mcp/commit/7ac755ce4e0542a6e0802de8eeb7e2adfc04e6cb))
* **kosha-datagen:** generate Customers, Addresses and Merchants ([e9bb136](https://github.com/sourav-dhar/ledgerlens-mcp/commit/e9bb136e1b854d5948a661ddcdf22df3b2b6801a))
* **kosha-datagen:** generate Transactions and a balanced ledger ([b707eab](https://github.com/sourav-dhar/ledgerlens-mcp/commit/b707eab153602bb4a8454295fbcfcb656ebadbc2))
* **kosha-datagen:** load, reconcile and seed with poe seed ([7718eeb](https://github.com/sourav-dhar/ledgerlens-mcp/commit/7718eeb99b18a4ddf5538c4fb518c548fc9dc645))
* **kosha-datagen:** raise AML alerts, disputes and reviews ([63d29e5](https://github.com/sourav-dhar/ledgerlens-mcp/commit/63d29e55f96e47edcd38321ef3c13b48c1594c96))
* **kosha-datagen:** seal synthetic PANs so the local stack can open them ([c13f46f](https://github.com/sourav-dhar/ledgerlens-mcp/commit/c13f46f3c143e0bedbea68f8870dc5e853537e41))
* **kosha-domain:** add prefixed ULID identifiers ([473fad4](https://github.com/sourav-dhar/ledgerlens-mcp/commit/473fad45a3c5a9d29035e825c8f3825ea249886a))
* **kosha-domain:** add status lifecycles checked against the LLD ([a691400](https://github.com/sourav-dhar/ledgerlens-mcp/commit/a691400078ca6baf1009f69b77873029caa2186b))
* **kosha-domain:** add the closed vocabularies the schema stores ([7c6084b](https://github.com/sourav-dhar/ledgerlens-mcp/commit/7c6084b47d2d0e09c86f723b8d50022d0693e23d))
* **kosha-domain:** add the Paise money type with Indian digit grouping ([5609b71](https://github.com/sourav-dhar/ledgerlens-mcp/commit/5609b71fd8c4d2994f1e35e6d9ed7ead0db2ee3b))
* **kosha-domain:** resolve pincodes to states and carry GST state codes ([d5760a0](https://github.com/sourav-dhar/ledgerlens-mcp/commit/d5760a0a67d939c3013f4aee2653dec028a6fd25))
* **kosha-domain:** seal PANs with envelope encryption behind a keyring ([805aacc](https://github.com/sourav-dhar/ledgerlens-mcp/commit/805aacc8d30959b90b4345357a442ac660b48f91))
* **kosha-domain:** share the dispute rules between generator and API ([f351602](https://github.com/sourav-dhar/ledgerlens-mcp/commit/f35160279d23a1a8a2088e1d401ba95309294dc5))
* **kosha-domain:** sign and verify internal requests ([0d09799](https://github.com/sourav-dhar/ledgerlens-mcp/commit/0d09799e824f11eac7e9b818a0267311b1472492))
* **kosha-domain:** validate PAN, IFSC, VPA, RRN, UTR, GSTIN and mobile ([bcf667f](https://github.com/sourav-dhar/ledgerlens-mcp/commit/bcf667f059c2db0caf206d019bf715b49928de2e))
* **mcp-gateway:** answer 429 before dispatch when a verified caller is over its limit ([3188bb5](https://github.com/sourav-dhar/ledgerlens-mcp/commit/3188bb5cb51328f76e4316baa00ea4c83409f8ba))
* **mcp-gateway:** authorize every tool call by Role and scope ([12b3721](https://github.com/sourav-dhar/ledgerlens-mcp/commit/12b37219c22f60c8167e254482481dc7b6044c8d))
* **mcp-gateway:** limit calls with per-principal and per-client token buckets ([13ba56e](https://github.com/sourav-dhar/ledgerlens-mcp/commit/13ba56e41c07cef2489cdffb07fca4a589981515))
* **mcp-gateway:** mask own VPAs and withhold device detail ([86a0f67](https://github.com/sourav-dhar/ledgerlens-mcp/commit/86a0f67cfa54061bc0047d6f44aa4defcb8c1166))
* **mcp-gateway:** mask personal data per scope, declared on the field ([3b2dc53](https://github.com/sourav-dhar/ledgerlens-mcp/commit/3b2dc535e10188674950b7bf3df196d0dac43fd1))
* **mcp-gateway:** raise disputes and flag Transactions once the user agrees ([cbb9d41](https://github.com/sourav-dhar/ledgerlens-mcp/commit/cbb9d410de06d8dad8a09762b185095e44350544))
* **mcp-gateway:** read KYC status and documents; reveal a PAN on request ([c921c75](https://github.com/sourav-dhar/ledgerlens-mcp/commit/c921c75ad0a4000a74bd26eec8468cc6bfd7d5ea))
* **mcp-gateway:** resolve the principal, its Role and scopes ([90aabaa](https://github.com/sourav-dhar/ledgerlens-mcp/commit/90aabaa9aae57126bccf9a127ef39404d529be4f))
* **mcp-gateway:** return tool failures as structured error results ([f7348ed](https://github.com/sourav-dhar/ledgerlens-mcp/commit/f7348ed2dfeac30627c14293151ebd1e30550db6))
* **mcp-gateway:** search Customers and read their profiles ([165e038](https://github.com/sourav-dhar/ledgerlens-mcp/commit/165e0385c2f63c7919d73a6794074299813cd85c))
* **mcp-gateway:** search the knowledge base and read Documents ([14ed71a](https://github.com/sourav-dhar/ledgerlens-mcp/commit/14ed71ace0c6be998dea7e1126fe3e16a401fdea))
* **mcp-gateway:** serve accounts, transactions and spending insights ([70310f3](https://github.com/sourav-dhar/ledgerlens-mcp/commit/70310f3eaa9e0004819775b235db6fbf3088d1ba))
* **mcp-gateway:** serve the AML alert queue and alert evidence ([b283b1f](https://github.com/sourav-dhar/ledgerlens-mcp/commit/b283b1ff0ee28c37af2a72c12cc5ec6cac3be771))
* **mcp-gateway:** share rate-limit buckets between instances in DynamoDB ([0188abd](https://github.com/sourav-dhar/ledgerlens-mcp/commit/0188abde4019cbf9a826e9333c8b685841ac60ca))
* **mcp-gateway:** sign pagination cursors to their query and subject ([df1c7d7](https://github.com/sourav-dhar/ledgerlens-mcp/commit/df1c7d77e9918a4f5a0be020fd0e157baf2496bd))
* **mcp-gateway:** sign, map and retry calls to core-api ([ba35163](https://github.com/sourav-dhar/ledgerlens-mcp/commit/ba35163d5dd91906a1d774709178f8c4efdd43a4))
* **mcp-gateway:** verify bearer tokens and challenge callers without one ([bf60fb7](https://github.com/sourav-dhar/ledgerlens-mcp/commit/bf60fb7815695d592b114819948b156b87f96c6f))


### Bug Fixes

* **docker:** rebuild the security-patch layer daily despite the cache ([fc950f2](https://github.com/sourav-dhar/ledgerlens-mcp/commit/fc950f2593ebbbf17cebac71e37da733fecbd536))


### Performance

* **kosha-domain:** encode ULIDs five bits at a time ([9a93db4](https://github.com/sourav-dhar/ledgerlens-mcp/commit/9a93db4641260a29faec5673da836b9d03247564))
* **kosha-domain:** encode ULIDs with the C base32 encoder ([05888c1](https://github.com/sourav-dhar/ledgerlens-mcp/commit/05888c18972bedbe853efded138c3be932ef5a68))


### Refactoring

* **core-api:** share the Postgres test container across packages ([30aa4ee](https://github.com/sourav-dhar/ledgerlens-mcp/commit/30aa4eecbee63cc90d25b20a789d91a48b085923))


### Documentation

* add HANDOFF.md and MEMORY.md for phase-per-session work ([6e8bd85](https://github.com/sourav-dhar/ledgerlens-mcp/commit/6e8bd85213da5dc3858c32f1b5487b645b841c79))
* **adr:** confirm writes by elicitation in either protocol era ([eae2bdd](https://github.com/sourav-dhar/ledgerlens-mcp/commit/eae2bddc28144c5911631ee9ace05fc3cab6bd54))
* **adr:** give every principal one Role and cap its scopes by it ([b0d8628](https://github.com/sourav-dhar/ledgerlens-mcp/commit/b0d8628f67f67c26208945426cedf1956c2dae16))
* **adr:** record opening balances and design the data generator ([96b6cd5](https://github.com/sourav-dhar/ledgerlens-mcp/commit/96b6cd5ff97d34af84c6291ed243910d25ee6eac))
* **adr:** reference partitioned transactions with composite keys ([6ee3881](https://github.com/sourav-dhar/ledgerlens-mcp/commit/6ee3881519595487ce9fd65fc667edce2a507a98))
* **adr:** verify tokens with FastMCP's JWT verifier plus a token_use check ([b4c9f0f](https://github.com/sourav-dhar/ledgerlens-mcp/commit/b4c9f0f7db8aab4969c1322f9acc9ef0014f1cc3))
* **architecture:** authenticate before the per-client rate limit ([f48222b](https://github.com/sourav-dhar/ledgerlens-mcp/commit/f48222b152956aedaa788293f75c0fdae5ad662b))
* close P2 and hand off to the MCP gateway ([129e2b9](https://github.com/sourav-dhar/ledgerlens-mcp/commit/129e2b946c949973a32aad2b62a7b4dfbc37120b))
* **core-api:** map the failure matrix to where core-api tests it ([9839239](https://github.com/sourav-dhar/ledgerlens-mcp/commit/983923913333fdf516bd39cd6d6b05a460177398))
* describe rate limiting as built and hand over to load shedding ([c8a63e7](https://github.com/sourav-dhar/ledgerlens-mcp/commit/c8a63e72e80b02f4d0e9d850ba1186465d5c1d0d))
* **diagrams:** fix layout defects and inaccurate labels ([0ea14a4](https://github.com/sourav-dhar/ledgerlens-mcp/commit/0ea14a4ac2be25d907bf9caf593313a70aced089))
* drop the done ruleset action from the handoff ([0113dd0](https://github.com/sourav-dhar/ledgerlens-mcp/commit/0113dd0c6c6a3da973bde3d2396a4f71febf96d3))
* fold plan v1.1 into the P3 handoff ([1295163](https://github.com/sourav-dhar/ledgerlens-mcp/commit/129516326a885fa3293f433922b2a44c54786a1e))
* hand off P1a and record the P1b decisions ([90ca166](https://github.com/sourav-dhar/ledgerlens-mcp/commit/90ca166fa5e037a01e7f34f8dc6d6462716d3fd7))
* hand off P1b and brief P1c ([fc67e05](https://github.com/sourav-dhar/ledgerlens-mcp/commit/fc67e0559761d1832d76817078341805f39808e6))
* hand off P1c with the full-volume seed still to verify ([094e96b](https://github.com/sourav-dhar/ledgerlens-mcp/commit/094e96b024348943b1820019a76a43817a22741a))
* hand off P2 after the customer, account and auth slices ([7c914e5](https://github.com/sourav-dhar/ledgerlens-mcp/commit/7c914e5b117eaddb5e1bb97c1be2fc5530e875b6))
* hand P3 over after the gateway foundation ([1272c8a](https://github.com/sourav-dhar/ledgerlens-mcp/commit/1272c8a99cf1cdb6075abed90547749f4df2285e))
* hand P3 over after the PII guard and HTTP authentication ([b670eb9](https://github.com/sourav-dhar/ledgerlens-mcp/commit/b670eb9d0ca71ca1640a92bacba531e186fad2cb))
* name the payments PR in the handoff ([1244d90](https://github.com/sourav-dhar/ledgerlens-mcp/commit/1244d90d5b836be4c158a220873014258c05c18a))
* note that shared-data collisions need the whole integration suite ([d186664](https://github.com/sourav-dhar/ledgerlens-mcp/commit/d186664b2315bf480bc39e1c475af31c772acf30))
* **plans:** harden the system design before the gateway (v1.1) ([ee1110e](https://github.com/sourav-dhar/ledgerlens-mcp/commit/ee1110e1aae22c7311169d7a83001192de749625))
* point the handoff at the seed run now that P1c is merged ([404a456](https://github.com/sourav-dhar/ledgerlens-mcp/commit/404a4565b9100d93e77dffe8cb5a263104b22674))
* record real-data tests, KYC tools and the PAN reveal decision ([cb3500d](https://github.com/sourav-dhar/ledgerlens-mcp/commit/cb3500d4852453d632cdd6f1e94b148812725a92))
* record the AML-alert tools and hand off to the knowledge tools ([b183c5d](https://github.com/sourav-dhar/ledgerlens-mcp/commit/b183c5d3ed4bf8dd88ae12e27055523cf73842f1))
* record the knowledge tools and hand off to the write tools ([525c83d](https://github.com/sourav-dhar/ledgerlens-mcp/commit/525c83d8b5182a89a873574b036914416ebe38be))
* record the payments tools and the new masking rules ([b52b698](https://github.com/sourav-dhar/ledgerlens-mcp/commit/b52b6987852a2e75b25654fe045631e852e46647))
* record the verified full seed ([57eb90d](https://github.com/sourav-dhar/ledgerlens-mcp/commit/57eb90db01543da31419df0655544165081aacf9))
* record the write tools and hand off to authentication ([ffdb275](https://github.com/sourav-dhar/ledgerlens-mcp/commit/ffdb2758638661bcce7c169a962f20cba5e64e5c))
* refresh the P2 handoff after KYC, writes, AML and insights ([4fd2eea](https://github.com/sourav-dhar/ledgerlens-mcp/commit/4fd2eea65226b14a9a9bf94341094c263e6085e1))
* rewrite README for the completed P0 foundation ([06db279](https://github.com/sourav-dhar/ledgerlens-mcp/commit/06db279dbb66e229233cff5cf10d939a2e9df858))


### Build System

* **compose:** bump pgvector/pgvector ([43a67ec](https://github.com/sourav-dhar/ledgerlens-mcp/commit/43a67ec69b2e94dcffac1cdc9d42ef77c2cbd3a7))
* **core-api:** depend on kosha-domain, Alembic and psycopg ([cd069db](https://github.com/sourav-dhar/ledgerlens-mcp/commit/cd069db3fafe12f4a213b5a3684fca5e7ccda4a6))
* **deps:** bump the python-minor-and-patch group across 1 directory with 5 updates ([85ced3b](https://github.com/sourav-dhar/ledgerlens-mcp/commit/85ced3b3365dc5f4af7b9027d9a9b132464de496))
* **docker:** copy shared packages into service images ([9b2376e](https://github.com/sourav-dhar/ledgerlens-mcp/commit/9b2376e52cebea91a960bc77fc9d5d10244c8b39))
* **kosha-domain:** add the shared domain package to the workspace ([3ce7f5c](https://github.com/sourav-dhar/ledgerlens-mcp/commit/3ce7f5c9c255667a1985cd415cd95e8877feb923))


### Continuous Integration

* **deps:** bump the actions group across 1 directory with 2 updates ([4934ed9](https://github.com/sourav-dhar/ledgerlens-mcp/commit/4934ed9c44a0d12f284e6c2192e28c468125c0bb))
* enforce coverage over unit and integration tests together ([a705c0a](https://github.com/sourav-dhar/ledgerlens-mcp/commit/a705c0ac39be67a102dc72db379e2ab633ff92da))
* parse every Mermaid diagram in the docs build ([f2dceb4](https://github.com/sourav-dhar/ledgerlens-mcp/commit/f2dceb46c800a7e92184b475b327edcafabec448))
* run the integration suite against Postgres ([f4b7856](https://github.com/sourav-dhar/ledgerlens-mcp/commit/f4b78568be82e51470825bab94ffa965fd1cf2ff))
* smoke-test that the gateway image challenges anonymous callers once identity is configured ([8320c11](https://github.com/sourav-dhar/ledgerlens-mcp/commit/8320c11ca5d9782ddc01056cccd16fd2595381df))
* smoke-test that the gateway image fails closed without identity ([f789065](https://github.com/sourav-dhar/ledgerlens-mcp/commit/f789065e71f7672debf56b4be0c52d23fbc68016))

## [0.2.0](https://github.com/sourav-dhar/ledgerlens-mcp/compare/v0.1.0...v0.2.0) (2026-11-12)


### Features

* **core-api:** add FastAPI walking skeleton with health probes ([85e178b](https://github.com/sourav-dhar/ledgerlens-mcp/commit/85e178b9482b48407e1406a8a287ebd4529d885c))
* **mcp-gateway:** add FastMCP server with stateless Streamable HTTP ([a69b495](https://github.com/sourav-dhar/ledgerlens-mcp/commit/a69b495c7305f6a7cd1c14b7e4e2e76f502706b7))
* **screening-sim:** add sanctions screening vendor simulator skeleton ([c1a2e39](https://github.com/sourav-dhar/ledgerlens-mcp/commit/c1a2e39ff5e137c2b5c0b90c9fdc3cdf881d8bf7))


### Bug Fixes

* **docker:** apply Debian security updates to the runtime image ([ebb7ed4](https://github.com/sourav-dhar/ledgerlens-mcp/commit/ebb7ed4229aee946c233295176d815f179029808))


### Documentation

* add AGENTS.md pointing to CLAUDE.md ([90c1464](https://github.com/sourav-dhar/ledgerlens-mcp/commit/90c1464b33249c422cf0e630363ff175612c5eae))
* add CLAUDE.md agent guide ([b109e9e](https://github.com/sourav-dhar/ledgerlens-mcp/commit/b109e9e4bda4c7a589047b3eb2326da732d561dc))
* add domain glossary and architecture decision records ([032f5af](https://github.com/sourav-dhar/ledgerlens-mcp/commit/032f5afaf67da44f8f087d930f1aebea17b428ee))
* add MkDocs Material site ([23eda80](https://github.com/sourav-dhar/ledgerlens-mcp/commit/23eda802cfc85baaf072b0757aa85536fec6020c))
* add security policy, contributing guide and GitHub templates ([8fb92bf](https://github.com/sourav-dhar/ledgerlens-mcp/commit/8fb92bf32e239d3593dc062ebd5bbd90a92d9898))
* **architecture:** add high-level and low-level design ([f6147e0](https://github.com/sourav-dhar/ledgerlens-mcp/commit/f6147e096c4bbaf32e9c4846364d77e9fa96f327))
* **diagrams:** add Excalidraw architecture diagrams with SVG exports ([dd1c126](https://github.com/sourav-dhar/ledgerlens-mcp/commit/dd1c126892e3daaea0b54ee0379e7ee3807c313f))
* **plans:** add versioned discovery, data model and architecture plans ([8de7496](https://github.com/sourav-dhar/ledgerlens-mcp/commit/8de749676802e82c26064a746fd1b41aba723aa2))


### Build System

* add uv workspace with strict lint, type and test tooling ([61d83ed](https://github.com/sourav-dhar/ledgerlens-mcp/commit/61d83ed8b82d38ba258c6b027562b48e1249455a))
* **compose:** add hardened local stack with pgvector ([3fa31f7](https://github.com/sourav-dhar/ledgerlens-mcp/commit/3fa31f7b6e4598f5b0fd647e8d7dfe29aabb7e5f))
* **deps:** add Dependabot for uv, actions and container images ([5dabb17](https://github.com/sourav-dhar/ledgerlens-mcp/commit/5dabb17dfaa789e61f7b23cfe32ec5c3312a00ac))
* **docker:** add multi-stage uv image shared by every service ([0f485fb](https://github.com/sourav-dhar/ledgerlens-mcp/commit/0f485fbf050e851529f1f1f97965a02e2ad653cd))


### Continuous Integration

* add quality, test, security, image and docs pipelines ([f22f654](https://github.com/sourav-dhar/ledgerlens-mcp/commit/f22f6544dbed076f1b0eb328c8ea15773b5dd57a))
* **release:** keep uv.lock and service versions in step with releases ([2b23956](https://github.com/sourav-dhar/ledgerlens-mcp/commit/2b239568d70592a8ea16fb0e3d95ea2c4e03504b))
* **release:** open release PRs with a PAT so CI runs on them ([e67b4d5](https://github.com/sourav-dhar/ledgerlens-mcp/commit/e67b4d524867af4c46acc6b4d300cf4b1a98b675))
