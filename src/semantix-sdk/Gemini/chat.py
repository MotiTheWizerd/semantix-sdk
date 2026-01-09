import asyncio
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
from common import Message


class Chat:
    """Chat module for Gemini Client using the chats API."""

    def __init__(self, client):
        self.client = client
        self.messages: list[Message] = []
        self.system_message: Message | None = None
        self._gemini_chat = None  # Lazy initialized

    def set_system(self, content: str):
        """Set the system message."""
        self.system_message = Message(role="system", content=content)
        # Reset chat session when system message changes
        self._gemini_chat = None

    def clear(self):
        """Clear conversation history."""
        self.messages = []
        self.system_message = None
        self._gemini_chat = None

    def _get_config(self, temperature: float, max_tokens: int):
        """Build GenerateContentConfig with thinking support."""
        from google.genai import types

        config_kwargs = {
            "temperature": temperature,
            "max_output_tokens": max_tokens,
        }

        # Add system instruction if set
        if self.system_message:
            config_kwargs["system_instruction"] = self.system_message.content

        # Add thinking config
        thinking_budget = self.client.config.thinking_budget
        if thinking_budget != 0:
            config_kwargs["thinking_config"] = types.ThinkingConfig(
                thinking_budget=thinking_budget,
                include_thoughts=True  # Required to get thinking content in response
            )

        return types.GenerateContentConfig(**config_kwargs)

    async def _ensure_chat(self, config):
        """Ensure chat session exists, create if needed."""
        if self._gemini_chat is None:
            genai_client = self.client._genai_client
            self._gemini_chat = genai_client.aio.chats.create(
                model=self.client.model,
                config=config
            )
        return self._gemini_chat

    async def message(self, content: str, temperature: float = 1.0, max_tokens: int = 1024):
        """
        Send a message to the Gemini API with full conversation history.

        Args:
            content (str): The message content to send.
            temperature (float, optional): Sampling temperature. Defaults to 1.0.
            max_tokens (int, optional): Maximum tokens in response. Defaults to 1024.

        Returns:
            async generator: Stream of response chunks.
        """
        stream = self.client.config.is_stream
        print(f"[Gemini CHAT] Requesting {self.client.model} (stream={stream}, history={len(self.messages)} msgs)...")

        # Add user message to our history
        self.messages.append(Message(role="user", content=content))

        max_retries = 5
        last_error = None
        accumulated_response = ""
        accumulated_reasoning = ""

        for attempt in range(max_retries):
            try:
                config = self._get_config(temperature, max_tokens)
                chat = await self._ensure_chat(config)

                if stream:
                    # Streaming mode
                    response_stream = await chat.send_message_stream(content)
                    response_format = self.client.config.response_format

                    async for chunk in response_stream:
                        # Check for thinking content
                        if hasattr(chunk, 'candidates') and chunk.candidates:
                            for part in chunk.candidates[0].content.parts:
                                if hasattr(part, 'thought') and part.thought:
                                    # This is thinking content
                                    if hasattr(part, 'text') and part.text:
                                        accumulated_reasoning += part.text
                                elif hasattr(part, 'text') and part.text:
                                    # Regular content
                                    accumulated_response += part.text
                                    if response_format == "text":
                                        yield part.text
                                    else:
                                        yield {
                                            "choices": [{
                                                "delta": {"content": part.text}
                                            }]
                                        }
                        elif hasattr(chunk, 'text') and chunk.text:
                            accumulated_response += chunk.text
                            if response_format == "text":
                                yield chunk.text
                            else:
                                yield {
                                    "choices": [{
                                        "delta": {"content": chunk.text}
                                    }]
                                }
                else:
                    # Non-streaming mode
                    response = await chat.send_message(content)

                    # Extract thinking and response
                    if hasattr(response, 'candidates') and response.candidates:
                        for part in response.candidates[0].content.parts:
                            if hasattr(part, 'thought') and part.thought:
                                if hasattr(part, 'text') and part.text:
                                    accumulated_reasoning += part.text
                            elif hasattr(part, 'text') and part.text:
                                accumulated_response += part.text

                    # Fallback to .text if parts parsing didn't work
                    if not accumulated_response and hasattr(response, 'text'):
                        accumulated_response = response.text

                    yield {
                        "choices": [{
                            "message": {
                                "content": accumulated_response,
                                "reasoning_content": accumulated_reasoning if accumulated_reasoning else None
                            }
                        }]
                    }

                # Add assistant response to our history
                if accumulated_response or accumulated_reasoning:
                    self.messages.append(Message(
                        role="assistant",
                        content=accumulated_response,
                        reasoning=accumulated_reasoning
                    ))

                return  # Success

            except Exception as e:
                last_error = e
                print(f"[Gemini] Error: {e}")
                error_str = str(e).lower()
                if "429" in error_str or "rate" in error_str or "quota" in error_str:
                    if attempt < max_retries - 1:
                        wait_time = 5 * (attempt + 1)
                        print(f"[Gemini] Rate limited. Retrying in {wait_time}s... (attempt {attempt + 1}/{max_retries})")
                        await asyncio.sleep(wait_time)
                        # Reset chat on retry
                        self._gemini_chat = None
                        continue
                raise

        if last_error:
            raise last_error
