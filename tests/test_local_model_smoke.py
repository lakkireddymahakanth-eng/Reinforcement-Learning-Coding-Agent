import os

import pytest

from autodev.config import ModelConfig
from autodev.llm import TransformersClient
from autodev.protocol import ACTION_SCHEMA, parse_action


@pytest.mark.local_model
def test_cached_local_model_returns_protocol_action():
    model = os.environ.get("AUTODEV_TEST_MODEL")
    if not model:
        pytest.skip("Set AUTODEV_TEST_MODEL to a locally cached model or directory.")
    client = TransformersClient(ModelConfig(model=model, max_new_tokens=128, timeout_s=120))
    result = client.chat(
        [
            {
                "role": "system",
                "content": "Return exactly one JSON object with thought, action, summary.",
            },
            {
                "role": "user",
                "content": 'Return {"thought":"ok","action":"finish","summary":"smoke"}.',
            },
        ],
        schema=ACTION_SCHEMA,
    )
    assert parse_action(result.content).name == "finish"
