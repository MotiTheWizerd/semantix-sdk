import sys
sys.path.insert(0, "c:/projects/glm-api/src/semantix-sdk")
from GLM import Client, Config
import asyncio
import json as json_module
from rich.console import Console, Group
from rich.panel import Panel
from rich.live import Live
from rich.markdown import Markdown
from rich.text import Text
from rich.layout import Layout
from rich.table import Table

console = Console()


def build_history_panel(client):
    """Build the message history panel."""
    table = Table(show_header=True, header_style="bold cyan", expand=True)
    table.add_column("#", style="dim", width=3)
    table.add_column("Role", width=10)
    table.add_column("Content")

    # Add system message if exists
    if client.chat.system_message:
        table.add_row("S", "[magenta]system[/magenta]",
                      Text(client.chat.system_message.content[:80] + "..."
                           if len(client.chat.system_message.content) > 80
                           else client.chat.system_message.content, style="dim"))

    # Add conversation messages
    for i, msg in enumerate(client.chat.messages):
        role_style = "[blue]user[/blue]" if msg.role == "user" else "[green]ai[/green]"
        content = msg.content[:80] + "..." if len(msg.content) > 80 else msg.content

        # For assistant messages, show reasoning if present
        if msg.role == "assistant" and msg.reasoning:
            reasoning_preview = msg.reasoning[:50] + "..." if len(msg.reasoning) > 50 else msg.reasoning
            content = Text()
            content.append(f"[thinking] {reasoning_preview}\n", style="dim yellow italic")
            content.append(msg.content[:60] + "..." if len(msg.content) > 60 else msg.content)

        table.add_row(str(i + 1), role_style, content)

    return Panel(table, title="[bold cyan]Message History[/bold cyan]", border_style="cyan")


def build_layout(chat_content, client):
    """Build split layout with chat on left, history on right."""
    layout = Layout()
    layout.split_row(
        Layout(name="chat", ratio=2),
        Layout(name="history", ratio=1)
    )
    layout["chat"].update(chat_content)
    layout["history"].update(build_history_panel(client))
    return layout


async def chat_response(client, prompt):
    """Stream a single chat response with rich formatting."""
    reasoning_text = ""
    message_text = ""

    with Live(console=console, refresh_per_second=15) as live:
        async for chunk in client.chat.message(prompt):
            try:
                data = json_module.loads(chunk) if isinstance(chunk, str) else chunk
                delta = data.get("choices", [{}])[0].get("delta", {})

                if "reasoning_content" in delta and delta["reasoning_content"]:
                    reasoning_text += delta["reasoning_content"]
                elif "content" in delta and delta["content"]:
                    message_text += delta["content"]

                # Build chat panels
                panels = []
                if reasoning_text:
                    panels.append(Panel(
                        Text(reasoning_text, style="dim italic"),
                        title="[bold yellow]Thinking...[/bold yellow]",
                        border_style="yellow",
                        subtitle="[dim]reasoning[/dim]"
                    ))
                if message_text:
                    panels.append(Panel(
                        Markdown(message_text),
                        title="[bold green]GLM[/bold green]",
                        border_style="green"
                    ))

                if panels:
                    chat_content = Group(*panels)
                    live.update(build_layout(chat_content, client))

            except (json_module.JSONDecodeError, KeyError, IndexError):
                pass

    return message_text


async def main():
    client = Client(
        api_key="aaa40df3ad354a00a516cad9d0bb5cdb.CYSCyGYeBeZE25Xz",
        model="GLM-4.6V",
        config=Config(is_stream=False, response_format="json")
    )

    # Set system message
    client.chat.set_system("You are a helpful AI assistant. Keep responses concise.")

    console.print()
    welcome = Panel(
        "[bold cyan]GLM Chat[/bold cyan] - Split View\n\n"
        "Left: Chat | Right: Message History\n\n"
        "Type your message and press Enter.\n"
        "Type [bold red]exit[/bold red] or [bold red]quit[/bold red] to end.",
        title="[bold magenta]Welcome[/bold magenta]",
        border_style="magenta"
    )
    console.print(welcome)
    console.print()

    while True:
        try:
            # Show current history before input
            console.print(build_history_panel(client))
            console.print()

            # Get user input
            prompt = console.input("[bold blue]You>[/bold blue] ").strip()

            if not prompt:
                continue

            if prompt.lower() in ("exit", "quit", "bye", "q"):
                console.print()
                console.print(Panel(
                    f"[dim]Goodbye! Total messages: {len(client.chat.messages)}[/dim]",
                    border_style="dim"
                ))
                break

            console.print()

            # Get and display response with split view
            await chat_response(client, prompt)
            console.print()

        except KeyboardInterrupt:
            console.print()
            console.print(Panel(
                "[dim]Interrupted. Goodbye![/dim]",
                border_style="dim"
            ))
            break


if __name__ == "__main__":
    asyncio.run(main())
