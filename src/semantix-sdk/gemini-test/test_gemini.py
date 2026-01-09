import asyncio
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from Gemini import Client, Config
from dotenv import load_dotenv
import os   
load_dotenv()  # Load environment variables from .env file

async def test_chat_non_streaming():
    """Test non-streaming chat."""
    print("=" * 50)
    print("Test 1: Non-streaming chat")
    print("=" * 50)

    config = Config(is_stream=False, response_format="json")
    client = Client( model="gemini-2.5-flash", config=config)

    async for result in client.chat.message("Say hello in 3 words"):
        content = result.get("choices", [{}])[0].get("message", {}).get("content", "")
        print(f"Response: {content}")

    print(f"History: {len(client.chat.messages)} messages")
    print()


async def test_chat_streaming():
    """Test streaming chat."""
    print("=" * 50)
    print("Test 2: Streaming chat")
    print("=" * 50)

    config = Config(is_stream=True, response_format="text")
    client = Client(model="gemini-2.5-flash", config=config)

    print("Response: ", end="")
    async for chunk in client.chat.message("Count from 1 to 5"):
        print(chunk, end="", flush=True)
    print()

    print(f"History: {len(client.chat.messages)} messages")
    print()


async def test_system_message():
    """Test system message."""
    print("=" * 50)
    print("Test 3: System message")
    print("=" * 50)

    config = Config(is_stream=False, response_format="json")
    client = Client(model="gemini-2.5-flash", config=config)

    client.chat.set_system("You are a pirate. Always respond like a pirate.")

    async for result in client.chat.message("Hello, how are you?"):
        content = result.get("choices", [{}])[0].get("message", {}).get("content", "")
        print(f"Response: {content}")
    print()


async def test_conversation():
    """Test multi-turn conversation."""
    print("=" * 50)
    print("Test 4: Multi-turn conversation")
    print("=" * 50)

    config = Config(is_stream=False, response_format="json")
    client = Client(model="gemini-2.5-flash", config=config)

    # First message
    async for result in client.chat.message("My name is Bob"):
        content = result.get("choices", [{}])[0].get("message", {}).get("content", "")
        print(f"User: My name is Bob")
        print(f"Assistant: {content}")

    # Second message (should remember name)
    async for result in client.chat.message("What is my name?"):
        content = result.get("choices", [{}])[0].get("message", {}).get("content", "")
        print(f"User: What is my name?")
        print(f"Assistant: {content}")

    print(f"History: {len(client.chat.messages)} messages")
    print()


async def test_thinking():
    """Test thinking/reasoning with dynamic budget."""
    print("=" * 50)
    print("Test 5: Thinking (dynamic budget)")
    print("=" * 50)

    # Enable dynamic thinking with thinking_budget=-1
    config = Config(is_stream=False, response_format="json", thinking_budget=-1)
    client = Client( model="gemini-2.5-flash", config=config)

    async for result in client.chat.message("What is 15 * 27? Think step by step."):
        msg = result.get("choices", [{}])[0].get("message", {})
        content = msg.get("content", "")
        reasoning = msg.get("reasoning_content", "")

        if reasoning:
            print(f"Thinking: {reasoning[:200]}..." if len(reasoning) > 200 else f"Thinking: {reasoning}")
        print(f"Response: {content}")

    # Check message history has reasoning
    last_msg = client.chat.messages[-1]
    print(f"Message.reasoning populated: {bool(last_msg.reasoning)}")
    print()


async def main():
    print("\nGemini SDK Test Suite")
    print("=" * 50)
    print("NOTE: Replace YOUR_API_KEY with your actual Gemini API key")
    print("=" * 50)
    print()

    # Run all tests
    await test_chat_non_streaming()
    await test_chat_streaming()
    await test_system_message()
    await test_conversation()
    await test_thinking()

    print("Done.")


if __name__ == "__main__":
    asyncio.run(main())
