import sys
sys.path.insert(0, "c:/projects/glm-api/src/semantix-sdk")
from GLM import Client, Config
import asyncio
import json as json_module
from rich.console import Console
from rich.panel import Panel
from rich.live import Live
from rich.markdown import Markdown
from rich.text import Text

console = Console()


async def describe_image(client, prompt, url=None, file=None, thinking=False):
    """Describe an image with streaming output."""
    reasoning_text = ""
    message_text = ""

    with Live(console=console, refresh_per_second=15) as live:
        async for chunk in client.image.describe(prompt, url=url, file=file, thinking=thinking):
            try:
                data = json_module.loads(chunk) if isinstance(chunk, str) else chunk

                # Handle both streaming (delta) and non-streaming (message) responses
                if client.config.is_stream:
                    delta = data.get("choices", [{}])[0].get("delta", {})
                    if "reasoning_content" in delta and delta["reasoning_content"]:
                        reasoning_text += delta["reasoning_content"]
                    elif "content" in delta and delta["content"]:
                        message_text += delta["content"]
                else:
                    message = data.get("choices", [{}])[0].get("message", {})
                    message_text = message.get("content", "")
                    reasoning_text = message.get("reasoning_content", "")

                panels = []
                if reasoning_text:
                    panels.append(Panel(
                        Text(reasoning_text, style="dim italic"),
                        title="[bold yellow]Thinking...[/bold yellow]",
                        border_style="yellow"
                    ))
                if message_text:
                    panels.append(Panel(
                        Markdown(message_text),
                        title="[bold green]GLM Vision[/bold green]",
                        border_style="green"
                    ))

                if panels:
                    from rich.console import Group
                    live.update(Group(*panels))

            except (json_module.JSONDecodeError, KeyError, IndexError):
                pass

    return message_text


async def main():
    client = Client(
        api_key="aaa40df3ad354a00a516cad9d0bb5cdb.CYSCyGYeBeZE25Xz",
        model="GLM-4.6V",
        config=Config(is_stream=False)
    )

    console.print()
    console.print(Panel(
        "[bold cyan]GLM Vision Test[/bold cyan]\n\n"
        "Testing image.describe() with URL",
        title="[bold magenta]Vision API[/bold magenta]",
        border_style="magenta"
    ))
    console.print()

    # Test with a sample image URL (publicly accessible) - full size to test resizing
    test_url = "https://images.unsplash.com/photo-1514888286974-6c03e2ca1dba"

    console.print(f"[dim]Image URL: {test_url[:80]}...[/dim]")
    console.print()

    response = await describe_image(
        client,
        "Describe the image",
        url=test_url,
        thinking=True
    )

    console.print()
    console.print(Panel(
        f"[dim]Response length: {len(response)} characters[/dim]",
        border_style="dim"
    ))


if __name__ == "__main__":
    asyncio.run(main())
