from base64 import b64decode
from pathlib import Path

import pytest

from promptflow.contracts.multimedia import Image
from promptflow.core import Prompty

PNG_1PX = b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUBAScY42YAAAAASUVORK5CYII="
)

PROMPTY = """---
name: caption
model:
  api: chat
  parameters: {}
  configuration:
    type: openai
    model: sample
---
user:
{{ photo }}
"""


@pytest.mark.unittest
def test_prompty_infers_image_input_from_sample(tmp_path: Path):
    source = tmp_path / "caption.prompty"
    source.write_text(PROMPTY, encoding="utf-8")
    flow = Prompty.load(source=source, sample={"photo": Image(PNG_1PX), "title": "caption", "meta": {"k": 1}})
    assert flow._get_input_signature() == {
        "photo": {"type": "image"},
        "title": {"type": "string"},
        "meta": {"type": "object"},
    }
