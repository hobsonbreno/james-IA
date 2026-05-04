import os
from anthropic import Anthropic
from typing import List
from src.domain.entities.models import Message

class ClaudeService:
    def __init__(self, api_key: str):
        self.client = Anthropic(api_key=api_key)
        self.model = "claude-3-5-sonnet-20240620"

    def generate_response(self, text: str, history: List[Message], user_name: str) -> str:
        messages = []
        
        # Adiciona histórico ao contexto
        for msg in history:
            messages.append({"role": msg.role, "content": msg.text})
        
        # Adiciona a mensagem atual
        messages.append({"role": "user", "content": text})

        system_prompt = (
            f"Você é o James, um assistente virtual ultra-inteligente inspirado no JARVIS e na Alexa. "
            f"Você fala Português do Brasil de forma formal e prestativa. "
            f"Você está conversando com {user_name}. Sempre o trate com respeito, chamando-o de Senhor se apropriado. "
            f"Seja conciso, mas extremamente capaz."
        )

        response = self.client.messages.create(
            model=self.model,
            max_tokens=1024,
            system=system_prompt,
            messages=messages
        )
        
        return response.content[0].text
