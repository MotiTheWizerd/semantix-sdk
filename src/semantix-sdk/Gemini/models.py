MODELS = [
    {
        "id": "gemini-2.5-flash",
        "name": "Gemini 2.5 Flash",
        "description": "Fast multimodal model with thinking, code execution and Google Maps grounding",
        "context": 1048576,
        "max_output": 65536,
        "abilities": ["reasoning", "coding", "thinking", "multimodal", "vision", "audio", "video", "code_execution", "function_calling", "file_search", "search_grounding", "google_maps", "structured_outputs", "url_context", "caching"]
    },
    {
        "id": "gemini-3-pro-preview",
        "name": "Gemini 3 Pro Preview",
        "description": "Preview of Gemini 3 Pro with multimodal input support",
        "context": 1048576,
        "max_output": 65536,
        "abilities": ["reasoning", "coding", "thinking", "multimodal", "vision", "audio", "video", "pdf"]
    },
    {
        "id": "gemini-3-pro-image-preview",
        "name": "Gemini 3 Pro Image Preview",
        "description": "Image generation model with text and image I/O, thinking and search grounding",
        "context": 65536,
        "max_output": 32768,
        "abilities": ["image_generation", "thinking", "search_grounding", "structured_outputs", "vision"]
    },
    {
        "id": "gemini-3-flash-preview",
        "name": "Gemini 3 Flash Preview",
        "description": "Fast multimodal model with code execution, function calling and URL context",
        "context": 1048576,
        "max_output": 65536,
        "abilities": ["reasoning", "coding", "thinking", "multimodal", "vision", "audio", "video", "pdf", "code_execution", "function_calling", "file_search", "search_grounding", "structured_outputs", "url_context", "caching"]
    },
    {
        "id": "gemini-2.5-flash-image",
        "name": "Gemini 2.5 Flash Image",
        "description": "Image generation model with text and image I/O, caching and structured outputs",
        "context": 65536,
        "max_output": 32768,
        "abilities": ["image_generation", "vision", "structured_outputs", "caching"]
    },
    {
        "id": "gemini-2.5-flash-lite",
        "name": "Gemini 2.5 Flash Lite",
        "description": "Lightweight multimodal model with full capabilities including PDF support",
        "context": 1048576,
        "max_output": 65536,
        "abilities": ["reasoning", "coding", "thinking", "multimodal", "vision", "audio", "video", "pdf", "code_execution", "function_calling", "file_search", "search_grounding", "google_maps", "structured_outputs", "url_context", "caching"]
    },
    {
        "id": "gemini-2.5-flash-lite-preview-09-2025",
        "name": "Gemini 2.5 Flash Lite Preview 09-2025",
        "description": "September 2025 preview of Flash Lite with multimodal support (no Google Maps)",
        "context": 1048576,
        "max_output": 65536,
        "abilities": ["reasoning", "coding", "thinking", "multimodal", "vision", "audio", "video", "pdf", "code_execution", "function_calling", "file_search", "search_grounding", "structured_outputs", "url_context", "caching"]
    },
    {
        "id": "gemini-2.5-pro",
        "name": "Gemini 2.5 Pro",
        "description": "Flagship multimodal model with full capabilities including Google Maps grounding",
        "context": 1048576,
        "max_output": 65536,
        "abilities": ["reasoning", "coding", "thinking", "multimodal", "vision", "audio", "video", "pdf", "code_execution", "function_calling", "file_search", "search_grounding", "google_maps", "structured_outputs", "url_context", "caching"]
    },
    {
        "id": "gemini-2.5-flash-preview-tts",
        "name": "Gemini 2.5 Flash Preview TTS",
        "description": "Fast text-to-speech model with audio output generation",
        "context": 8192,
        "max_output": 16384,
        "abilities": ["text_to_speech", "audio_generation"]
    },
    {
        "id": "gemini-2.5-pro-preview-tts",
        "name": "Gemini 2.5 Pro Preview TTS",
        "description": "Text-to-speech model with audio output generation",
        "context": 8192,
        "max_output": 16384,
        "abilities": ["text_to_speech", "audio_generation"]
    },
    {
        "id": "gemini-2.0-flash-preview-image-generation",
        "name": "Gemini 2.0 Flash Preview Image Generation",
        "description": "Multimodal image generation model with text and image output",
        "context": 32768,
        "max_output": 8192,
        "abilities": ["image_generation", "vision", "audio", "video", "structured_outputs", "caching"]
    }
]
