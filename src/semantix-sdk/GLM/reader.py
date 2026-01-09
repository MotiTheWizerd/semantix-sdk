import json
import asyncio
import aiohttp


class Reader:
    """Web Reader module for GLM Client - reads and parses web page content."""

    def __init__(self, client):
        self.client = client

    async def read(
        self,
        url: str,
        return_format: str = None,
        use_cache: bool = True,
        keep_images: bool = False,
        summarize: bool = False
    ) -> dict:
        """
        Read and parse content from a URL.

        Args:
            url: The URL to read and parse
            return_format: Optional return format preference
            use_cache: Whether to use cached results (default: True)
            keep_images: Whether to retain images in output (default: False)
            summarize: Whether to return a summary (default: False)

        Returns:
            dict with reader result:
            {
                "id": str,
                "created": int,
                "request_id": str,
                "model": str,
                "reader_result": {
                    "content": str,      # The main page content
                    "description": str,  # Page description
                    "title": str,        # Page title
                    "url": str,          # Original URL
                    "external": {...},   # External resources
                    "metadata": {        # Page metadata
                        "keywords": str,
                        "viewport": str,
                        "description": str,
                        ...
                    }
                }
            }
        """
        api_url = f"{self.client.config.base_url}/reader"

        headers = {
            "Authorization": f"Bearer {self.client.api_key}",
            "Content-Type": "application/json"
        }

        payload = {"url": url}

        # Add optional parameters if provided
        if return_format:
            payload["return_format"] = return_format
        if not use_cache:
            payload["use_cache"] = False
        if keep_images:
            payload["keep_images"] = True
        if summarize:
            payload["summarize"] = True

        print(f"[GLM] Reader request: url={url[:50]}...")

        max_retries = 5
        last_error = None

        for attempt in range(max_retries):
            try:
                async with aiohttp.ClientSession() as session:
                    async with session.post(api_url, json=payload, headers=headers) as response:
                        if response.status == 429:
                            if attempt < max_retries - 1:
                                wait_time = 5 * (attempt + 1)
                                print(f"[GLM] Rate limited. Retrying in {wait_time}s... (attempt {attempt + 1}/{max_retries})")
                                await asyncio.sleep(wait_time)
                                continue

                        if response.status >= 400:
                            error_body = await response.text()
                            print(f"[GLM] Raw error response: {error_body}")
                            try:
                                error_json = json.loads(error_body)
                                error_msg = error_json.get("error", {}).get("message", error_body)
                            except json.JSONDecodeError:
                                error_msg = error_body
                            raise Exception(f"GLM API Error: {error_msg}")

                        result = await response.json()
                        reader_result = result.get("reader_result", {})
                        content_len = len(reader_result.get("content", ""))
                        title = reader_result.get("title", "No title")
                        print(f"[GLM] Reader completed: '{title}' ({content_len} chars)")
                        return result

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
