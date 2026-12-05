"""Embedding settings that cannot work are refused at start, not on the first search."""

import pytest

from core_api.settings import Settings


def test_an_embeddings_endpoint_without_a_key_is_refused() -> None:
    with pytest.raises(ValueError, match="OPENAI_API_KEY"):
        Settings(embeddings_base_url="https://api.openai.com/v1")
