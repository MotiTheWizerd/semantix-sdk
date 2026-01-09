MODELS = [
    {
        "id": "mistral-large-latest",
        "name": "Mistral Large",
        "description": "Top-tier reasoning model with vision support",
        "context": 262144,
        "max_output": 8192,
        "abilities": ["reasoning", "coding", "function_calling", "vision"]
    },
    {
        "id": "mistral-medium-latest",
        "name": "Mistral Medium",
        "description": "Frontier-class multimodal model",
        "context": 131072,
        "max_output": 8192,
        "abilities": ["reasoning", "coding", "function_calling", "vision"]
    },
    {
        "id": "mistral-small-latest",
        "name": "Mistral Small",
        "description": "Enterprise-grade small model with vision",
        "context": 131072,
        "max_output": 8192,
        "abilities": ["reasoning", "coding", "function_calling", "vision"]
    },
    {
        "id": "magistral-medium-latest",
        "name": "Magistral Medium",
        "description": "Frontier-class reasoning model with vision",
        "context": 131072,
        "max_output": 8192,
        "abilities": ["reasoning", "function_calling", "vision"]
    },
    {
        "id": "magistral-small-latest",
        "name": "Magistral Small",
        "description": "Efficient reasoning model with vision",
        "context": 131072,
        "max_output": 8192,
        "abilities": ["reasoning", "function_calling", "vision"]
    },
    {
        "id": "codestral-latest",
        "name": "Codestral",
        "description": "Cutting-edge language model for coding with FIM support",
        "context": 256000,
        "max_output": 8192,
        "abilities": ["coding", "function_calling", "completion_fim"]
    },
    {
        "id": "devstral-latest",
        "name": "Devstral",
        "description": "Code-agentic model for development tasks",
        "context": 262144,
        "max_output": 8192,
        "abilities": ["coding", "function_calling", "agent"]
    },
    {
        "id": "ministral-3b-latest",
        "name": "Ministral 3B",
        "description": "Tinystral 3B - compact model with vision",
        "context": 131072,
        "max_output": 8192,
        "abilities": ["reasoning", "function_calling", "vision"]
    },
    {
        "id": "ministral-8b-latest",
        "name": "Ministral 8B",
        "description": "High performance/price ratio edge model with vision",
        "context": 262144,
        "max_output": 8192,
        "abilities": ["reasoning", "function_calling", "vision"]
    },
    {
        "id": "ministral-14b-latest",
        "name": "Ministral 14B",
        "description": "Powerful edge model with vision",
        "context": 262144,
        "max_output": 8192,
        "abilities": ["reasoning", "function_calling", "vision"]
    },
    {
        "id": "pixtral-large-latest",
        "name": "Pixtral Large",
        "description": "Large vision model with function calling",
        "context": 131072,
        "max_output": 8192,
        "abilities": ["vision", "function_calling"]
    },
    {
        "id": "open-mistral-nemo",
        "name": "Mistral Nemo",
        "description": "Best multilingual open source model",
        "context": 131072,
        "max_output": 8192,
        "abilities": ["reasoning", "multilingual", "function_calling"]
    },
    {
        "id": "voxtral-mini-latest",
        "name": "Voxtral Mini",
        "description": "Mini audio understanding model",
        "context": 32768,
        "max_output": 8192,
        "abilities": ["audio"]
    },
    {
        "id": "voxtral-small-latest",
        "name": "Voxtral Small",
        "description": "Small audio understanding model with function calling",
        "context": 32768,
        "max_output": 8192,
        "abilities": ["audio", "function_calling"]
    },
    {
        "id": "mistral-embed",
        "name": "Mistral Embed",
        "description": "Text embedding model",
        "context": 8192,
        "max_output": None,
        "abilities": ["embeddings"]
    }
]
