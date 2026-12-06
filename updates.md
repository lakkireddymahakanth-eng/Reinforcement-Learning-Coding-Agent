# autodev: Update Checklist

The local benchmark and Docker containment work are complete and validated. Model
training, measured comparisons, and reward-hacking discovery remain unverified;
the current host has an RTX 3050 with 4 GB VRAM, no PyTorch/Transformers install,
and no cached model weights.

---

## 1. Quick fixes (~10 min)

- [x] Move `autocon-lab/` (an unrelated AutoCon paper reproduction) into its own local repo at `C:\Lakki_projects_VSCODE\autocon-lab`.
- [x] Add `.mypy_cache/` and `.ruff_cache/` to `.gitignore`.
- [x] Create the first local commit on `main` (`71c0d8d`).
- [ ] Push to its own GitHub repo.
      No remote is configured, GitHub CLI is not installed, and no new-repository
      creation tool is available here. An existing remote URL or a newly created
      repository URL is needed before publishing.

## 2. Install Docker (Windows, ~30 min)

1. Enable WSL2 (admin PowerShell, then reboot):
   ```powershell
   wsl --install
   ```
2. Install Docker Desktop:
   ```powershell
   winget install -e --id Docker.DockerDesktop
   ```
3. Start Docker Desktop → Settings → General → make sure **"Use the WSL 2 based engine"** is on.
4. Verify:
   ```powershell
   docker --version
   docker run --rm hello-world
   ```
5. Build the sandbox image:
   ```powershell
   make docker-image
   # or: docker build -f docker/Dockerfile.sandbox -t autodev-sandbox:latest .
   ```
6. Run the containment test (it is skipped until Docker and the image exist):
   ```powershell
   python -m pytest tests/test_docker_sandbox.py -v
   ```
- [x] Docker Desktop starts with its WSL2 engine; `docker run --rm hello-world` succeeds.
- [x] `autodev-sandbox:latest` image built.
- [x] `tests/test_docker_sandbox.py` passes (containment test ran, not skipped).

## 3. Replace the dataset (1–2 days)

- [x] Replace the constant variants with **100 distinct, originally authored problems**.
- [x] Split 70 train / 30 held-out by problem ID; each problem has its own hidden tests.
- [x] Run `python -m rl.tasks.validate_dataset` and verify all reference cases.

## 4. Install the RL stack (GPU machine, ~16 GB VRAM; local or rented)

The host GPU is an RTX 3050 with 4 GB VRAM, below the requested ~16 GB. PyTorch,
Transformers, and the configured model weights are not installed/cached. Do not
claim CUDA training readiness on this machine.

- [ ] Install the RL stack on a suitably provisioned GPU host.
- [ ] Verify `torch.cuda.is_available()` is `True` on that host.
- [x] Offline dry run succeeds: `python -m rl.train_grpo --dry-run --limit 3`.
      GNU Make is not installed here, so `make demo` itself could not be invoked.

## 5. Run the experiments (the grade-capping blocker)

All model-dependent experiments remain blocked by missing PyTorch/Transformers and
local model weights, plus the 4 GB VRAM limit. Docker is available and containment
has passed, but no model results or exploit stories are fabricated.

- [ ] Base-model eval: `python -m rl.eval --method base`
- [ ] Bandit baseline eval: `python -m rl.eval --method bandit`
- [ ] GRPO + LoRA training: `make train` (save the adapter, reward curve, and GPU hours)
- [ ] GRPO eval: `python -m rl.eval --method grpo --adapter checkpoints/grpo`
- [ ] Regenerate `results/` with real numbers: `make eval`
- [ ] Reward-hacking ablation (reward without defenses); document one real exploit the model found and how it was blocked.

## 6. Presentation (after real results exist)

- [ ] Headline number in the README's first line.
- [ ] Results table and plots in the README.
- [ ] 30–60s demo GIF of the agent fixing a failing repo.
- [ ] Reward-hacking story section in the README and `docs/REPORT.md`.
- [x] Replace the speculative resume line with a truthful, current summary:

> **autodev**: Local coding-agent research prototype with 100 distinct authored
> hidden-test problems (70 train / 30 held-out), Docker sandboxing, a LinUCB
> baseline, and an optional GRPO + LoRA training path. Model training and measured
> performance improvements remain pending suitable hardware and model weights.

---

**Order:** 1 → 2 → 3 → 4 → 5 → 6. A real model run is still required for measured
results, the ablation, demo GIF, and headline metric.
