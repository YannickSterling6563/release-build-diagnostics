import os
from dataclasses import dataclass
from typing import Protocol

from openai import OpenAI


class DiagnosticGateway(Protocol):
    def embed(self, text: str) -> list[float]:
        pass

    def summarize(self, prompt: str) -> str:
        pass


@dataclass
class InfraiDiagnosticGateway:
    client: OpenAI

    @classmethod
    def from_environment(cls) -> "InfraiDiagnosticGateway":
        return cls(
            OpenAI(
                api_key=os.environ["INFRAI_API_KEY"],
                base_url="https://api.infrai.cc/v1",
            )
        )

    def embed(self, text: str) -> list[float]:
        response = self.client.embeddings.create(model="auto", input=text)
        return response.data[0].embedding

    def summarize(self, prompt: str) -> str:
        response = self.client.chat.completions.create(
            model="auto",
            messages=[{"role": "user", "content": prompt}],
        )
        return response.choices[0].message.content or "No diagnostic summary returned."

