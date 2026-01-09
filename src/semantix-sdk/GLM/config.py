import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
from common import Config as BaseConfig


class Config(BaseConfig):
    """Configuration settings for GLM Client."""

    DEFAULT_BASE_URL = "https://api.z.ai/api/coding/paas/v4"

    def __init__(
        self,
        base_url: str = None,
        is_stream: bool = False,
        response_format: str = "json",
        json_as_fragment: bool = False
    ):
        """
        Initialize GLM configuration.

        Args:
            base_url (str): The base URL for the API endpoint.
            is_stream (bool): Enable streaming responses. Defaults to False.
            response_format (str): Response format, "text" or "json". Defaults to "json".
            json_as_fragment (bool): Parse JSON as fragment. Defaults to False.
        """
        super().__init__(
            base_url=base_url or self.DEFAULT_BASE_URL,
            is_stream=is_stream,
            response_format=response_format,
            json_as_fragment=json_as_fragment
        )
