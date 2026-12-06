# Implementation decisions

## Local model backend

The project uses Hugging Face Transformers directly and defaults to
`deepseek-ai/deepseek-coder-1.3b-instruct`. Model loading is local-only; users must
cache weights separately. This keeps inference out of cloud services and allows the
core tests to run without model weights.

## Reward and held-out tasks

The acceptance gate no longer rewards visible test or assertion counts. RL scoring
uses the held-out pass rate, a per-step cost, and penalties for skip/xfail additions,
deleted tests, and protected paths. Syntax-invalid or unapplied patches receive no
reward. The benchmark contains 100 distinct, originally authored problems: 70
training tasks and 30 held-out tasks. Problem IDs are disjoint between splits, and
every task has its own visible and hidden tests. Hidden tests are not copied into
the agent workspace.

## Execution boundary

Docker is the default sandbox because a Python string-filter or command allowlist is
not a sufficient boundary for executing model-generated code. Containers disable
network access, limit resources, mount a read-only root, drop Linux capabilities,
and expose only the task workspace plus a read-only hidden-test directory. The
restricted runner is retained for local tests and debugging only; it is not secure
against malicious code. The Docker containment integration test passed on Docker
Desktop's WSL2 Linux engine, covering network access, writes outside the workspace,
and process limits. This is evidence for the configured runtime, not a general
security certification.

## Policy and training

The contextual bandit uses LinUCB over seven focus prompts and three temperatures,
with context for failures, coverage, round, and prior verdict. GRPO is an optional,
local-only training path using NF4 4-bit loading and LoRA. It saves periodic
checkpoints, TensorBoard logs, per-completion reward records, and a resource record
with GPU wall hours and an optional caller-provided price estimate.

## Evaluation and evidence

Held-out evaluation records up to five seeded attempts per task and reports pass@1,
pass@5, average steps, and counted reward-hacking attempts. No model evaluation or
GRPO training result is filled in without an actual run. Automated exploit cases
are synthetic tests only; the project does not claim that a trained policy has
discovered a real exploit. A measured ablation and a real exploit report remain
future work until a model run produces evidence.
