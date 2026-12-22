# Function key, part 1 of 1

| Name | Kind | Qualified name | Location | First docstring line |
|---|---|---|---|---|
| `__init__` | method | `ClaudeJudge.__init__` | [training/verifier/backends.py:98](../../training/verifier/backends.py#L98) |  |
| `__init__` | method | `ClaudePolicy.__init__` | [training/policy.py:351](../../training/policy.py#L351) |  |
| `__init__` | method | `FakeJudge.__init__` | [training/verifier/backends.py:71](../../training/verifier/backends.py#L71) |  |
| `__init__` | method | `FakePolicy.__init__` | [training/policy.py:99](../../training/policy.py#L99) |  |
| `__init__` | method | `FakeTrainer.__init__` | [training/policy.py:143](../../training/policy.py#L143) |  |
| `__init__` | method | `FakeVerifier.__init__` | [training/policy.py:127](../../training/policy.py#L127) |  |
| `__init__` | method | `JevJudge.__init__` | [training/verifier/backends.py:160](../../training/verifier/backends.py#L160) |  |
| `__init__` | method | `OpenAIJudge.__init__` | [training/verifier/backends.py:194](../../training/verifier/backends.py#L194) |  |
| `__init__` | method | `TinkerPolicy.__init__` | [training/policy.py:231](../../training/policy.py#L231) |  |
| `__init__` | method | `TinkerTrainer.__init__` | [training/policy.py:276](../../training/policy.py#L276) |  |
| `__init__` | method | `Verifier.__init__` | [training/verifier/verifier.py:80](../../training/verifier/verifier.py#L80) |  |
| `__init__` | method | `_Base.__init__` | [training/verifier/backends.py:56](../../training/verifier/backends.py#L56) |  |
| `_add` | method | `_Base._add` | [training/verifier/backends.py:61](../../training/verifier/backends.py#L61) |  |
| `_Base` | class | `_Base` | [training/verifier/backends.py:55](../../training/verifier/backends.py#L55) |  |
| `_best` | function | `_best` | [training/evaluate.py:83](../../training/evaluate.py#L83) |  |
| `_call` | method | `OpenAIJudge._call` | [training/verifier/backends.py:198](../../training/verifier/backends.py#L198) |  |
| `_call_or_value` | function | `_call_or_value` | [training/policy.py:224](../../training/policy.py#L224) |  |
| `_claude_worker` | function | `_claude_worker` | [training/policy.py:340](../../training/policy.py#L340) |  |
| `_clip` | function | `_clip` | [training/verifier/backends.py:48](../../training/verifier/backends.py#L48) |  |
| `_cost` | method | `Verifier._cost` | [training/verifier/verifier.py:95](../../training/verifier/verifier.py#L95) |  |
| `_ensure_key` | function | `_ensure_key` | [training/policy.py:206](../../training/policy.py#L206) | Tinker reads TINKER_API_KEY. The config names the env var to take it from. The key is never printed. |
| `_fake_ids` | function | `_fake_ids` | [training/policy.py:92](../../training/policy.py#L92) |  |
| `_get_tokenizer` | function | `_get_tokenizer` | [training/policy.py:215](../../training/policy.py#L215) |  |
| `_key` | method | `JevJudge._key` | [training/verifier/backends.py:165](../../training/verifier/backends.py#L165) |  |
| `_next` | method | `FakeJudge._next` | [training/verifier/backends.py:76](../../training/verifier/backends.py#L76) |  |
| `_one` | method | `ClaudePolicy._one` | [training/policy.py:357](../../training/policy.py#L357) |  |
| `_post_json` | function | `_post_json` | [training/verifier/backends.py:134](../../training/verifier/backends.py#L134) |  |
| `_prompt_tokens` | method | `TinkerTrainer._prompt_tokens` | [training/policy.py:286](../../training/policy.py#L286) |  |
| `_proposal_view` | function | `_proposal_view` | [training/evaluate.py:96](../../training/evaluate.py#L96) |  |
| `_read` | function | `_read` | [training/verifier/verifier.py:34](../../training/verifier/verifier.py#L34) |  |
| `_run` | method | `ClaudeJudge._run` | [training/verifier/backends.py:103](../../training/verifier/backends.py#L103) |  |
| `_v2_batched` | method | `Verifier._v2_batched` | [training/verifier/verifier.py:109](../../training/verifier/verifier.py#L109) | First pass on the decision judge item by item; all low-confidence items then go to the escalation |
| `_v2_item` | method | `Verifier._v2_item` | [training/verifier/verifier.py:99](../../training/verifier/verifier.py#L99) |  |
| `_wait` | function | `_wait` | [training/policy.py:201](../../training/policy.py#L201) | Tinker calls return futures; `.result()` blocks (the docs say: await it, or call .result()). |
| `_words` | function | `_words` | [training/verifier/verifier.py:42](../../training/verifier/verifier.py#L42) |  |
| `abstract_ok` | function | `abstract_ok` | [training/arxiv_set.py:44](../../training/arxiv_set.py#L44) |  |
| `accepted` | function | `accepted` | [harness/harness.py:78](../../harness/harness.py#L78) |  |
| `api` | function | `api` | [training/arxiv_set.py:107](../../training/arxiv_set.py#L107) |  |
| `ask` | function | `ask` | [harness/harness.py:59](../../harness/harness.py#L59) |  |
| `ask` | function | `ask` | [survey.py:74](../../survey.py#L74) |  |
| `author` | function | `author` | [training/build.py:30](../../training/build.py#L30) |  |
| `AuthorTest` | class | `AuthorTest` | [training/tests/test_build.py:34](../../training/tests/test_build.py#L34) |  |
| `build_one` | function | `build_one` | [training/build.py:62](../../training/build.py#L62) |  |
| `build_policy` | function | `build_policy` | [training/evaluate.py:19](../../training/evaluate.py#L19) | -> (policy or None, note). Real policies are only constructed here, so a dry run never touches the network. |
| `build_records` | function | `build_records` | [training/arxiv_set.py:193](../../training/arxiv_set.py#L193) |  |
| `CalibrationTest` | class | `CalibrationTest` | [training/tests/test_verifier.py:193](../../training/tests/test_verifier.py#L193) |  |
| `canonical` | function | `canonical` | [training/train_sft.py:19](../../training/train_sft.py#L19) |  |
| `cap` | function | `cap` | [training/arxiv_set.py:94](../../training/arxiv_set.py#L94) | At most k records, taken round-robin across works so every paper stays represented. |
| `CascadeTest` | class | `CascadeTest` | [training/tests/test_verifier.py:90](../../training/tests/test_verifier.py#L90) |  |
| `cfg` | function | `cfg` | [training/tests/test_verifier.py:25](../../training/tests/test_verifier.py#L25) |  |
| `check` | function | `check` | [harness/lean_gate.py:59](../../harness/lean_gate.py#L59) |  |
| `choose` | function | `choose` | [training/arxiv_set.py:71](../../training/arxiv_set.py#L71) | Filter, rank (more phrase hits first, known short length first) and interleave categories. |
| `ClaudeJudge` | class | `ClaudeJudge` | [training/verifier/backends.py:95](../../training/verifier/backends.py#L95) | Claude CLI via shared claude_worker, no tools. Confidence is verbalized in the JSON reply. |
| `ClaudePolicy` | class | `ClaudePolicy` | [training/policy.py:348](../../training/policy.py#L348) | Ceiling baseline through the Claude CLI worker (no tools). Costs money: tracks cost_usd_estimate in .cost. |
| `context_for` | function | `context_for` | [survey.py:223](../../survey.py#L223) |  |
| `cost` | function | `cost` | [survey.py:285](../../survey.py#L285) |  |
| `critic` | function | `critic` | [survey.py:238](../../survey.py#L238) |  |
| `decide` | method | `ClaudeJudge.decide` | [training/verifier/backends.py:120](../../training/verifier/backends.py#L120) |  |
| `decide` | method | `FakeJudge.decide` | [training/verifier/backends.py:83](../../training/verifier/backends.py#L83) |  |
| `decide` | method | `JevJudge.decide` | [training/verifier/backends.py:171](../../training/verifier/backends.py#L171) |  |
| `decide` | method | `Judge.decide` | [training/schema.py:67](../../training/schema.py#L67) | Pick one of options; return (label, confidence in 0..1). |
| `decide` | method | `OpenAIJudge.decide` | [training/verifier/backends.py:210](../../training/verifier/backends.py#L210) |  |
| `dossier` | function | `dossier` | [survey.py:164](../../survey.py#L164) | Stage A2: for each exposé/chapter, reconstruct model example, target, gap, diagnosis and payoff of its |
| `DryRun` | class | `DryRun` | [training/tests/test_training.py:115](../../training/tests/test_training.py#L115) |  |
| `encode_prompt` | method | `TinkerPolicy.encode_prompt` | [training/policy.py:247](../../training/policy.py#L247) |  |
| `evaluate_policy` | function | `evaluate_policy` | [training/evaluate.py:35](../../training/evaluate.py#L35) | -> (metrics, per_record) where per_record[i] = {"record_id", "proposals", "verdicts"}. |
| `extract` | function | `extract` | [survey.py:89](../../survey.py#L89) |  |
| `extract_json` | function | `extract_json` | [harness/harness.py:52](../../harness/harness.py#L52) |  |
| `FakeJudge` | class | `FakeJudge` | [training/verifier/backends.py:67](../../training/verifier/backends.py#L67) | Scripted judge for tests. decide_fn(question, options) -> (label, conf) or a list consumed in order; |
| `FakePolicy` | class | `FakePolicy` | [training/policy.py:96](../../training/policy.py#L96) | Deterministic offline policy: definitions are random words of the situation; 10% of outputs break the format. |
| `FakeTrainer` | class | `FakeTrainer` | [training/policy.py:140](../../training/policy.py#L140) | Same interface as TinkerTrainer, no network. |
| `FakeVerifier` | class | `FakeVerifier` | [training/policy.py:124](../../training/policy.py#L124) | Same interface as verifier.Verifier. Reward = word overlap of the definition with the reference. |
| `fetch` | function | `fetch` | [training/arxiv_set.py:156](../../training/arxiv_set.py#L156) |  |
| `fold` | function | `fold` | [training/build.py:34](../../training/build.py#L34) | Lowercase and strip accents, so 'Étale' and 'etale' match. |
| `gate_check` | function | `gate_check` | [training/verifier/calibrate.py:43](../../training/verifier/calibrate.py#L43) | rates: {"reference": share, "distractors": share}. Returns (ok, reasons). |
| `generate` | method | `ClaudePolicy.generate` | [training/policy.py:362](../../training/policy.py#L362) |  |
| `generate` | method | `FakePolicy.generate` | [training/policy.py:120](../../training/policy.py#L120) |  |
| `generate` | method | `Policy.generate` | [training/schema.py:77](../../training/schema.py#L77) | n raw completions for each prompt. |
| `generate` | method | `TinkerPolicy.generate` | [training/policy.py:269](../../training/policy.py#L269) |  |
| `grade` | method | `ClaudeJudge.grade` | [training/verifier/backends.py:130](../../training/verifier/backends.py#L130) |  |
| `grade` | method | `FakeJudge.grade` | [training/verifier/backends.py:89](../../training/verifier/backends.py#L89) |  |
| `grade` | method | `JevJudge.grade` | [training/verifier/backends.py:186](../../training/verifier/backends.py#L186) |  |
| `grade` | method | `Judge.grade` | [training/schema.py:70](../../training/schema.py#L70) | Free-form grading call that returns a JSON object. |
| `grade` | method | `OpenAIJudge.grade` | [training/verifier/backends.py:231](../../training/verifier/backends.py#L231) |  |
| `group_advantages` | function | `group_advantages` | [training/policy.py:40](../../training/policy.py#L40) | (r - mean) / (std + eps), population std. None when all rewards are equal (zero variance: no signal). |
| `group_of` | function | `group_of` | [survey.py:152](../../survey.py#L152) | Dossier group of a unit: its exposé label, or label~k when the exposé has more than GROUP_UNITS units. |
| `GrpoStep` | class | `GrpoStep` | [training/tests/test_training.py:91](../../training/tests/test_training.py#L91) |  |
| `JevJudge` | class | `JevJudge` | [training/verifier/backends.py:147](../../training/verifier/backends.py#L147) | TypeSafe Jev decision judge (System One API). |
| `Judge` | class | `Judge` | [training/schema.py:66](../../training/schema.py#L66) |  |
| `judge` | method | `Verifier.judge` | [training/verifier/verifier.py:88](../../training/verifier/verifier.py#L88) |  |
| `JudgeError` | class | `JudgeError` | [training/verifier/backends.py:26](../../training/verifier/backends.py#L26) |  |
| `known_stats` | function | `known_stats` | [harness/lean_gate.py:47](../../harness/lean_gate.py#L47) | Count known_* theorems and the length of their proofs (text after ':=' up to the next declaration). |
| `leaks` | function | `leaks` | [training/build.py:39](../../training/build.py#L39) | Forbidden terms (3+ characters) that occur in the situation as whole words, accent- and case-insensitive. |
| `LeakTest` | class | `LeakTest` | [training/tests/test_build.py:9](../../training/tests/test_build.py#L9) |  |
| `lean_available` | function | `lean_available` | [harness/lean_gate.py:21](../../harness/lean_gate.py#L21) |  |
| `library_summary` | function | `library_summary` | [harness/harness.py:70](../../harness/harness.py#L70) |  |
| `load_events` | function | `load_events` | [survey.py:114](../../survey.py#L114) |  |
| `load_records` | function | `load_records` | [training/policy.py:74](../../training/policy.py#L74) |  |
| `load_spec` | function | `load_spec` | [harness/harness.py:39](../../harness/harness.py#L39) |  |
| `main` | function | `main` | [harness/harness.py:147](../../harness/harness.py#L147) |  |
| `main` | function | `main` | [survey.py:297](../../survey.py#L297) |  |
| `main` | function | `main` | [training/arxiv_set.py:226](../../training/arxiv_set.py#L226) |  |
| `main` | function | `main` | [training/build.py:85](../../training/build.py#L85) |  |
| `main` | function | `main` | [training/evaluate.py:125](../../training/evaluate.py#L125) |  |
| `main` | function | `main` | [training/train_grpo.py:53](../../training/train_grpo.py#L53) |  |
| `main` | function | `main` | [training/train_sft.py:45](../../training/train_sft.py#L45) |  |
| `main` | function | `main` | [training/verifier/calibrate.py:82](../../training/verifier/calibrate.py#L82) |  |
| `make` | function | `make` | [training/tests/test_verifier.py:48](../../training/tests/test_verifier.py#L48) |  |
| `make_judge` | function | `make_judge` | [training/verifier/backends.py:236](../../training/verifier/backends.py#L236) | Map a config backend name ("jev", "claude:sonnet", "openai:<model>") to a backend instance. |
| `make_proposal` | function | `make_proposal` | [training/verifier/calibrate.py:28](../../training/verifier/calibrate.py#L28) |  |
| `make_report` | function | `make_report` | [training/evaluate.py:101](../../training/evaluate.py#L101) |  |
| `make_trainer` | function | `make_trainer` | [training/policy.py:335](../../training/policy.py#L335) |  |
| `make_verifier` | function | `make_verifier` | [training/policy.py:163](../../training/policy.py#L163) |  |
| `Math` | class | `Math` | [training/tests/test_training.py:51](../../training/tests/test_training.py#L51) |  |
| `merge` | function | `merge` | [survey.py:270](../../survey.py#L270) |  |
| `moves` | function | `moves` | [survey.py:206](../../survey.py#L206) |  |
| `normalize` | function | `normalize` | [survey.py:32](../../survey.py#L32) |  |
| `OpenAIJudge` | class | `OpenAIJudge` | [training/verifier/backends.py:190](../../training/verifier/backends.py#L190) | OpenAI-compatible chat endpoint (e.g. vLLM serving an open JEV student). Confidence from the logprob of the |
| `oracle` | function | `oracle` | [training/tests/test_verifier.py:34](../../training/tests/test_verifier.py#L34) | Fake decide: answers by the object name (E* -> yes, N* -> no), flipping the names in `wrong`. |
| `out_dirs` | function | `out_dirs` | [training/policy.py:64](../../training/policy.py#L64) | (data_dir, results_dir). Dry runs write under results/dry-run so real files are never touched. |
| `Outage` | class | `Outage` | [training/tests/test_training.py:74](../../training/tests/test_training.py#L74) |  |
| `pages_of` | function | `pages_of` | [training/arxiv_set.py:48](../../training/arxiv_set.py#L48) |  |
| `papers` | function | `papers` | [training/arxiv_set.py:137](../../training/arxiv_set.py#L137) |  |
| `parse_atom` | function | `parse_atom` | [training/arxiv_set.py:53](../../training/arxiv_set.py#L53) | arXiv Atom feed -> [{id (no version), title, abstract, cats, published, pages, comment}]. |
| `parse_json_obj` | function | `parse_json_obj` | [training/verifier/backends.py:30](../../training/verifier/backends.py#L30) | First JSON object in a model reply (tolerates code fences and prose around it). |
| `parse_moves` | function | `parse_moves` | [harness/harness.py:48](../../harness/harness.py#L48) |  |
| `parse_proposal` | function | `parse_proposal` | [training/schema.py:58](../../training/schema.py#L58) | Parse the policy output format <analysis>...</analysis><definition>...</definition>. |
| `ParseTest` | class | `ParseTest` | [training/tests/test_verifier.py:170](../../training/tests/test_verifier.py#L170) |  |
| `Parsing` | class | `Parsing` | [training/tests/test_training.py:34](../../training/tests/test_training.py#L34) |  |
| `pass_at_k` | function | `pass_at_k` | [training/policy.py:49](../../training/policy.py#L49) | Unbiased pass@k from n samples with c passing. |
| `period` | function | `period` | [survey.py:121](../../survey.py#L121) | Stage A1: the work's period and later lenses on it, to ground inferred triggers and sharpen moves. |
| `period_text` | function | `period_text` | [survey.py:139](../../survey.py#L139) |  |
| `phrase_hits` | function | `phrase_hits` | [training/arxiv_set.py:38](../../training/arxiv_set.py#L38) | Number of distinct 'new notion' phrases in the abstract (whitespace and case insensitive). |
| `pick_examples` | function | `pick_examples` | [training/evaluate.py:88](../../training/evaluate.py#L88) | Records where the trained policy beats base the most (fallback: first records). |
| `Policy` | class | `Policy` | [training/schema.py:74](../../training/schema.py#L74) |  |
| `prep` | function | `prep` | [survey.py:46](../../survey.py#L46) | Split one or more extracted texts (one work, e.g. the parts of EGA IV) into units of <= UNIT_PAGES pages, |
| `prompt_hash` | function | `prompt_hash` | [training/verifier/verifier.py:38](../../training/verifier/verifier.py#L38) |  |
| `prop` | function | `prop` | [training/tests/test_training.py:26](../../training/tests/test_training.py#L26) |  |
| `prop` | function | `prop` | [training/tests/test_verifier.py:21](../../training/tests/test_verifier.py#L21) |  |
| `Proposal` | class | `Proposal` | [training/schema.py:37](../../training/schema.py#L37) |  |
| `quote_context` | function | `quote_context` | [survey.py:232](../../survey.py#L232) |  |
| `read_jsonl` | function | `read_jsonl` | [training/schema.py:84](../../training/schema.py#L84) |  |
| `real_pages` | function | `real_pages` | [training/arxiv_set.py:145](../../training/arxiv_set.py#L145) |  |
| `rec` | function | `rec` | [training/tests/test_training.py:19](../../training/tests/test_training.py#L19) |  |
| `Record` | class | `Record` | [training/schema.py:17](../../training/schema.py#L17) |  |
| `rejection_sample` | function | `rejection_sample` | [training/train_sft.py:23](../../training/train_sft.py#L23) | -> (rows for sft.jsonl, stats). One row per record that has at least one passing sample. |
| `render_prompt` | function | `render_prompt` | [training/policy.py:29](../../training/policy.py#L29) | Policy prompt for one record. Only the situation goes in: never the reference, term or forbidden terms. |
| `resolve_base_model` | function | `resolve_base_model` | [training/policy.py:60](../../training/policy.py#L60) |  |
| `reward_curve_svg` | function | `reward_curve_svg` | [training/evaluate.py:57](../../training/evaluate.py#L57) | Hand-written SVG line chart: mean reward and pass rate per GRPO step. |
| `rl_step` | method | `FakeTrainer.rl_step` | [training/policy.py:150](../../training/policy.py#L150) |  |
| `rl_step` | method | `TinkerTrainer.rl_step` | [training/policy.py:308](../../training/policy.py#L308) | items: [(prompt_tokens, sampled_tokens, sampling_logprobs, advantage)]. importance_sampling loss. |
| `run` | function | `run` | [harness/harness.py:83](../../harness/harness.py#L83) |  |
| `run` | function | `run` | [scripts/survey_works.sh:7](../../scripts/survey_works.sh#L7) |  |
| `run` | function | `run` | [training/verifier/calibrate.py:53](../../training/verifier/calibrate.py#L53) |  |
| `run_step` | function | `run_step` | [training/train_grpo.py:21](../../training/train_grpo.py#L21) | One GRPO step on a list of records. Returns the log row. |
| `run_survey` | function | `run_survey` | [training/arxiv_set.py:176](../../training/arxiv_set.py#L176) |  |
| `Sample` | class | `Sample` | [training/policy.py:85](../../training/policy.py#L85) |  |
| `sample_full` | method | `FakePolicy.sample_full` | [training/policy.py:102](../../training/policy.py#L102) |  |
| `sample_full` | method | `TinkerPolicy.sample_full` | [training/policy.py:252](../../training/policy.py#L252) |  |
| `sampling_policy` | method | `FakeTrainer.sampling_policy` | [training/policy.py:155](../../training/policy.py#L155) |  |
| `sampling_policy` | method | `TinkerTrainer.sampling_policy` | [training/policy.py:324](../../training/policy.py#L324) | Sampler with the current weights (on-policy sampling for GRPO). |
| `save` | method | `FakeTrainer.save` | [training/policy.py:158](../../training/policy.py#L158) |  |
| `save` | method | `TinkerTrainer.save` | [training/policy.py:329](../../training/policy.py#L329) |  |
| `score` | function | `score` | [training/policy.py:173](../../training/policy.py#L173) | Verify one proposal. Unparsed ones get reward 0 without calling the verifier, and so do ones the judge's safety |
| `score_all` | function | `score_all` | [training/policy.py:192](../../training/policy.py#L192) | pairs: [(record, proposal)] -> verdicts in the same order. |
| `select` | function | `select` | [training/arxiv_set.py:121](../../training/arxiv_set.py#L121) |  |
| `select_best` | function | `select_best` | [training/policy.py:34](../../training/policy.py#L34) | items: [(Proposal, Verdict)]. Best passing parsed sample (highest reward, then shortest raw), else None. |
| `sft_step` | method | `FakeTrainer.sft_step` | [training/policy.py:146](../../training/policy.py#L146) |  |
| `sft_step` | method | `TinkerTrainer.sft_step` | [training/policy.py:291](../../training/policy.py#L291) | batch: [(prompt, completion)]. One forward_backward + optim_step; returns the loss per completion token. |
| `sha` | function | `sha` | [harness/harness.py:35](../../harness/harness.py#L35) |  |
| `split` | function | `split` | [training/build.py:52](../../training/build.py#L52) | Deterministic test units (groups or record ids): per author, the ceil(share * n) with the smallest hash |
| `split_key` | function | `split_key` | [training/build.py:48](../../training/build.py#L48) |  |
| `SplitTest` | class | `SplitTest` | [training/tests/test_build.py:21](../../training/tests/test_build.py#L21) |  |
| `squash` | function | `squash` | [survey.py:39](../../survey.py#L39) |  |
| `static_checks` | function | `static_checks` | [harness/lean_gate.py:26](../../harness/lean_gate.py#L26) |  |
| `survey_stages` | function | `survey_stages` | [training/arxiv_set.py:180](../../training/arxiv_set.py#L180) |  |
| `T` | class | `T` | [training/tests/test_arxiv_set.py:19](../../training/tests/test_arxiv_set.py#L19) |  |
| `term_forms` | function | `term_forms` | [training/verifier/verifier.py:46](../../training/verifier/verifier.py#L46) | 'homomorphisme formellement lisse (algebre formellement lisse sur A)' -> the name and each variant. |
| `test_accent_and_case_insensitive` | test | `LeakTest.test_accent_and_case_insensitive` | [training/tests/test_build.py:10](../../training/tests/test_build.py#L10) |  |
| `test_advantages` | test | `Math.test_advantages` | [training/tests/test_training.py:52](../../training/tests/test_training.py#L52) |  |
| `test_authors` | test | `AuthorTest.test_authors` | [training/tests/test_build.py:35](../../training/tests/test_build.py#L35) |  |
| `test_batched_escalation_is_one_call` | test | `CascadeTest.test_batched_escalation_is_one_call` | [training/tests/test_verifier.py:119](../../training/tests/test_verifier.py#L119) |  |
| `test_cap` | test | `T.test_cap` | [training/tests/test_arxiv_set.py:49](../../training/tests/test_arxiv_set.py#L49) |  |
| `test_choose` | test | `T.test_choose` | [training/tests/test_arxiv_set.py:40](../../training/tests/test_arxiv_set.py#L40) |  |
| `test_circular` | test | `V1Test.test_circular` | [training/tests/test_verifier.py:83](../../training/tests/test_verifier.py#L83) |  |
| `test_claude_judge_decide_with_fake_runner` | test | `ParseTest.test_claude_judge_decide_with_fake_runner` | [training/tests/test_verifier.py:175](../../training/tests/test_verifier.py#L175) |  |
| `test_confident_wrong_is_not_escalated` | test | `CascadeTest.test_confident_wrong_is_not_escalated` | [training/tests/test_verifier.py:132](../../training/tests/test_verifier.py#L132) |  |
| `test_deterministic` | test | `SplitTest.test_deterministic` | [training/tests/test_build.py:29](../../training/tests/test_build.py#L29) |  |
| `test_drift_zeroes_reward` | test | `CascadeTest.test_drift_zeroes_reward` | [training/tests/test_verifier.py:155](../../training/tests/test_verifier.py#L155) |  |
| `test_early_stop_v3_skipped_when_v2_low` | test | `CascadeTest.test_early_stop_v3_skipped_when_v2_low` | [training/tests/test_verifier.py:138](../../training/tests/test_verifier.py#L138) |  |
| `test_end_to_end` | test | `DryRun.test_end_to_end` | [training/tests/test_training.py:116](../../training/tests/test_training.py#L116) |  |
| `test_escalation_on_low_confidence` | test | `CascadeTest.test_escalation_on_low_confidence` | [training/tests/test_verifier.py:109](../../training/tests/test_verifier.py#L109) |  |
| `test_every_author_has_a_test_group` | test | `SplitTest.test_every_author_has_a_test_group` | [training/tests/test_build.py:22](../../training/tests/test_build.py#L22) |  |
| `test_filter` | test | `T.test_filter` | [training/tests/test_arxiv_set.py:31](../../training/tests/test_arxiv_set.py#L31) |  |
| `test_forbidden_term_when_enabled` | test | `V1Test.test_forbidden_term_when_enabled` | [training/tests/test_verifier.py:62](../../training/tests/test_verifier.py#L62) |  |
| `test_gate_logic` | test | `CalibrationTest.test_gate_logic` | [training/tests/test_verifier.py:194](../../training/tests/test_verifier.py#L194) |  |
| `test_jev_requires_key` | test | `ParseTest.test_jev_requires_key` | [training/tests/test_verifier.py:186](../../training/tests/test_verifier.py#L186) |  |
| `test_length_bounds` | test | `V1Test.test_length_bounds` | [training/tests/test_verifier.py:71](../../training/tests/test_verifier.py#L71) |  |
| `test_ok_and_broken` | test | `Parsing.test_ok_and_broken` | [training/tests/test_training.py:35](../../training/tests/test_training.py#L35) |  |
| `test_old_notion_restated_even_with_accents_and_case` | test | `V1Test.test_old_notion_restated_even_with_accents_and_case` | [training/tests/test_verifier.py:77](../../training/tests/test_verifier.py#L77) |  |
| `test_pages` | test | `T.test_pages` | [training/tests/test_arxiv_set.py:36](../../training/tests/test_arxiv_set.py#L36) |  |
| `test_parse` | test | `T.test_parse` | [training/tests/test_arxiv_set.py:20](../../training/tests/test_arxiv_set.py#L20) |  |
| `test_parse_failure` | test | `V1Test.test_parse_failure` | [training/tests/test_verifier.py:56](../../training/tests/test_verifier.py#L56) |  |
| `test_parse_json_obj` | test | `ParseTest.test_parse_json_obj` | [training/tests/test_verifier.py:171](../../training/tests/test_verifier.py#L171) |  |
| `test_partial_v2` | test | `CascadeTest.test_partial_v2` | [training/tests/test_verifier.py:103](../../training/tests/test_verifier.py#L103) |  |
| `test_pass_at_k` | test | `Math.test_pass_at_k` | [training/tests/test_training.py:61](../../training/tests/test_training.py#L61) |  |
| `test_policy_does_not_need_tinker` | test | `DryRun.test_policy_does_not_need_tinker` | [training/tests/test_training.py:138](../../training/tests/test_training.py#L138) |  |
| `test_prompt_has_only_situation` | test | `Parsing.test_prompt_has_only_situation` | [training/tests/test_training.py:42](../../training/tests/test_training.py#L42) |  |
| `test_retry_refusal_and_raise` | test | `Outage.test_retry_refusal_and_raise` | [training/tests/test_training.py:75](../../training/tests/test_training.py#L75) |  |
| `test_reward_math_and_pass` | test | `CascadeTest.test_reward_math_and_pass` | [training/tests/test_verifier.py:91](../../training/tests/test_verifier.py#L91) |  |
| `test_run_with_fakes` | test | `CalibrationTest.test_run_with_fakes` | [training/tests/test_verifier.py:202](../../training/tests/test_verifier.py#L202) |  |
| `test_select_best` | test | `Math.test_select_best` | [training/tests/test_training.py:66](../../training/tests/test_training.py#L66) |  |
| `test_short_terms_ignored` | test | `LeakTest.test_short_terms_ignored` | [training/tests/test_build.py:17](../../training/tests/test_build.py#L17) |  |
| `test_single_group_author_split_by_record` | test | `AuthorTest.test_single_group_author_split_by_record` | [training/tests/test_build.py:41](../../training/tests/test_build.py#L41) |  |
| `test_skips_zero_variance_groups` | test | `GrpoStep.test_skips_zero_variance_groups` | [training/tests/test_training.py:92](../../training/tests/test_training.py#L92) |  |
| `test_unparsable_v3_scores_zero` | test | `CascadeTest.test_unparsable_v3_scores_zero` | [training/tests/test_verifier.py:162](../../training/tests/test_verifier.py#L162) |  |
| `test_v3_never_sees_analysis` | test | `CascadeTest.test_v3_never_sees_analysis` | [training/tests/test_verifier.py:147](../../training/tests/test_verifier.py#L147) |  |
| `test_whole_words_only` | test | `LeakTest.test_whole_words_only` | [training/tests/test_build.py:13](../../training/tests/test_build.py#L13) |  |
| `test_zero_variance` | test | `Math.test_zero_variance` | [training/tests/test_training.py:58](../../training/tests/test_training.py#L58) |  |
| `TinkerPolicy` | class | `TinkerPolicy` | [training/policy.py:228](../../training/policy.py#L228) | Samples from Qwen on Tinker. model_path = a tinker:// sampler checkpoint; None = the base model. |
| `TinkerTrainer` | class | `TinkerTrainer` | [training/policy.py:273](../../training/policy.py#L273) | LoRA training client on Tinker. init_state_path = a tinker:// state checkpoint to continue from (weights only). |
| `tpl` | function | `tpl` | [survey.py:85](../../survey.py#L85) |  |
| `unit_text` | function | `unit_text` | [survey.py:144](../../survey.py#L144) |  |
| `units_of` | function | `units_of` | [survey.py:159](../../survey.py#L159) |  |
| `usable` | function | `usable` | [training/arxiv_set.py:149](../../training/arxiv_set.py#L149) | Text extracted and at most MAX_PAGES real pages (the arXiv comment is not always present). |
| `v1_check` | function | `v1_check` | [training/verifier/verifier.py:52](../../training/verifier/verifier.py#L52) | Pure code checks. Returns {"ok": bool, "reasons": [...]}. |
| `V1Test` | class | `V1Test` | [training/tests/test_verifier.py:55](../../training/tests/test_verifier.py#L55) |  |
| `Verdict` | class | `Verdict` | [training/schema.py:48](../../training/schema.py#L48) |  |
| `verdict` | function | `verdict` | [training/tests/test_training.py:30](../../training/tests/test_training.py#L30) |  |
| `Verifier` | class | `Verifier` | [training/verifier/verifier.py:79](../../training/verifier/verifier.py#L79) |  |
| `verify` | method | `FakeVerifier.verify` | [training/policy.py:130](../../training/policy.py#L130) |  |
| `verify` | method | `Verifier.verify` | [training/verifier/verifier.py:134](../../training/verifier/verifier.py#L134) |  |
| `wname` | function | `wname` | [training/arxiv_set.py:141](../../training/arxiv_set.py#L141) |  |
| `write_jsonl` | function | `write_jsonl` | [training/schema.py:94](../../training/schema.py#L94) |  |
