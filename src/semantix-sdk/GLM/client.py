import os
from dotenv import load_dotenv

from .chat import Chat
from .config import Config
from .image import Image
from .transcript import Transcript
from .search import Search
from .reader import Reader

load_dotenv()


class Client:
    """GLM API Client for interacting with GLM models."""

    def __init__(self, api_key: str = None, model: str = "glm-4.5-flash", config: Config = None):
        """
        Initialize the GLM Client.

        Args:
            api_key (str, optional): The API key for authentication. If not provided, reads from GLM_API_KEY env var.
            model (str, optional): The model to use. Defaults to "glm-4.5-flash".
            config (Config, optional): Configuration settings. Defaults to Config().
        """
        self.api_key = api_key or os.environ.get("GLM_API_KEY")
        self.model = model
        self.config = config or Config()
        self.chat = Chat(self)
        self.image = Image(self)
        self.transcript = Transcript(self)
        self.search = Search(self)
        self.reader = Reader(self)
