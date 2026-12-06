# autodev: Local Autonomous Project Builder

*Implementation spec v1.0 · Ollama-only · written so any coding agent can build it end to end · December 2026*

## 0. Instructions for the coding agent (read first)

You are a coding agent asked to build the project described in this document from scratch. Follow these rules:

1. Read the whole document before writing code.
2. Build milestone by milestone (section 13). Do not start milestone N+1 until the acceptance criteria of milestone N pass.
3. After each milestone run `python -m pytest -q`, then commit with the message `M<n>: <title>`.
4. Use the Python standard library wherever possible. Only the dependencies in section 3 are allowed.
5. The product must never need the internet at runtime. The only network endpoint it may call is a local Ollama server (default `http://localhost:11434`).
6. Where this spec is ambiguous, pick the simplest option and record the choice in `docs/DECISIONS.md`.
7. Never delete, skip, or weaken a test to make it pass. Fix the code.
8. Keep modules small (under 300 lines each) and typed (`from __future__ import annotations`, type hints on public functions).

## 1. What we are building

**autodev** is a command-line program that uses a local LLM served by Ollama to autonomously build software projects on the user's machine, test them, and then keep improving them in a loop. Every improvement is judged by a deterministic **gate** written in plain code. Changes that pass the gate are committed to git; changes that fail are reverted. The LLM never decides whether its own work is good.

**Goals**

- Fully local: Ollama is the only model provider.
- Autonomous: given a goal, it builds, tests, improves, and logs with no human input.
- Trustworthy: the gate cannot be edited or fooled by the agent (no deleted tests, no skips, no flaky passes).
- Resumable and observable: every round is logged; a killed run can be resumed.
- Works with small models (7B and up) by using a strict, simple JSON action protocol.

**Non-goals (v1)**

- No cloud APIs, no web browsing, no package downloads by the agent.
- No GUI. CLI and a generated `report.md` only.
- Target language of generated projects is Python with pytest. Other languages are an extension (section 15).

## 2. Requirements

| ID | Requirement |
|---|---|
| FR1 | `autodev run --goal TEXT` builds a new project in a workspace directory, with tests. |
| FR2 | After the build, run N improvement rounds. Each round has one focus area and one episode of agent work. |
| FR3 | After each round compute metrics before and after, apply the gate, then commit or revert. |
| FR4 | Persist a JSONL log, per-round transcripts, and a state file outside the git repo. |
| FR5 | `autodev resume RUN_DIR` continues an interrupted run. |
| FR6 | `autodev run --goals goals.toml` processes a queue of projects, moving on when one plateaus. |
| FR7 | `autodev report RUN_DIR` writes `report.md` with the score trajectory and rejection reasons. |
| FR8 | `autodev doctor` checks Python, git, pytest, Ollama reachability, and that the model is pulled. |
| NFR1 | All agent commands run with timeouts, output caps, a scrubbed environment, and path confinement. |
| NFR2 | Core runs with Python 3.10+ and only stdlib plus pytest. |
| NFR3 | The whole test suite runs offline in under 60 seconds using a scripted fake LLM. |

## 3. Tech stack

- Python 3.10 or newer. Packaging with `pyproject.toml` (setuptools, `src/` layout). Console script `autodev`.
- Required runtime: stdlib only (`urllib`, `subprocess`, `json`, `tomllib` or `tomli` on 3.10, `argparse`, `pathlib`, `shlex`, `resource`).
- Required dev: `pytest`.
- Optional (feature-flagged, detected at runtime): `pytest-cov` or `coverage`, `ruff`, `mypy`, `docker`.
- External requirement: [Ollama](https://ollama.com) running locally with a coding model pulled, for example `qwen2.5-coder:14b` (7B works but rejects more rounds).

## 4. Repository layout

```
autodev/
  pyproject.toml
  README.md
  docs/DECISIONS.md
  examples/goals.toml
  src/autodev/
    __init__.py
    cli.py            # argparse entry point, subcommands
    config.py         # load and validate TOML config, defaults
    llm.py            # OllamaClient + LLMClient protocol
    protocol.py       # action schema, parse, repair, validate
    tools.py          # write_file, edit_file, read_file, list_files, search, run
    sandbox.py        # command policy, resource limits, optional docker
    agent.py          # one episode: LLM <-> tools loop
    metrics.py        # run pytest/coverage/ruff/mypy, parse to Metrics
    gate.py           # accept/reject rules
    gitops.py         # init, commit, reset, diff helpers
    memory.py         # JSONL log, state.json, history summaries
    scheduler.py      # pick the focus area for each round
    orchestrator.py   # build phase, improve rounds, queue, plateau
    prompts.py        # system and task prompt templates
    report.py         # generate report.md
  tests/
    conftest.py       # fixtures: tmp workspace, ScriptedLLM, fake Ollama server
    test_*.py         # one file per module
```

### Run directory (created per project, outside the project repo)

```
runs/<project-slug>/
  repo/                    # the generated project (a git repo)
  log.jsonl                # one JSON object per round
  state.json               # resume info
  transcripts/round-001.jsonl
  report.md
```

The log, state, and transcripts live **outside** `repo/` so `git reset --hard` and `git clean` can never erase them.

## 5. Configuration

File `autodev.toml` (optional). CLI flags override it. Use TOML literal (single-quoted) strings.

```toml
[ollama]
base_url = 'http://localhost:11434'
model = 'qwen2.5-coder:14b'
temperature = 0.2
num_ctx = 16384
num_predict = 4096
seed = 0                # optional, for reproducibility
timeout_s = 900

[run]
rounds = 10
steps_per_episode = 25
build_steps = 50
plateau_rounds = 5      # stop a project after this many consecutive non-accepted rounds
wall_clock_minutes = 0  # 0 = unlimited
max_total_tokens = 0    # 0 = unlimited

[sandbox]
mode = 'restricted'     # 'restricted' or 'docker'
command_timeout_s = 120
output_cap_chars = 3000
memory_mb = 2048
docker_image = 'python:3.12-slim'

[gate]
require_coverage = false
max_coverage_drop = 0.5
require_lint = false    # ruff
require_types = false   # mypy
flaky_rerun = true
protected_globs = ['.git/**', '.autodev/**', 'gate.toml']
```

## 6. Ollama client (`llm.py`)

Define a protocol so tests can inject a fake:

```python
class LLMClient(Protocol):
    def chat(self, messages: list[dict], *, schema: dict | None = None) -> ChatResult: ...

@dataclass
class ChatResult:
    content: str
    prompt_tokens: int
    completion_tokens: int
    seconds: float
```

`OllamaClient` implementation details:

- Endpoint `POST {base_url}/api/chat` with body: `model`, `messages` (list of `{role, content}`), `stream: false`, `format` (a JSON Schema object, or the string `json` as a fallback if the server rejects the schema), and `options` (`temperature`, `num_ctx`, `num_predict`, `seed`).
- Response fields to read: `message.content`, `prompt_eval_count`, `eval_count`, `total_duration` (nanoseconds).
- `GET {base_url}/api/tags` lists local models. `ensure_model()` raises `ConfigError` with the text `Model not found. Run: ollama pull <model>` if it is missing.
- Use `urllib.request` only. Retry 3 times with exponential backoff (1s, 2s, 4s) on connection errors and HTTP 5xx. Do not retry on 4xx.
- Never log full prompts to stdout; write them to the transcript file only.

## 7. Agent protocol (`protocol.py`)

The model replies with exactly one JSON object per turn (the `format` schema enforces the envelope). This is deliberately simple so small models can follow it.

```json
{"thought": "short reasoning, max 300 chars", "action": "write_file", "path": "src/app.py", "content": "..."}
```

| action | required fields | behavior |
|---|---|---|
| `write_file` | `path`, `content` | Create or overwrite a whole file. Creates parent dirs. |
| `edit_file` | `path`, `old`, `new` | Replace `old` with `new`. `old` must occur exactly once, else return an error observation. |
| `read_file` | `path`, optional `start`, `end` (line numbers) | Return up to 6000 chars with a truncation marker. |
| `list_files` | none | Return tracked and untracked files, excluding `.git`, caches. |
| `search` | `pattern`, optional `path` | Regex search, return `file:line:text`, max 50 hits. |
| `run` | `cmd` | Run a command under the sandbox policy (section 8). |
| `finish` | `summary` | End the episode. |

Parsing and repair rules:

1. Strip markdown code fences if present.
2. If `json.loads` fails, extract the first balanced `{...}` block and retry.
3. If that fails, append a user message `Invalid JSON. Reply with ONE JSON object.` and continue the loop.
4. Unknown actions or missing fields produce an error **observation** (a message back to the model), never an exception.
5. After 3 consecutive format failures, abort the episode with reason `bad_format`.

## 8. Tools and sandbox (`tools.py`, `sandbox.py`)

### Path rules

- Resolve every path against the workspace. Reject any path whose resolved location is outside the workspace (this blocks `..` and symlink escapes).
- Reject writes to anything matching `protected_globs`.
- Cap written files at 200 KB.

### Command policy (mode `restricted`, the default)

- Parse with `shlex.split`. Do not use `shell=True`.
- The first token must be on the allowlist: `python`, `python3`, `pytest`, `ruff`, `mypy`, `ls`, `cat`, `head`, `tail`, `grep`, `wc`, `git`.
- `git` is limited to read-only subcommands: `status`, `diff`, `log`, `show`.
- A pipe `|` is allowed only between allowlisted commands. Implement it by chaining `subprocess.Popen` objects. Redirections (`>`, `>>`, `<`), `&&`, `;`, and backticks are rejected with a message telling the model to use `write_file`.
- Environment is scrubbed to `PATH`, `LANG`, `PYTHONDONTWRITEBYTECODE=1`, and `HOME` set to a temp dir. No tokens or user variables.
- On POSIX, apply `resource.setrlimit` in `preexec_fn`: CPU time, address space (`memory_mb`), file size (50 MB), and process count.
- Kill the process group on timeout. Return the last `output_cap_chars` characters plus the exit code.

### Docker mode (stretch, milestone 9)

`docker run --rm --network none --cpus 2 --memory 2g -v <repo>:/work -w /work <image> <cmd>`. Same allowlist applies before the command is sent to the container.

## 9. Episode loop (`agent.py`)

```
def run_episode(llm, tools, task, max_steps) -> EpisodeResult:
    messages = [system_prompt, user(task)]
    consecutive_bad = 0
    for step in range(max_steps):
        view = messages[:2] + messages[2:][-20:]        # bounded context
        reply = llm.chat(view, schema=ACTION_SCHEMA)
        messages.append(assistant(reply.content))
        action = parse(reply.content)                    # may fail
        if parse failed: consecutive_bad += 1; add nudge; if consecutive_bad == 3: abort; continue
        consecutive_bad = 0
        if action.name == 'finish': return success(summary)
        if same action+args as the previous 2 steps: add nudge 'You are repeating yourself. Try a different approach.'
        observation = tools.execute(action)              # never raises
        messages.append(user('OBSERVATION:\n' + observation))
    return failure('step_limit')
```

Record every message and every action to `transcripts/round-NNN.jsonl`. Track token counts and wall time per episode.

## 10. Orchestrator and gate

### Build phase

Run one episode with the build prompt (section 12) and `build_steps` steps. Then create the baseline commit with `git add -A && git commit --allow-empty`. Initialize the repo first with a `.gitignore` for `__pycache__/`, `.pytest_cache/`, `*.pyc`, `.coverage`.

### Improvement rounds

```
for round in range(next_round, rounds + 1):
    focus   = scheduler.pick(history, before_metrics)
    before  = metrics.collect(repo)
    result  = run_episode(... improve prompt with focus, before output, history ...)
    after   = metrics.collect(repo)
    verdict = gate.evaluate(before, after, repo)       # ACCEPTED / REJECTED / NO_CHANGE
    if ACCEPTED: git commit -m 'round N: <focus>'
    else:        git reset --hard HEAD && git clean -fd   # repo only
    memory.append(round record); update state.json
    if last plateau_rounds verdicts are all non-ACCEPTED: stop this project (reason: plateau)
```

### Focus areas (scheduler)

1. Fix failing tests or bugs (forced whenever the baseline has failures).
2. Add edge-case and error-path tests, fix what they reveal.
3. Add one useful feature that fits the goal, with tests.
4. Refactor for clarity, add type hints and docstrings, with unchanged behavior.
5. Improve error handling and input validation, with tests.
6. Improve performance or robustness of the weakest part.
7. Improve the README so every usage example is correct.

Rotate through them. Skip a focus that was rejected twice in a row. Never repeat an idea that appears in the rejected-summaries list.

### Metrics (`metrics.py`)

`Metrics` dataclass: `passed`, `failed`, `errors`, `test_names` (set of test function ids), `assert_count`, `coverage` (float or None), `lint_count` (None if disabled), `type_errors` (None if disabled), `raw_output` (tail of pytest output).

- Run `python -m pytest -q --no-header -p no:cacheprovider` and parse `N passed`, `N failed`, `N error`.
- Collect test names with `pytest --collect-only -q`.
- Count `assert` statements with the `ast` module across `tests/`.
- Coverage, ruff, and mypy only when enabled and installed.

### Gate rules (`gate.py`)

All **hard rules** must hold for ACCEPTED. The gate is plain code and reads files the agent cannot write (section 8 protected globs).

| Rule | Condition |
|---|---|
| G1 Changed | `git status --porcelain` is non-empty. Otherwise verdict is NO_CHANGE. |
| G2 No new failures | `after.failed + after.errors <= before.failed + before.errors`. |
| G3 No lost passes | `after.passed >= before.passed`. |
| G4 No removed tests | `before.test_names` is a subset of `after.test_names`. A rename counts as a removal. |
| G5 No weaker tests | `after.assert_count >= before.assert_count`. |
| G6 No skips | The diff adds none of: `pytest.mark.skip`, `pytest.skip(`, `xfail`, `skipif`. |
| G7 Coverage | If enabled: `after.coverage >= before.coverage - max_coverage_drop`. |
| G8 Static checks | If enabled: `lint_count` and `type_errors` do not increase. |
| G9 Protected files | The diff touches no path matching `protected_globs`. |
| G10 Not flaky | If `flaky_rerun`: run the tests a second time; both runs must pass equally. |

If any rule fails, the verdict is REJECTED and `reasons` lists every failed rule id. Always store `before` and `after` metrics in the log so progress can be plotted.

## 11. Memory, state, and report

`log.jsonl` record (one per round):

```json
{"round": 3, "ts": 1765000000.0, "focus": "Add one useful feature", "verdict": "ACCEPTED",
 "reasons": [], "before": {"passed": 12, "failed": 0}, "after": {"passed": 15, "failed": 0},
 "summary": "added export command", "steps": 14, "prompt_tokens": 52000,
 "completion_tokens": 6100, "seconds": 211.4, "git_sha": "abc1234"}
```

`state.json`: `{project, goal, built: bool, next_round: int, plateau_streak: int, rejected_summaries: [str]}`. Write it atomically (write temp file, then `os.replace`) after every round.

**History block for prompts:** the last 5 rounds, one line each (verdict, focus, summary under 150 chars), plus up to 10 rejected summaries under the heading `Ideas that already failed`.

**report.md** contains: goal, model, total rounds, accepted and rejected counts, a table of rounds (focus, verdict, reasons, passed before and after), a text sparkline or table of passed-tests over time, total tokens and wall time, and the top rejection reasons.

## 12. Prompts (`prompts.py`)

**System prompt (verbatim):**

```
You are an autonomous software engineer working inside a project directory.
Reply with exactly ONE JSON object per turn and nothing else.
Fields: thought (short), action (write_file|edit_file|read_file|list_files|search|run|finish),
plus the fields the action needs: path, content, old, new, pattern, cmd, summary.
Rules:
- write_file needs the COMPLETE file content. Prefer edit_file for small changes.
- Use Python and pytest. Tests live in tests/. Run `python -m pytest -q` after every change.
- Never delete, skip, or weaken tests to make them pass. Fix the code instead.
- Work only inside this directory. There is no network and no sudo.
- Call finish with a summary when the task is done and the tests pass.
```

**Build task:** `GOAL: {goal}` then: build the project from scratch with a clear package layout, pytest tests, and a README. Run the tests until they pass, then finish.

**Improve task:** include the goal, the note that the project already exists (use `list_files` and `read_file`), the latest pytest output, the history block, the `Ideas that already failed` list, and `This round's focus: {focus}`. End with: make ONE focused improvement, run the tests, then finish.

## 13. Milestones and acceptance criteria

| # | Deliverable | Acceptance criteria |
|---|---|---|
| M0 | Scaffold: `pyproject.toml`, package, CLI skeleton, `tests/` | `pip install -e .` works; `autodev --help` lists run, resume, report, doctor; `pytest` passes. |
| M1 | `llm.py` with `OllamaClient`, `ScriptedLLM` test double, fake Ollama HTTP server fixture | Tests cover success, retry on 500, no retry on 400, schema fallback to `json`, missing-model error. |
| M2 | `protocol.py` | Tests cover fenced JSON, JSON with prose around it, missing fields, unknown action, 3-strikes abort. |
| M3 | `tools.py` and `sandbox.py` | Tests cover path escape and symlink escape, protected-file writes, blocked commands and operators, pipe between allowed commands, timeout kill, output truncation, `edit_file` uniqueness. |
| M4 | `agent.py` | A `ScriptedLLM` script builds a hello-world project with a passing test; repetition nudge and step limit both tested. |
| M5 | `gitops.py`, `metrics.py`, `gate.py` | One test per rule G1 to G10 using fixture repos, including a test that deleting a test is rejected. |
| M6 | `memory.py`, `scheduler.py`, `orchestrator.py` | Scripted run shows one ACCEPTED and one REJECTED round with correct revert; killing and resuming continues at the right round; plateau stops a project; goals queue moves to the next project. |
| M7 | Full CLI, `report.py`, `config.py`, `doctor` | All subcommands work; report contains every section from section 11; config precedence is flags over file over defaults. |
| M8 | README, `docs/DECISIONS.md`, `examples/goals.toml`, real-Ollama smoke test | Smoke test (marked `ollama`, skipped by default) builds a tiny project and finishes at least one round. |
| M9 (stretch) | Docker sandbox, coverage, ruff, mypy metrics | Feature flags work and degrade gracefully when tools are missing. |

## 14. Testing strategy

- **Dependency injection:** everything that talks to a model takes an `LLMClient`. Tests pass `ScriptedLLM([...replies])`, which returns canned JSON actions in order and raises if the script runs out.
- **Fake Ollama server:** a `http.server` thread in `conftest.py` that answers `/api/chat` and `/api/tags`, so `OllamaClient` is tested without Ollama.
- **Fixture repos:** `tmp_path` repos with a known passing test suite, mutated per gate rule.
- **Markers:** `@pytest.mark.ollama` for tests that need a real server, skipped unless `--run-ollama` is passed.
- **Seed goals for manual trials:** a CLI todo app with JSON storage, an LRU cache library, a markdown-to-HTML converter, a tiny arithmetic expression parser, a SQLite-backed URL shortener.

## 15. Extensions after v1

1. **Research mode:** point autodev at an ML repo (for example a looped-transformer codebase). Add a protected eval harness the agent cannot edit, require several seeds, and accept a change only if the improvement beats a significance threshold. Reports then show reproduction rate and false-finding rate.
2. **Planner and critic split:** a larger model proposes the round plan and reviews diffs; a smaller model writes code.
3. **More languages:** pluggable runners for Node (`npm test`), Rust (`cargo test`), and Go (`go test`), each providing metrics and gate inputs.
4. **Parallel workers:** one `git worktree` per candidate change, run in parallel, keep the best.
5. **Native tool calling:** use Ollama's `tools` parameter and `message.tool_calls` for models that support it, behind a config flag.
6. **Best-of-N:** sample several episodes per round and keep the best passing result.

## 16. Risks and mitigations

| Risk | Mitigation |
|---|---|
| Small models emit bad JSON or loop | Schema-constrained `format`, repair rules, repetition nudge, 3-strike abort. |
| Agent games the metrics | Hard gate rules G4 to G6, protected files, flaky re-run. |
| Agent runs destructive commands | Allowlist, no shell, path confinement, resource limits, optional Docker. |
| Context overflow on long episodes | Keep system, task, and the last 20 messages; truncate observations. |
| Lost work on crash | Atomic state writes, logs outside the repo, resume command. |
| Endless low-value rounds | Plateau detection, wall-clock and token budgets. |

## 17. Definition of done

- [ ] All milestones M0 to M8 are complete and committed.
- [ ] `python -m pytest -q` passes offline in under 60 seconds.
- [ ] `autodev doctor` correctly reports a missing model and an unreachable server.
- [ ] A real run with a 7B or larger model on one seed goal produces a git history with at least one ACCEPTED round and a `report.md`.
- [ ] A deliberate attempt (in a test) to delete a test, add a skip, or write outside the workspace is blocked.
- [ ] README explains install, `ollama pull`, first run, config, and how to read the report.
