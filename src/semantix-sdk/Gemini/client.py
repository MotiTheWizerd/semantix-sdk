from .chat import Chat
from .config import Config
from .image import Image
from .tts import TTS
from  dotenv import load_dotenv
import os   
load_dotenv()  # Load environment variables from .env file


class Client:
    """Gemini API Client for interacting with Google's Gemini models."""

    def __init__(self, api_key: str = None, model: str = "gemini-2.0-flash", config: Config = None):
        """
        Initialize the Gemini Client.

        Args:
            api_key (str, optional): The API key for Google AI.
            model (str, optional): The model to use. Defaults to "gemini-2.0-flash".
            config (Config, optional): Configuration settings. Defaults to Config().
        """
        self.api_key = os.getenv("GEMINI_API_KEY") if api_key is None else api_key  
        self.model = model
        self.config = config or Config()

        # Initialize google-genai client
        # If no api_key provided, SDK reads from GEMINI_API_KEY or GOOGLE_API_KEY env var
        from google import genai
        if api_key:
            self._genai_client = genai.Client(api_key=api_key)
        else:
            self._genai_client = genai.Client()

        # Initialize modules
        self.chat = Chat(self)
        self.image = Image(self)
        self.tts = TTS(self)
