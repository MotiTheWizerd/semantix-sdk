import sys
sys.path.insert(0, "c:/projects/glm-api/src/semantix-sdk")
from GLM import Client, Config
import asyncio


async def main():
    client = Client(
        api_key="aaa40df3ad354a00a516cad9d0bb5cdb.CYSCyGYeBeZE25Xz",
        model="GLM-4.5-Flash",
        config=Config(is_stream=True, response_format="text")
    )

    # Set system message
    client.chat.set_system("You are a helpful assistant. Keep responses brief.")

    # First message
    print("\n--- Turn 1 ---")
    print("User: My name is Alex.")
    response1 = ""
    async for chunk in client.chat.message("My name is Alex."):
        response1 += chunk
        print(chunk, end="", flush=True)
    print()

    # Second message - tests if history is preserved
    print("\n--- Turn 2 ---")
    print("User: What is my name?")
    response2 = ""
    async for chunk in client.chat.message("What is my name?"):
        response2 += chunk
        print(chunk, end="", flush=True)
    print()

    # Show message history
    print("\n--- Message History ---")
    for i, msg in enumerate(client.chat.messages):
        print(f"{i+1}. [{msg.role}]: {msg.content[:80]}...")

    print(f"\nTotal messages in history: {len(client.chat.messages)}")


if __name__ == "__main__":
    asyncio.run(main())
