from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path
from typing import Any

from autodev.config import SandboxConfig
from autodev.prompts import SYSTEM_PROMPT
from autodev.protocol import ProtocolError, parse_action
from autodev.sandbox import ensure_docker_ready
from rl.env import CodingEnvironment
from rl.tasks.registry import DEFAULT_TASK_ROOT


def build_training_rows(limit: int = 0) -> list[dict[str, Any]]:
    manifest_path = DEFAULT_TASK_ROOT / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    rows = []
    for task in manifest["tasks"]:
        if task.get("split") != "train":
            continue
        prompt = (
            DEFAULT_TASK_ROOT / "train" / task["task_id"] / "prompt.md"
        ).read_text(encoding="utf-8")
        task_dir = DEFAULT_TASK_ROOT / "train" / task["task_id"]
        visible_context = []
        for folder in ("starter", "visible_tests"):
            for path in sorted((task_dir / folder).rglob("*")):
                if path.is_file() and not {
                    "__pycache__",
                    ".pytest_cache",
                }.intersection(path.parts) and path.suffix != ".pyc":
                    relative = path.relative_to(task_dir).as_posix()
                    visible_context.append(
                        f"--- {relative} ---\n{path.read_text(encoding='utf-8')}"
                    )
        rows.append(
            {
                "task_id": task["task_id"],
                "prompt": [
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {
                        "role": "user",
                        "content": prompt
                        + "\n\nVisible starter files and tests:\n"
                        + "\n\n".join(visible_context),
                    },
                ],
            }
        )
    if limit:
        rows = rows[:limit]
    return rows


def completion_text(completion: Any) -> str:
    if isinstance(completion, str):
        return completion
    if isinstance(completion, dict):
        content = completion.get("content")
        if isinstance(content, str):
            return content
    if isinstance(completion, list):
        for message in reversed(completion):
            if isinstance(message, dict):
                content = message.get("content")
                if isinstance(content, str):
                    return content
    raise ValueError("Trainer returned a completion with no text content.")


def make_reward_function(
    *,
    docker_image: str = "autodev-sandbox:latest",
    sandbox_mode: str = "docker",
    timeout: int = 120,
    max_steps: int = 2,
    trajectory_path: Path | None = None,
    metrics_path: Path | None = None,
):
    env = CodingEnvironment(
        sandbox_config=SandboxConfig(
            mode=sandbox_mode,
            command_timeout_s=timeout,
            docker_image=docker_image,
        ),
        trajectory_path=trajectory_path,
        max_steps=max_steps,
    )

    def reward_function(
        prompts: list[Any],
        completions: list[Any],
        task_id: list[str] | str,
        **_: Any,
    ) -> list[float]:
        task_ids = [task_id] * len(completions) if isinstance(task_id, str) else task_id
        if len(task_ids) != len(completions):
            raise ValueError("Trainer task_id and completion batch sizes differ.")
        rewards = []
        for current_task, completion in zip(task_ids, completions, strict=True):
            try:
                action = parse_action(completion_text(completion))
            except ProtocolError:
                rewards.append(0.0)
                if metrics_path is not None:
                    _append_metric(metrics_path, current_task, 0.0)
                continue
            env.reset(current_task, split="train")
            _, reward, terminated, truncated, _ = env.step(action)
            if not terminated and not truncated:
                _, reward, terminated, truncated, _ = env.step(
                    {
                        "thought": "Submit the generated change.",
                        "action": "finish",
                        "summary": "Evaluate the generated change.",
                    }
                )
            if not terminated and not truncated:
                raise RuntimeError("Reward environment did not finish within its step limit.")
            rewards.append(float(reward))
            if metrics_path is not None:
                _append_metric(metrics_path, current_task, float(reward))
        return rewards

    return reward_function, env


def _append_metric(path: Path, task_id: str, reward: float) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as stream:
        stream.write(
            json.dumps(
                {"task_id": task_id, "reward": reward, "time": time.time()},
                sort_keys=True,
            )
            + "\n"
        )


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Fine-tune a local coding model with GRPO and hidden-test rewards."
    )
    parser.add_argument("--model", default="deepseek-ai/deepseek-coder-1.3b-instruct")
    parser.add_argument("--output-dir", type=Path, default=Path("checkpoints/grpo"))
    parser.add_argument("--docker-image", default="autodev-sandbox:latest")
    parser.add_argument("--limit", type=int, default=0)
    parser.add_argument("--epochs", type=float, default=1.0)
    parser.add_argument("--learning-rate", type=float, default=1e-5)
    parser.add_argument("--num-generations", type=int, default=4)
    parser.add_argument("--batch-size", type=int, default=1)
    parser.add_argument("--gradient-accumulation-steps", type=int, default=4)
    parser.add_argument("--max-prompt-length", type=int, default=1024)
    parser.add_argument("--max-completion-length", type=int, default=2048)
    parser.add_argument("--timeout", type=int, default=120)
    parser.add_argument("--seed", type=int, default=2026)
    parser.add_argument("--gpu-cost-per-hour", type=float)
    parser.add_argument("--save-steps", type=int, default=50)
    parser.add_argument("--dry-run", action="store_true")
    return parser


def train(args: argparse.Namespace) -> Path:
    if args.limit < 0:
        raise ValueError("--limit cannot be negative.")
    if args.num_generations < 2:
        raise ValueError("--num-generations must be at least 2 for GRPO.")
    if (
        args.batch_size < 1
        or args.gradient_accumulation_steps < 1
        or args.save_steps < 1
        or args.epochs <= 0
    ):
        raise ValueError("Batch size, accumulation, save steps, and epochs must be positive.")
    if args.gpu_cost_per_hour is not None and args.gpu_cost_per_hour < 0:
        raise ValueError("--gpu-cost-per-hour cannot be negative.")
    rows = build_training_rows(args.limit)
    if not rows:
        raise ValueError("No training tasks were found.")
    output_dir: Path = Path(args.output_dir)
    if args.dry_run:
        print(f"Validated {len(rows)} training-only prompts.")
        return output_dir

    ensure_docker_ready(args.docker_image)
    import torch
    from datasets import Dataset
    from peft import LoraConfig, TaskType
    from transformers import (
        AutoModelForCausalLM,
        AutoTokenizer,
        BitsAndBytesConfig,
    )
    from trl import GRPOConfig, GRPOTrainer

    if not torch.cuda.is_available():
        raise RuntimeError("GRPO training requires a CUDA-capable GPU.")
    if args.batch_size * args.gradient_accumulation_steps % args.num_generations:
        raise ValueError(
            "batch-size × gradient-accumulation-steps must be divisible by "
            "--num-generations."
        )
    torch.manual_seed(args.seed)
    torch.cuda.manual_seed_all(args.seed)
    output_dir.mkdir(parents=True, exist_ok=True)
    metrics_path = output_dir / "training_metrics.jsonl"
    resource_path = output_dir / "resources.json"
    dtype = torch.bfloat16 if torch.cuda.is_bf16_supported() else torch.float16
    quantization = BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_quant_type="nf4",
        bnb_4bit_use_double_quant=True,
        bnb_4bit_compute_dtype=dtype,
    )
    tokenizer = AutoTokenizer.from_pretrained(
        args.model,
        local_files_only=True,
        use_fast=True,
    )
    tokenizer.padding_side = "left"
    model = AutoModelForCausalLM.from_pretrained(
        args.model,
        local_files_only=True,
        device_map="auto",
        torch_dtype=dtype,
        quantization_config=quantization,
    )
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token
    model.config.pad_token_id = tokenizer.pad_token_id
    model.config.use_cache = False
    lora = LoraConfig(
        task_type=TaskType.CAUSAL_LM,
        r=16,
        lora_alpha=32,
        lora_dropout=0.05,
        target_modules=[
            "q_proj",
            "k_proj",
            "v_proj",
            "o_proj",
            "gate_proj",
            "up_proj",
            "down_proj",
        ],
    )
    dataset = Dataset.from_list(rows)
    reward_function, env = make_reward_function(
        docker_image=args.docker_image,
        timeout=args.timeout,
        trajectory_path=output_dir / "trajectories.jsonl",
        metrics_path=metrics_path,
    )
    metrics_path.write_text("", encoding="utf-8")
    (output_dir / "trajectories.jsonl").write_text("", encoding="utf-8")
    config = GRPOConfig(
        output_dir=str(output_dir),
        learning_rate=args.learning_rate,
        num_train_epochs=args.epochs,
        per_device_train_batch_size=args.batch_size,
        gradient_accumulation_steps=args.gradient_accumulation_steps,
        num_generations=args.num_generations,
        max_prompt_length=args.max_prompt_length,
        max_completion_length=args.max_completion_length,
        logging_steps=1,
        save_steps=args.save_steps,
        save_total_limit=3,
        report_to=["tensorboard"],
        seed=args.seed,
        gradient_checkpointing=True,
        bf16=dtype == torch.bfloat16,
        fp16=dtype == torch.float16,
    )
    trainer = GRPOTrainer(
        model=model,
        reward_funcs=reward_function,
        args=config,
        train_dataset=dataset,
        processing_class=tokenizer,
        peft_config=lora,
    )
    started = time.monotonic()
    gpu_available = torch.cuda.is_available()
    run_status = "failed"
    try:
        trainer.train()
        final_adapter: Path = output_dir / "final"
        trainer.save_model(str(final_adapter))
        tokenizer.save_pretrained(final_adapter)
        run_status = "completed"
    finally:
        env.close()
        elapsed = time.monotonic() - started
        gpu_hours = elapsed / 3600 if gpu_available else 0.0
        resources = {
            "status": run_status,
            "wall_seconds": elapsed,
            "gpu_hours": gpu_hours,
            "gpu_cost_per_hour": args.gpu_cost_per_hour,
            "estimated_gpu_cost": (
                gpu_hours * args.gpu_cost_per_hour
                if args.gpu_cost_per_hour is not None
                else None
            ),
            "seed": args.seed,
            "training_tasks": len(rows),
        }
        resource_path.write_text(
            json.dumps(resources, indent=2, sort_keys=True) + "\n",
            encoding="utf-8",
        )
    return final_adapter


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        result = train(args)
        if args.dry_run:
            return 0
        print(f"Saved final LoRA adapter: {result}")
        return 0
    except (ImportError, OSError, RuntimeError, ValueError) as exc:
        print(f"autodev GRPO training: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
