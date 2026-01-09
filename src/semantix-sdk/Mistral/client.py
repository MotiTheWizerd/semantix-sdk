from .chat import Chat
from .config import Config
from dotenv import load_dotenv
import os
load_dotenv()


class Client:
    """Mistral API Client for interacting with Mistral models."""

    def __init__(self, api_key: str = None, model: str = "mistral-small-latest", config: Config = None):
        """
        Initialize the Mistral Client.

        Args:
            api_key (str, optional): The API key for Mistral AI.
            model (str, optional): The model to use. Defaults to "mistral-small-latest".
            config (Config, optional): Configuration settings. Defaults to Config().
        """
        self.api_key = api_key or os.getenv("MISTRAL_API_KEY")
        self.model = model
        self.config = config or Config()

        # Initialize official Mistral SDK
        from mistralai import Mistral
        self._mistral_client = Mistral(api_key=self.api_key)

        # Initialize modules
        self.chat = Chat(self)
