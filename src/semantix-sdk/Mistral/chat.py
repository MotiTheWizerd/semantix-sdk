import asyncio
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
from common import Message


class Chat:
    """Chat module for Mistral Client using the official SDK."""

    def __init__(self, client):
        self.client = client
        self.messages: list[Message] = []
        self.system_message: Message | None = None

    def set_system(self, content: str):
        """Set the system message."""
        self.system_message = Message(role="system", content=content)

    def clear(self):
        """Clear conversation history."""
        self.messages = []
        self.system_message = None

    def _build_messages_payload(self) -> list:
        """Build the messages array for the API payload."""
        result = []
        if self.system_message:
            result.append(self.system_message.to_mistral())
        for msg in self.messages:
            result.append(msg.to_mistral())
        return result

    async def message(self, content: str, temperature: float = 0.7, max_tokens: int = 1024):
        """
        Send a message to the Mistral API with full conversation history.

        Args:
            content (str): The message content to send.
            temperature (float, optional): Sampling temperature. Defaults to 0.7.
            max_tokens (int, optional): Maximum tokens in response. Defaults to 1024.

        Returns:
            async generator: Stream of response chunks.
        """
        stream = self.client.config.is_stream
        print(f"[Mistral CHAT] Requesting {self.client.model} (stream={stream}, history={len(self.messages)} msgs)...")

        # Add user message to our history
        self.messages.append(Message(role="user", content=content))

        max_retries = 5
        last_error = None
        accumulated_response = ""

        for attempt in range(max_retries):
            try:
                messages_payload = self._build_messages_payload()

                # Create fresh Mistral client for each request to avoid event loop issues
                # when used with Streamlit's asyncio.run() pattern
                from mistralai import Mistral
                mistral_client = Mistral(api_key=self.client.api_key)

                if stream:
                    # Streaming mode
                    response = await mistral_client.chat.stream_async(
                        model=self.client.model,
                        messages=messages_payload,
                        temperature=temperature,
                        max_tokens=max_tokens
                    )

                    response_format = self.client.config.response_format

                    async for chunk in response:
                        delta_content = chunk.data.choices[0].delta.content
                        if delta_content is not None:
                            accumulated_response += delta_content
                            if response_format == "text":
                                yield delta_content
                            else:
                                yield {
                                    "choices": [{
                                        "delta": {"content": delta_content}
                                    }]
                                }
                else:
                    # Non-streaming mode
                    response = await mistral_client.chat.complete_async(
                        model=self.client.model,
                        messages=messages_payload,
                        temperature=temperature,
                        max_tokens=max_tokens
                    )

                    accumulated_response = response.choices[0].message.content or ""

                    yield {
                        "choices": [{
                            "message": {"content": accumulated_response}
                        }]
                    }

                # Add assistant response to our history
                if accumulated_response:
                    self.messages.append(Message(
                        role="assistant",
                        content=accumulated_response
                    ))

                return  # Success

            except Exception as e:
                last_error = e
                print(f"[Mistral] Error: {e}")
                error_str = str(e).lower()
                if "429" in error_str or "rate" in error_str or "quota" in error_str:
                    if attempt < max_retries - 1:
                        wait_time = 5 * (attempt + 1)
                        print(f"[Mistral] Rate limited. Retrying in {wait_time}s... (attempt {attempt + 1}/{max_retries})")
                        await asyncio.sleep(wait_time)
                        continue
                raise

        if last_error:
            raise last_error
