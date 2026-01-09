MODELS = [
    {
        "id": "glm-4.7",
        "name": "GLM-4.7",
        "description": "Flagship model with comprehensive upgrades in general dialogue, reasoning and agent capabilities",
        "context": 200000,
        "max_output": 128000,
        "abilities": ["reasoning", "coding", "agent", "tool_use", "function_calling"]
    },
    {
        "id": "glm-4.6",
        "name": "GLM-4.6",
        "description": "Strong coding and reasoning with 200K context",
        "context": 200000,
        "max_output": 128000,
        "abilities": ["reasoning", "coding", "tool_use", "function_calling"]
    },
    {
        "id": "glm-4.5",
        "name": "GLM-4.5",
        "description": "Performance-focused model with strong reasoning and code generation",
        "context": 128000,
        "max_output": 96000,
        "abilities": ["reasoning", "coding", "function_calling"]
    },
    {
        "id": "glm-4.5-x",
        "name": "GLM-4.5-X",
        "description": "Speed-optimized variant for real-time and time-sensitive scenarios",
        "context": 128000,
        "max_output": 96000,
        "abilities": ["reasoning", "fast_inference"]
    },
    {
        "id": "glm-4.5-air",
        "name": "GLM-4.5-Air",
        "description": "Cost-effective option with strong reasoning and agent capabilities",
        "context": 128000,
        "max_output": 96000,
        "abilities": ["reasoning", "agent", "cost_effective"]
    },
    {
        "id": "glm-4-plus",
        "name": "GLM-4-Plus",
        "description": "Excellent language understanding, logical reasoning and instruction following",
        "context": 128000,
        "max_output": 4000,
        "abilities": ["reasoning", "language_understanding", "instruction_following"]
    },
    {
        "id": "glm-4-long",
        "name": "GLM-4-Long",
        "description": "Supports up to 1M context length for ultra-long text processing",
        "context": 1000000,
        "max_output": 4000,
        "abilities": ["long_context", "memory_tasks"]
    },
    {
        "id": "glm-4.5-flash",
        "name": "GLM-4.5-Flash",
        "description": "Free accessible model based on latest foundation model",
        "context": 128000,
        "max_output": 96000,
        "abilities": ["general_purpose", "free"]
    },
    {
        "id": "glm-4.6v",
        "name": "GLM-4.6V",
        "description": "Flagship visual reasoning with SOTA performance and native tool calling",
        "context": 128000,
        "max_output": 32000,
        "abilities": ["visual_reasoning", "tool_use", "image_understanding"]
    },
    {
        "id": "glm-4.5v",
        "name": "GLM-4.5V",
        "description": "Visual reasoning with video understanding and file parsing",
        "context": 64000,
        "max_output": 16000,
        "abilities": ["visual_reasoning", "video_understanding", "file_parsing"]
    },
    {
        "id": "glm-4v-plus",
        "name": "GLM-4V-Plus",
        "description": "Strong image comprehension and visual understanding",
        "context": 16000,
        "max_output": 8000,
        "abilities": ["image_understanding", "visual_reasoning"]
    },
    {
        "id": "glm-tts",
        "name": "GLM-TTS",
        "description": "Ultra-realistic speech synthesis with enhanced emotional expression",
        "context": None,
        "max_output": None,
        "abilities": ["text_to_speech", "emotional_expression"]
    },
    {
        "id": "glm-asr-2512",
        "name": "GLM-ASR-2512",
        "description": "Speech recognition with 0.0717 character error rate",
        "context": None,
        "max_output": None,
        "abilities": ["speech_to_text", "audio_input"]
    },
    {
        "id": "glm-realtime",
        "name": "GLM-Realtime",
        "description": "Real-time voice and video interaction with 2-minute memory",
        "context": None,
        "max_output": None,
        "abilities": ["realtime", "video_input", "audio_input", "memory"]
    },
    {
        "id": "embedding-3",
        "name": "Embedding-3",
        "description": "Vector representation for semantic search",
        "context": None,
        "max_output": None,
        "abilities": ["embedding", "semantic_search"]
    },
    {
        "id": "embedding-2",
        "name": "Embedding-2",
        "description": "Vector representation for semantic search",
        "context": None,
        "max_output": None,
        "abilities": ["embedding", "semantic_search"]
    },
    {
        "id": "codegeex-4",
        "name": "CodeGeeX-4",
        "description": "Code completion with 128K context",
        "context": 128000,
        "max_output": None,
        "abilities": ["code_completion", "coding"]
    },
    {
        "id": "charglm-4",
        "name": "CharGLM-4",
        "description": "Persona-based interaction and character roleplay",
        "context": None,
        "max_output": None,
        "abilities": ["persona", "roleplay"]
    } 
]
