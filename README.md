# autodev

[CI workflow](.github/workflows/ci.yml)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/)
[![MIT License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

`autodev` builds a project in an isolated run directory, uses a **locally available**
Transformers model to implement it, runs pytest, and accepts an improvement only when
the deterministic gate passes. It does not use Ollama, Qwen-specific APIs, or any
cloud inference service. The default model is the compact
`deepseek-ai/deepseek-coder-1.3b-instruct`; set `--model` to a local model directory
or another model already present in the Hugging Face cache. The repository includes
experimental RL training code, but **no GRPO-trained model or measured model results
are claimed yet**.

## Install

Python 3.10+ and Git are required. The core can run its offline test suite with pytest:

```powershell
python -m pip install -e ".[dev]"
python -m pytest -q
```

Docker is required for secure task execution. Build the sandbox image before running
the agent or RL evaluation:

```powershell
docker build -f docker/Dockerfile.sandbox -t autodev-sandbox:latest .
```

Install the optional local inference dependencies when you have model weights available:

```powershell
python -m pip install -e ".[local]"
```

Download model files separately before running (for example, using a local model
manager or Hugging Face CLI). `autodev` sets `local_files_only=True`; it will not
download model files or make network requests while running. On a CPU-only or
memory-limited machine, choose a smaller or quantized local model supported by your
installed PyTorch build. The model path is configurable.

## First run

```powershell
autodev doctor
autodev run --goal "A CLI todo app with JSON storage" --workspace .\runs --rounds 3
```

The package module entrypoints are also available as `python -m autodev` and
`python -m autodev.cli`.

Specify a local model path or cached model ID:

```powershell
autodev run --goal "A small URL parser" --model C:\models\my-instruct-model
```

Each run is stored outside the generated repository:

```text
runs/<project-slug>/
  repo/                 # generated project and its git history
  log.jsonl             # per-round metrics and decisions
  state.json            # resume state
  transcripts/          # model conversation/action audit trail
  report.md
```

Continue an interrupted run or regenerate its report:

```powershell
autodev resume .\runs\my-project
autodev report .\runs\my-project
```

## Configuration

CLI values override `autodev.toml`, which overrides built-in defaults:

```toml
[model]
model = 'deepseek-ai/deepseek-coder-1.3b-instruct'
temperature = 0.2
max_new_tokens = 2048
timeout_s = 900
local_files_only = true

[run]
rounds = 10
steps_per_episode = 25
build_steps = 50
plateau_rounds = 5

[sandbox]
mode = 'docker'
command_timeout_s = 120
output_cap_chars = 3000
memory_mb = 1024
protected_globs = ['.git/**', '.autodev/**', 'gate.toml']

[gate]
flaky_rerun = true
require_coverage = false
require_lint = false
require_types = false
```

Set `AUTODEV_CONFIG` to use a different config file. To process a queue, create
`goals.toml` with `[[projects]]` sections and run `autodev run --goals goals.toml`.

## Architecture and current results

```mermaid
flowchart LR
  P[Local policy] --> E[Task environment]
  E --> S[Docker sandbox]
  S --> H[Hidden-test evaluator]
  H --> R[Reward and gate checks]
  R --> P
  R --> L[Trajectory and metrics]
  L --> G[GRPO update or bandit update]
  G --> P
```

No measured pass@1, pass@5, GPU-hours, or reward-hacking ablation is available yet.
Docker containment has passed, but model runs are pending suitable GPU memory,
installed RL dependencies, and cached model weights. See the [current evaluation
report](results/results.md) for the N/A table and [technical report](docs/REPORT.md)
for the protocol and limitations.

## Gate and safety

Docker is the default sandbox: it disables networking, limits memory/CPU/processes,
uses a read-only root filesystem, drops capabilities, and mounts the task workspace
and hidden tests separately. The `restricted` runner remains available for
development, but it is best-effort and **not a security boundary**. File tools confine
resolved paths to the generated repository, reject protected paths and cap files at
200 KB. Improvement acceptance does not reward visible test or assertion counts.
The RL reward uses hidden-test pass rate, step cost, syntax/patch validity, and
gate violations. Rejected changes are reverted only inside the generated project
repository.

`report.md` summarizes rounds, decisions, test trajectory, token totals, elapsed
time, and rejection reasons. Model transcripts are kept under the run directory and
never printed in full to the console.

## Offline test suite

```powershell
python -m pytest -q
```

The suite uses a scripted model double and does not require PyTorch, Transformers,
network access, or actual model weights.

To opt into a smoke test with already-cached local weights:

```powershell
$env:AUTODEV_TEST_MODEL = 'C:\models\my-instruct-model'
python -m pytest -m local_model
```

The smoke test also uses offline-only model loading.

## RL training and evaluation

The RL extra includes PyTorch, Transformers, TRL, PEFT, bitsandbytes, Gymnasium,
TensorBoard, and plotting support. Training requires a CUDA GPU, a locally cached
model, and a working Docker daemon/image; model and task execution remain offline.
The benchmark has 100 distinct, originally authored problems (70 train and 30
held-out); each has its own hidden tests, and the splits share no problem IDs. Run
`python -m rl.tasks.validate_dataset` to verify the split and reference solutions.
First validate prompt construction without loading a model:

```powershell
python -m pip install -e ".[rl]"
python -m rl.train_grpo --dry-run --limit 3
```

Train with 4-bit NF4 quantization and LoRA (the default samples four generations):

```powershell
python -m rl.train_grpo --model C:\models\deepseek-coder-1.3b-instruct `
  --output-dir checkpoints\grpo --gpu-cost-per-hour 1.50
```

Evaluate the base model and contextual bandit on held-out tasks (five attempts per
task by default), then evaluate a trained adapter:

```powershell
python -m rl.eval --method base --model C:\models\deepseek-coder-1.3b-instruct
python -m rl.eval --method bandit --model C:\models\deepseek-coder-1.3b-instruct
python -m rl.eval --method grpo --model C:\models\deepseek-coder-1.3b-instruct `
  --adapter checkpoints\grpo\final
python -m rl.eval --attempts rl\trajectories --output-dir results `
  --training-metrics checkpoints\grpo\training_metrics.jsonl
```

Evaluation writes `results/results.md`, `results/results.csv`, `results/summary.json`,
and plots when plotting dependencies are installed. pass@1 uses the first sample;
pass@5 uses five independently seeded attempts per task. The result report explicitly
leaves values as N/A until actual runs are recorded. No trained policy has yet
discovered a real reward-hacking exploit; the existing automated cases are synthetic
regressions, not a measured model ablation.

See [the technical report](docs/REPORT.md) for the methodology, reproduction steps,
and evidence limitations.

Convenience targets are available in the Makefile: `make test`, `make lint`,
`make type`, `make validate-dataset`, `make train TRAIN_ARGS="--dry-run --limit 3"`,
and `make eval`. `make demo` is an offline prompt/data preparation smoke test; it
does not train or run a model.
