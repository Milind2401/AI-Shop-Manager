import logging
from typing import List

logger = logging.getLogger(__name__)


class PromptSplitter:
    """Stub splitter removed LLM-based splitting. Returns the original input as a single command."""

    @classmethod
    def split(cls, user_input: str) -> List[str]:
        # Simple passthrough: no splitting performed
        return [user_input]


splitter = PromptSplitter()
