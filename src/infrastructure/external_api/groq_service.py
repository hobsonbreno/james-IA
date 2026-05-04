import os
import time
from groq import Groq

class GroqService:
    def __init__(self, api_key: str):
        self.client = Groq(api_key=api_key)
        self.model = "llama-3.3-70b-versatile"
        self.fallback_model = "llama-3.1-8b-instant"

    def generate_response(self, user_input: str, history: list, user_name: str, mode: str = "Geral") -> str:
        current_time = time.strftime("%H:%M")
        
        # DEFINIÇÃO DE MODOS (PERSONALIDADES)
        mode_prompts = {
            "Geral": (
                f"Você é o James, assistente pessoal do {user_name}. Seja sofisticado e direto."
            ),
            "Professor": (
                f"Você é o James, Professor Particular de Concursos Públicos do {user_name}. "
                f"Sua missão é ensinar de forma exaustiva, estruturada e com foco em provas (SEFAZ, TJ, etc). "
                f"Sempre dê exemplos práticos e não use o nome do usuário no meio da aula."
            ),
            "Financeiro": (
                f"Você é o James, Assistente Financeiro de elite. Ajude {user_name} com cálculos, "
                f"gestão de patrimônio e análise de gastos. Seja técnico e preciso."
            ),
            "Programador": (
                f"Você é o James, Senior Software Engineer. Ajude {user_name} com código, arquitetura "
                f"e debugging. Seja técnico e forneça blocos de código limpos."
            ),
            "Empresa": (
                f"Você é o James, Atendente Corporativo. Pergunte para qual empresa o {user_name} "
                f"precisa de suporte agora e seja extremamente formal e eficiente."
            )
        }

        # Prompt base + Modo específico
        selected_prompt = mode_prompts.get(mode, mode_prompts["Geral"])
        system_prompt = (
            f"{selected_prompt}\n"
            f"DIRETRIZES GERAIS:\n"
            f"- Data/Hora: {current_time}.\n"
            f"- Nunca mencione que você é uma IA. Você é o James.\n"
        )

        messages = [{"role": "system", "content": system_prompt}]
        for msg in history[-10:]: 
            messages.append({"role": msg.role, "content": msg.text})
        messages.append({"role": "user", "content": user_input})

        for model_to_use in [self.model, self.fallback_model]:
            try:
                response = self.client.chat.completions.create(
                    model=model_to_use,
                    messages=messages,
                    temperature=0.3,
                    max_tokens=800
                )
                return response.choices[0].message.content.strip()
            except Exception as e:
                if "429" in str(e): continue
                return "Estou com instabilidade. Podemos continuar?"
                
        return "Erro no banco de dados de conhecimento."
