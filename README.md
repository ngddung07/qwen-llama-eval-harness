# Local model evaluation harness

Scores language models that run on my own computer: accuracy, coverage, calibration (ECE) and latency.

**Results:** [five models on 228 MMLU questions](real/mmlu/sizes/SCORECARD.md)

## Try it

Score a saved recording (Python 3, no packages needed):

```bash
python3 cli.py real/mmlu/sizes/qwen2.5-7b.json
```

Record a model with [Ollama](https://ollama.com) running, then score it:

```bash
python3 real/record_ollama.py qwen2.5:3b "my hardware" my-run.json real/mmlu/cases.json
python3 cli.py my-run.json
```

## Files

- `main.py`: validation, accuracy, calibration, percentiles and the scorecard
- `cli.py`, `record.py`: supplied by the course
- `real/record_ollama.py`: records an Ollama model, one question at a time
- `real/mmlu/`: the questions, recordings and scorecards

## Credits

- Built as a project in [AI Engineering from Scratch](https://github.com/rohitg00/ai-engineering-from-scratch) (MIT)
- Questions sampled from MMLU (MIT), see [SOURCE.md](real/mmlu/SOURCE.md)

Their license notices are in [THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md).
