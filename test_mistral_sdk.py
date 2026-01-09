#!/usr/bin/env python
"""Test Mistral SDK integration."""

import asyncio
import sys
sys.path.insert(0, "c:/projects/glm-api/src/semantix-sdk")

from Mistral import Client, Config


async def test_non_streaming():
    print("=== Testing Non-Streaming ===")
    client = Client(model="mistral-small-latest", config=Config(is_stream=False))

    async for response in client.chat.message("Say hello in exactly 5 words"):
        content = response["choices"][0]["message"]["content"]
        print(f"Response: {content}")


async def test_streaming():
    print("\n=== Testing Streaming ===")
    client = Client(model="mistral-small-latest", config=Config(is_stream=True))

    print("Response: ", end="")
    async for chunk in client.chat.message("Count from 1 to 5"):
        content = chunk["choices"][0]["delta"]["content"]
        print(content, end="", flush=True)
    print()


async def main():
    await test_non_streaming()
    await test_streaming()
    print("\n[OK] All tests passed!")


if __name__ == "__main__":
    asyncio.run(main())
