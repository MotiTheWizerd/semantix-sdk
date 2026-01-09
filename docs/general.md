# Semantix-SDK

A unified Python SDK for multiple LLM providers with a consistent interface.

## Quick Start

```python
from GLM import Client, Config

# Initialize client
client = Client(api_key="your-api-key", model="glm-4.5-flash")

# Send a message
async for response in client.chat.message("Hello!"):
    print(response["choices"][0]["message"]["content"])
```

## Supported Providers

| Provider | Status | Features |
|----------|--------|----------|
| GLM (Zhipu AI) | Ready | Chat, Image Gen, Vision, ASR, Search, Reader |
| Gemini (Google) | Ready | Chat, Image Gen |
| Claude | Planned | - |

## Configuration

```python
from GLM import Config

config = Config(
    is_stream=True,          # Enable streaming responses
    response_format="text",  # "text" or "json"
)

client = Client(api_key="...", model="...", config=config)
```

### Gemini Thinking Support

```python
from Gemini import Config

config = Config(
    thinking_budget=-1  # -1=dynamic, 0=off, 1-24576=fixed tokens
)
```

## Features

### Chat

```python
# Basic message
async for response in client.chat.message("What is Python?"):
    content = response["choices"][0]["message"]["content"]

# Set system prompt
client.chat.set_system("You are a helpful assistant.")

# Clear conversation history
client.chat.clear()

# Access message history
messages = client.chat.messages
```

### Image Generation

```python
# GLM
result = await client.image.create(prompt="A sunset over mountains")

# Gemini
result = await client.image.create(
    prompt="A sunset over mountains",
    aspect_ratio="16:9"  # "1:1", "3:4", "4:3", "9:16", "16:9"
)
```

### Vision (Image Understanding) - GLM

```python
# From URL
response = await client.image.describe(
    prompt="What's in this image?",
    url="https://example.com/image.jpg"
)

# From local file
response = await client.image.describe(
    prompt="Describe this image",
    file="path/to/image.jpg"
)
```

### Speech-to-Text - GLM

```python
result = await client.transcript.generate(
    file="audio.mp3",
    prompt="Optional context hint"
)
```

### Web Search - GLM

```python
results = await client.search.query(
    query="Python tutorials",
    count=10
)
```

### Web Reader - GLM

```python
content = await client.reader.read(
    url="https://example.com/article",
    return_format="markdown"  # or "html", "text"
)
```

## Models

### GLM Models
- `glm-4.7` - Latest flagship (200K context)
- `glm-4.6v` - Vision model (128K context)
- `glm-4.5-flash` - Fast & free tier
- `glm-4-long` - Long context (1M tokens)
- `glm-4-flash` - Balanced performance
- `cogview-4-250304` - Image generation
- `glm-asr-2512` - Speech-to-text
- `search-prime` - Web search

### Gemini Models
- `gemini-2.5-pro`
- `gemini-2.5-flash`
- `gemini-2.0-flash`
- `gemini-3.0-flash`
- `imagen-3.0-generate-002` - Image generation

## Environment Variables

```bash
# GLM
export GLM_API_KEY="your-glm-api-key"

# Gemini
export GEMINI_API_KEY="your-gemini-api-key"
# or
export GOOGLE_API_KEY="your-google-api-key"
```

## Message Format

The SDK uses a unified message format across providers:

```python
from common.message import Message

msg = Message(role="user", content="Hello")

# Convert to provider format
glm_format = msg.to_glm()
gemini_format = msg.to_gemini()
```

Roles: `system`, `user`, `assistant`
