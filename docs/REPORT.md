# Autodev: hidden-test-guided coding agent

## Abstract

Autodev is a local coding-agent research prototype that combines tool-mediated
project editing, isolated task execution, hidden-test rewards, a contextual-bandit
baseline, and an optional GRPO/LoRA training path. The central engineering concern
is reward integrity: visible test counts are not used as a positive signal, and
held-out tests are kept outside the agent-visible task workspace. This report
describes the implemented system and a reproducible evaluation protocol. No trained
model results are reported because training and held-out inference have not been run
in the current environment.

## System design

An episode starts from a generated task containing a goal, starter code, visible
tests, hidden tests, and a reference implementation. The agent sees the goal and
visible workspace state, then emits structured actions such as reading or writing a
file, running an allowed command, or submitting. The Gymnasium-style environment
executes actions, records transitions, and ends on submission or at the configured
step limit. At episode end, it computes syntax validity, compares the task diff
against protected-path and test-integrity rules, runs hidden tests, and returns a
scalar reward.

For valid patches, the reward is:

```text
hidden_pass_rate - 0.01 * steps - unique_gate_violation_count
```

An unapplied patch or invalid Python syntax receives zero. An optional mutation
score can add a small bonus when supplied by a caller, but it is not part of the
default training path. Visible assertion/test growth is never a reward component.
The tests cover synthetic strategies such as adding `assert True`, skipping tests,
deleting tests, and changing protected paths. They validate the reward implementation
but do not establish that a trained policy attempted these strategies.

Execution defaults to Docker with networking disabled, bounded CPU, memory, process
count and wall time, a read-only container root, dropped Linux capabilities, and
separate mounts for the task workspace and hidden tests. The older restricted runner
is retained for unit tests and development. It is explicitly not a security
boundary. The Docker containment integration test passed on Docker Desktop's WSL2
Linux engine, including network, filesystem, and process-limit checks; this does not
constitute a general security certification.

## Tasks and policies

The local dataset has 100 distinct, originally authored problems: 70 training tasks
and 30 held-out tasks. Each problem has its own prompt, reference, visible tests, and
hidden tests. The task IDs and problem IDs are unique, the train and evaluation
problem sets are disjoint, and the validator checks each reference against all
provided cases. Evaluation tasks are not included in the GRPO prompt builder.

The first policy baseline is LinUCB over 21 arms: seven focus prompts crossed with
three generation temperatures. Its context contains failing-test count, optional
coverage, attempt round, and the previous verdict. The state representation can be
persisted with the ordinary run state. The evaluation harness also records the
chosen arm and updates the bandit from episode reward.

The optional fine-tuning script is configured for a local instruct model, NF4 4-bit
quantization, PEFT LoRA, four sampled generations by default, fixed random seeds,
periodic checkpoints, and TensorBoard reporting. Each sampled structured action is
executed in the task environment and finalized so its reward comes from hidden
tests. Per-completion reward records and resource usage are saved alongside the
adapter. Reported GPU hours are elapsed wall time while CUDA is available; dollar
cost is computed only if a user supplies an hourly rate.

## Evaluation protocol

For each held-out task, run five independently seeded attempts for each available
method: base model, base plus contextual bandit, and GRPO plus LoRA. `pass@1` is
success on the first attempt. `pass@5` is the standard estimator over five samples
for each task. The result generator also reports average environment steps and the
count of identified hacking attempts considered neutralized by the reward/gates.
It writes JSON, CSV, Markdown, and plots where the optional plotting dependency is
available. Missing method data is printed as N/A, never as an inferred score.

Suggested reproduction sequence:

1. Install `.[dev]` for tests and checks; install `.[rl]` only for training or plots.
2. Build the sandbox image with `docker build -f docker/Dockerfile.sandbox -t autodev-sandbox:latest .`.
3. Cache the selected model locally and run `python -m rl.train_grpo --dry-run --limit 3`.
4. Run `python -m rl.train_grpo --model <local-model-path> --output-dir checkpoints/grpo`.
5. Evaluate base, bandit, and adapter methods with `python -m rl.eval --method ...`.
6. Generate the combined result table with `python -m rl.eval --attempts rl/trajectories --output-dir results`.

The dry run verifies prompt/task preparation only. A complete experimental report
requires the Docker runs and hardware-backed training/evaluation above.

## Current evidence and limitations

The offline unit tests and dataset validator verify reward arithmetic, hidden-test
separation, environment transitions, bandit selection, evaluation aggregation, and
the training callback on a restricted local runner. The Docker containment test also
passed on the available Docker Desktop WSL2 engine. They do not prove model quality,
convergence, or gains from RL. No CUDA-backed training run, model-based evaluation,
reward-hacking ablation, or real exploit discovery is claimed. The host has an
RTX 3050 with 4 GB VRAM, but PyTorch/Transformers and the configured model weights
are unavailable; the training target calls for roughly 16 GB VRAM.

Next experimental work should use a suitably provisioned GPU and cached model to
execute the same held-out split for all three policies and preserve raw trajectories.
A controlled ablation should compare a deliberately vulnerable
visible-test-count reward against the hidden-test reward using the same fixed
attempts. Any reported exploit should include its trace, the specific gate/reward
response, and a regression test. Until those runs exist, all model-performance
claims should remain blank.
