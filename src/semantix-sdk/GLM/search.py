import json
import asyncio
import aiohttp


class Search:
    """Web Search module for GLM Client."""

    def __init__(self, client):
        self.client = client

    async def query(
        self,
        search_query: str,
        engine: str = "search-prime",
        count: int = 10,
        domain_filter: str = None,
        recency_filter: str = None,
        request_id: str = None,
        user_id: str = None
    ) -> dict:
        """
        Search the web using GLM web search API.

        Args:
            search_query: The search query string
            engine: Search engine to use (default: search-prime)
            count: Number of results to return (default: 10, max: 25)
            domain_filter: Filter results to specific domain(s)
            recency_filter: Filter by recency - "oneDay", "oneWeek", "oneMonth", "oneYear"
            request_id: Optional request ID for tracking
            user_id: Optional user ID for tracking

        Returns:
            dict with search results:
            {
                "id": str,
                "created": int,
                "search_result": [
                    {
                        "title": str,
                        "content": str,
                        "link": str,
                        "media": str,
                        "icon": str,
                        "refer": str,
                        "publish_date": str
                    }
                ]
            }
        """
        api_url = f"{self.client.config.base_url}/web_search"

        headers = {
            "Authorization": f"Bearer {self.client.api_key}",
            "Content-Type": "application/json"
        }

        payload = {
            "search_engine": engine,
            "search_query": search_query,
            "count": min(count, 25)  # Max 25 results
        }

        # Add optional parameters
        if domain_filter:
            payload["search_domain_filter"] = domain_filter
        if recency_filter:
            payload["search_recency_filter"] = recency_filter
        if request_id:
            payload["request_id"] = request_id
        if user_id:
            payload["user_id"] = user_id

        print(f"[GLM] Web search: query='{search_query}', engine={engine}, count={count}")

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
                        result_count = len(result.get("search_result", []))
                        print(f"[GLM] Search completed: {result_count} results")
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
