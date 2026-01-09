from dataclasses import dataclass
from typing import Literal

Role = Literal["system", "user", "assistant"]


@dataclass
class Message:
    role: Role
    content: str
    reasoning: str = ""  # For assistant reasoning/thinking content

    def to_glm(self) -> dict:
        return {"role": self.role, "content": self.content}

    def to_claude(self) -> dict:
        return {"role": self.role, "content": self.content}

    def to_gemini(self) -> dict:
        role = "model" if self.role == "assistant" else self.role
        return {"role": role, "parts": [{"text": self.content}]}

    def to_mistral(self):
        from mistralai.models import UserMessage, AssistantMessage, SystemMessage
        if self.role == "system":
            return SystemMessage(content=self.content)
        elif self.role == "user":
            return UserMessage(content=self.content)
        else:
            return AssistantMessage(content=self.content)
