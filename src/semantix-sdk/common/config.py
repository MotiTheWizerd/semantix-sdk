class Config:
    """Base configuration settings for SDK clients."""

    def __init__(
        self,
        base_url: str = None,
        is_stream: bool = False,
        response_format: str = "json",
        json_as_fragment: bool = False
    ):
        """
        Initialize base configuration.

        Args:
            base_url (str): The base URL for the API endpoint.
            is_stream (bool): Enable streaming responses. Defaults to False.
            response_format (str): Response format, "text" or "json". Defaults to "json".
            json_as_fragment (bool): Parse JSON as fragment. Defaults to False.
        """
        self.base_url = base_url
        self.is_stream = is_stream
        self.response_format = response_format
        self.json_as_fragment = json_as_fragment
