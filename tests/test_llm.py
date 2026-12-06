import sys
import time
import types
from contextlib import nullcontext

import pytest

from autodev.config import ModelConfig
from autodev.llm import TransformersClient


class _Tensor:
    shape = (1, 3)

    def to(self, device):
        return self


class _Generated:
    def __getitem__(self, index):
        return _Tensor()


class _Tokenizer:
    eos_token_id = 0

    def apply_chat_template(self, messages, *, add_generation_prompt, return_tensors):
        assert add_generation_prompt is True
        assert return_tensors == "pt"
        return _Tensor()

    def decode(self, tokens, *, skip_special_tokens):
        assert skip_special_tokens is True
        return '{"action":"finish"}'


def _mock_local_stack(monkeypatch, *, sleep_s=0):
    load_options = []
    generation_options = []

    class Model:
        device = "cpu"

        def generate(self, inputs, **kwargs):
            generation_options.append(kwargs)
            time.sleep(sleep_s)
            for criterion in kwargs["stopping_criteria"]:
                criterion(None, None)
            return _Generated()

    class TokenizerLoader:
        @staticmethod
        def from_pretrained(model, **kwargs):
            load_options.append(kwargs)
            return _Tokenizer()

    class ModelLoader:
        @staticmethod
        def from_pretrained(model, **kwargs):
            load_options.append(kwargs)
            return Model()

    class StoppingCriteria:
        pass

    torch = types.ModuleType("torch")
    torch.inference_mode = nullcontext
    transformers = types.ModuleType("transformers")
    transformers.AutoTokenizer = TokenizerLoader
    transformers.AutoModelForCausalLM = ModelLoader
    transformers.StoppingCriteria = StoppingCriteria
    transformers.StoppingCriteriaList = list
    monkeypatch.setitem(sys.modules, "torch", torch)
    monkeypatch.setitem(sys.modules, "transformers", transformers)
    return load_options, generation_options


def test_transformers_client_loads_cached_model_and_generates(monkeypatch):
    options, generations = _mock_local_stack(monkeypatch)
    client = TransformersClient(ModelConfig(model="local-model"))
    result = client.chat(
        [{"role": "user", "content": "build"}],
        schema={"type": "object"},
        temperature=0.4,
    )
    assert result.content == '{"action":"finish"}'
    assert result.prompt_tokens == 3 and result.completion_tokens == 3
    assert len(options) == 2
    assert all(item["local_files_only"] is True for item in options)
    assert generations[0]["temperature"] == 0.4


def test_transformers_client_enforces_generation_timeout(monkeypatch):
    _mock_local_stack(monkeypatch, sleep_s=0.02)
    client = TransformersClient(ModelConfig(model="local-model", timeout_s=0.005))
    with pytest.raises(TimeoutError, match="exceeded"):
        client.chat([{"role": "user", "content": "build"}])
