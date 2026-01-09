import json
import asyncio
import aiohttp
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
from common import Message


class Chat:
    """Chat module for GLM Client with message history support."""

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

    def _build_messages_payload(self) -> list[dict]:
        """Build the messages array for the API payload."""
        result = []
        if self.system_message:
            result.append(self.system_message.to_glm())
        for msg in self.messages:
            result.append(msg.to_glm())
        return result

    async def message(self, content: str, temperature: float = 1.0, max_tokens: int = 1024):
        """
        Send a message to the GLM API with full conversation history.

        Args:
            content (str): The message content to send.
            temperature (float, optional): Sampling temperature. Defaults to 1.0.
            max_tokens (int, optional): Maximum tokens in response. Defaults to 1024.

        Returns:
            async generator: Stream of response chunks.
        """
        # Add user message to history
        self.messages.append(Message(role="user", content=content))

        url = f"{self.client.config.base_url}/chat/completions"
        stream = self.client.config.is_stream
        json_as_fragment = self.client.config.json_as_fragment

        headers = {
            "Authorization": f"Bearer {self.client.api_key}",
            "Accept-Language": "en-US,en",
            "Content-Type": "application/json"
        }

        # GLM API uses lowercase model names
        model_name = self.client.model.lower()

        payload = {
            "model": model_name,
            "messages": self._build_messages_payload(),
            "temperature": temperature,
            "max_tokens": max_tokens,
            "stream": stream
        }

        print(f"[GLM CHAT] Requesting {self.client.model} (stream={stream}, history={len(self.messages)} msgs)...")
        print(f"[GLM CHAT] This is the CHAT module, NOT vision!")

        max_retries = 5
        last_error = None
        accumulated_response = ""
        accumulated_reasoning = ""

        for attempt in range(max_retries):
            try:
                async with aiohttp.ClientSession() as session:
                    async with session.post(url, json=payload, headers=headers) as response:
                        if response.status == 429:
                            if attempt < max_retries - 1:
                                wait_time = 5 * (attempt + 1)  # 5, 10, 15, 20s
                                print(f"[GLM] Rate limited. Retrying in {wait_time}s... (attempt {attempt + 1}/{max_retries})")
                                await asyncio.sleep(wait_time)
                                continue

                        # Handle errors with detailed message
                        if response.status >= 400:
                            error_body = await response.text()
                            try:
                                error_json = json.loads(error_body)
                                error_msg = error_json.get("error", {}).get("message", error_body)
                            except json.JSONDecodeError:
                                error_msg = error_body

                            print(f"[GLM] API Error {response.status}: {error_msg}")
                            response.raise_for_status()

                        if stream:
                            response_format = self.client.config.response_format

                            if response_format == "text":
                                async for line in response.content:
                                    line = line.decode('utf-8').strip()
                                    if line.startswith('data: '):
                                        data = line[6:]
                                        if data and data != '[DONE]':
                                            try:
                                                chunk = json.loads(data)
                                                delta = chunk.get("choices", [{}])[0].get("delta", {})
                                                if "reasoning_content" in delta:
                                                    accumulated_reasoning += delta["reasoning_content"]
                                                    yield delta["reasoning_content"]
                                                elif "content" in delta:
                                                    accumulated_response += delta["content"]
                                                    yield delta["content"]
                                            except json.JSONDecodeError:
                                                pass
                            elif json_as_fragment:
                                last_chunk = None
                                async for line in response.content:
                                    line = line.decode('utf-8').strip()
                                    if line.startswith('data: '):
                                        data = line[6:]
                                        if data and data != '[DONE]':
                                            try:
                                                chunk = json.loads(data)
                                                last_chunk = chunk
                                                delta = chunk.get("choices", [{}])[0].get("delta", {})
                                                if "content" in delta:
                                                    accumulated_response += delta["content"]
                                            except json.JSONDecodeError:
                                                pass
                                if last_chunk:
                                    last_chunk["choices"][0]["delta"]["content"] = accumulated_response
                                    yield last_chunk
                            else:
                                async for line in response.content:
                                    line = line.decode('utf-8').strip()
                                    if line.startswith('data: '):
                                        data = line[6:]
                                        if data and data != '[DONE]':
                                            try:
                                                chunk = json.loads(data)
                                                delta = chunk.get("choices", [{}])[0].get("delta", {})
                                                if "reasoning_content" in delta:
                                                    accumulated_reasoning += delta["reasoning_content"]
                                                if "content" in delta:
                                                    accumulated_response += delta["content"]
                                            except json.JSONDecodeError:
                                                pass
                                            yield data
                        else:
                            result = await response.json()
                            accumulated_response = result.get("choices", [{}])[0].get("message", {}).get("content", "")
                            yield result

                        # Add assistant response to history (with reasoning if present)
                        if accumulated_response or accumulated_reasoning:
                            self.messages.append(Message(
                                role="assistant",
                                content=accumulated_response,
                                reasoning=accumulated_reasoning
                            ))

                        return  # Success, exit retry loop

            except aiohttp.ClientResponseError as e:
                last_error = e
                if e.status == 429 and attempt < max_retries - 1:
                    wait_time = 5 * (attempt + 1)
                    print(f"[GLM] Rate limited. Retrying in {wait_time}s... (attempt {attempt + 1}/{max_retries})")
                    await asyncio.sleep(wait_time)
                else:
                    raise

        if last_error:
            raise last_error
