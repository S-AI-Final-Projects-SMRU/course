# R16-T009: Tokenizer Selection Decision Table & Evaluation Experiment (Applied Lab)

Minimal local Python example extending [Introduction](../../1.mdx).

## Concept Mapping

| Public symbol | Role in the Chapter 6.1 lesson |
| --- | --- |
| `get_scenarios` | Normal, boundary (new syntax/punctuation), and missing-information fixtures with lesson rationales |
| `decide_tokenizer_strategy` | Evaluates domain match, script/syntax novelty, and corpus readiness |
| `check_decision_table` | Verifies every scenario matches its expected decision and raises `AssertionError` on mismatch |
| `run_controlled_experiment` | Compares three toy tokenization configs on `unknown_rate` vs `avg_tokens_per_sample` vs `vocab_size` |

## Scenarios & Expected Decisions

| Scenario ID | Key Input Facts | Expected Decision |
| --- | --- | --- |
| `normal` | `same_domain_and_language=True`, `corpus_has_new_script_or_syntax=False`, `training_from_scratch=False` | `reuse_pretrained_tokenizer` |
| `boundary` | `same_domain_and_language=True`, `corpus_has_new_script_or_syntax=True`, `target_corpus_ready=True` | `train_new_tokenizer` |
| `missing_info` | `same_domain_and_language=None`, `corpus_has_new_script_or_syntax=None`, `target_corpus_ready=False` | `review_missing_info` |

## Controlled Three-Config Trade-off (Simulated Toy Vocab)

- `english_prose_vocab`: smallest vocab (`3`) and `avg_tokens_per_sample=3.0`, **but** `unknown_rate=0.5` on code syntax.
- `compact_char_fallback`: `0.0` `unknown_rate`, **but** largest character table (`vocab_size=20`) and longest sequence (`avg_tokens_per_sample=17.5`).
- `domain_adapted_vocab`: `0.0` `unknown_rate`, smaller `vocab_size=12`, and shorter sequence (`avg_tokens_per_sample=7.0`).

## Run Locally (Simulated Fixtures)

```bash
python3 chapters/en/chapter6/applied-labs/r16-t009/example.py
```

## Run Tests

```bash
python3 -m unittest discover -s chapters/en/chapter6/applied-labs/r16-t009 -p "test_*.py"
```

## Scope and Limitations

- Uses Python standard library only on static local fixtures and toy vocabularies.
- Reports simulated token-coverage/length trade-offs only; makes **no claims about real-world model accuracy**, 🤗 Tokenizers BPE/WordPiece/Unigram algorithms, or live Hub corpora.
- Human review is still required to confirm each scenario rationale follows the lesson.
