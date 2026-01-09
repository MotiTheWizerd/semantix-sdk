import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
from common import Config as BaseConfig


class Config(BaseConfig):
    """Configuration settings for Gemini Client."""

    def __init__(
        self,
        is_stream: bool = False,
        response_format: str = "json",
        json_as_fragment: bool = False,
        thinking_budget: int = 0
    ):
        """
        Initialize Gemini configuration.

        Args:
            is_stream (bool): Enable streaming responses. Defaults to False.
            response_format (str): Response format, "text" or "json". Defaults to "json".
            json_as_fragment (bool): Parse JSON as fragment. Defaults to False.
            thinking_budget (int): Thinking token budget.
                0 = off (default), -1 = dynamic (model decides), 1-24576 = fixed budget.
        """
        # Gemini uses SDK, no base_url needed
        super().__init__(
            base_url=None,
            is_stream=is_stream,
            response_format=response_format,
            json_as_fragment=json_as_fragment
        )
        self.thinking_budget = thinking_budget
