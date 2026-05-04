import os
from dotenv import load_dotenv
from src.infrastructure.database.mongodb import MongoUserRepository, MongoChatRepository
from src.infrastructure.external_api.groq_service import GroqService
from src.infrastructure.voice.voice_adapter import VoiceAdapter
from src.infrastructure.voice.speaker_id import SpeakerIdentifier
from src.domain.entities.state import SystemState
from src.domain.use_cases.interact import InteractUseCase

def main():
    load_dotenv()

    # Estado Global
    state = SystemState()

    # Configurações
    mongo_uri = os.getenv("MONGO_URI", "mongodb://localhost:27017/")
    db_name = os.getenv("DB_NAME", "james_assistant")
    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        print("Erro: GROQ_API_KEY não encontrada no arquivo .env")
        return

    # Inicializa Infraestrutura
    user_repo = MongoUserRepository(mongo_uri, db_name)
    chat_repo = MongoChatRepository(mongo_uri, db_name)
    llm_service = GroqService(api_key)
    voice_adapter = VoiceAdapter()
    speaker_id = SpeakerIdentifier()

    # Inicializa Use Case
    interact_use_case = InteractUseCase(
        user_repo=user_repo,
        chat_repo=chat_repo,
        llm_service=llm_service,
        voice_service=voice_adapter,
        speaker_id_service=speaker_id,
        state=state
    )

    voice_adapter.speak("Sistemas inicializados. Sou o James, seu assistente pessoal. Como posso ajudá-lo, senhor?")

    while True:
        try:
            interact_use_case.execute()
        except KeyboardInterrupt:
            voice_adapter.speak("Encerrando sistemas. Até logo, senhor.")
            break
        except Exception as e:
            print(f"Erro no loop principal: {e}")

if __name__ == "__main__":
    main()
