import sys
import json

sys.path.insert(0, "c:/projects/glm-api/src/semantix-sdk")

from GLM import Client as GLMClient, Config as GLMConfig
from Gemini import Client as GeminiClient, Config as GeminiConfig
from Mistral import Client as MistralClient, Config as MistralConfig
from GLM.models import MODELS as GLM_MODELS
from Gemini.models import MODELS as GEMINI_MODELS
from Mistral.models import MODELS as MISTRAL_MODELS


def create_client(provider: str, model: str, is_stream: bool = True):
    """Create client based on provider. API keys loaded by client from env."""
    if provider == "Gemini":
        return GeminiClient(
            model=model,
            config=GeminiConfig(is_stream=is_stream, response_format="json")
        )
    elif provider == "Mistral":
        return MistralClient(
            model=model,
            config=MistralConfig(is_stream=is_stream, response_format="json")
        )
    else:  # GLM
        return GLMClient(
            model=model,
            config=GLMConfig(is_stream=is_stream, response_format="json")
        )


def get_models_for_provider(provider: str):
    """Get model list for a provider."""
    if provider == "Gemini":
        return [m["name"] for m in GEMINI_MODELS]
    elif provider == "Mistral":
        return [m["name"] for m in MISTRAL_MODELS]
    else:  # GLM
        return [m["name"] for m in GLM_MODELS]


def get_model_id(provider: str, model_name: str):
    """Convert model display name to API model ID."""
    if provider == "Gemini":
        models = GEMINI_MODELS
    elif provider == "Mistral":
        models = MISTRAL_MODELS
    else:
        models = GLM_MODELS
    for m in models:
        if m["name"] == model_name:
            return m["id"]
    return model_name.lower().replace(" ", "-")


async def get_chat_response(client, prompt: str):
    """Get chat response from client."""
    response_text = ""
    reasoning_text = ""

    async for chunk in client.chat.message(prompt):
        try:
            data = json.loads(chunk) if isinstance(chunk, str) else chunk
            delta = data.get("choices", [{}])[0].get("delta", {})

            if "reasoning_content" in delta and delta["reasoning_content"]:
                reasoning_text += delta["reasoning_content"]
            elif "content" in delta and delta["content"]:
                response_text += delta["content"]
        except (json.JSONDecodeError, KeyError, IndexError):
            pass

    return response_text, reasoning_text


async def get_vision_response(client, prompt: str, image_url: str = None, image_base64: str = None, thinking: bool = False):
    """Get vision response from GLM."""
    response_text = ""
    reasoning_text = ""

    print(f"[APP] get_vision_response called with:")
    print(f"[APP]   - client.model: {client.model}")
    print(f"[APP]   - prompt: {prompt[:50]}...")
    print(f"[APP]   - image_url: {image_url[:80] if image_url else 'None'}...")
    print(f"[APP]   - thinking: {thinking}")
    print(f"[APP]   - streaming: {client.config.is_stream}")

    if image_url:
        async for chunk in client.image.describe(prompt, url=image_url, thinking=thinking):
            try:
                data = json.loads(chunk) if isinstance(chunk, str) else chunk
                print(f"[APP] Received chunk type: {type(data)}")

                if client.config.is_stream:
                    delta = data.get("choices", [{}])[0].get("delta", {})
                    if "reasoning_content" in delta and delta["reasoning_content"]:
                        reasoning_text += delta["reasoning_content"]
                    elif "content" in delta and delta["content"]:
                        response_text += delta["content"]
                else:
                    message = data.get("choices", [{}])[0].get("message", {})
                    response_text = message.get("content", "")
                    reasoning_text = message.get("reasoning_content", "")
                    print(f"[APP] Non-stream response: {response_text[:100]}...")
            except (json.JSONDecodeError, KeyError, IndexError) as e:
                print(f"[APP] Parse error: {e}")
                pass

    return response_text, reasoning_text
