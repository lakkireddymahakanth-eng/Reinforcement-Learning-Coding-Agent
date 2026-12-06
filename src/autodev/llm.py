from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Protocol

from autodev.config import ConfigError, ModelConfig


@dataclass(frozen=True)
class ChatResult:
    content: str
    prompt_tokens: int = 0
    completion_tokens: int = 0
    seconds: float = 0.0


class LLMClient(Protocol):
    def chat(
        self,
        messages: list[dict[str, str]],
        *,
        schema: dict | None = None,
        temperature: float | None = None,
    ) -> ChatResult: ...


class TransformersClient:
    """Run a cached Hugging Face causal model directly; never downloads at runtime."""

    def __init__(self, config: ModelConfig):
        self.config = config
        try:
            import torch
            from transformers import (
                AutoModelForCausalLM,
                AutoTokenizer,
                StoppingCriteria,
                StoppingCriteriaList,
            )
        except ImportError as exc:
            raise ConfigError(
                "Local inference needs PyTorch and Transformers. Install with: "
                "python -m pip install -e \".[local]\""
            ) from exc
        try:
            self.tokenizer = AutoTokenizer.from_pretrained(
                config.model, local_files_only=config.local_files_only
            )
            base_model = AutoModelForCausalLM.from_pretrained(
                config.model,
                local_files_only=config.local_files_only,
                torch_dtype="auto",
                device_map="auto",
            )
            if config.adapter:
                try:
                    from peft import PeftModel
                except ImportError as exc:
                    raise ConfigError(
                        "Loading a LoRA adapter requires PEFT. Install with: "
                        "python -m pip install -e \".[rl]\""
                    ) from exc
                self.model = PeftModel.from_pretrained(
                    base_model,
                    config.adapter,
                    is_trainable=False,
                    local_files_only=config.local_files_only,
                )
            else:
                self.model = base_model
        except ConfigError:
            raise
        except (OSError, ValueError) as exc:
            raise ConfigError(
                f"Model '{config.model}' is not available in the local Hugging Face cache. "
                "Download it before running autodev, then use --model with its local path."
            ) from exc
        self._torch = torch
        self._stopping_criteria = StoppingCriteria
        self._stopping_criteria_list = StoppingCriteriaList

    def chat(
        self,
        messages: list[dict[str, str]],
        *,
        schema: dict | None = None,
        temperature: float | None = None,
    ) -> ChatResult:
        generation_temperature = (
            self.config.temperature if temperature is None else temperature
        )
        if generation_temperature < 0:
            raise ValueError("temperature must be non-negative.")
        if schema:
            messages = list(messages)
            messages[-1] = {
                **messages[-1],
                "content": messages[-1]["content"] + "\nReturn exactly one JSON object "
                "matching this schema:\n" + str(schema),
            }
        try:
            inputs = self.tokenizer.apply_chat_template(
                messages, add_generation_prompt=True, return_tensors="pt"
            )
        except (AttributeError, ValueError) as exc:
            raise ConfigError(
                f"Model '{self.config.model}' does not provide a usable chat template."
            ) from exc
        inputs = inputs.to(self.model.device)
        started = time.monotonic()
        deadline = started + self.config.timeout_s
        criteria_base = self._stopping_criteria

        class StopOnDeadline(criteria_base):  # type: ignore[valid-type,misc]
            def __init__(self):
                self.expired = False

            def __call__(self, input_ids, scores, **kwargs):
                self.expired = time.monotonic() >= deadline
                return self.expired

        stop = StopOnDeadline()
        with self._torch.inference_mode():
            output = self.model.generate(
                inputs,
                max_new_tokens=self.config.max_new_tokens,
                do_sample=generation_temperature > 0,
                temperature=max(generation_temperature, 1e-5),
                pad_token_id=self.tokenizer.eos_token_id,
                stopping_criteria=self._stopping_criteria_list([stop]),
            )
        elapsed = time.monotonic() - started
        if stop.expired:
            raise TimeoutError(f"Local model generation exceeded {self.config.timeout_s}s.")
        new_tokens = output[0, inputs.shape[-1]:]
        content = self.tokenizer.decode(new_tokens, skip_special_tokens=True)
        return ChatResult(
            content=content,
            prompt_tokens=int(inputs.shape[-1]),
            completion_tokens=int(new_tokens.shape[-1]),
            seconds=elapsed,
        )
