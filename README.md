# James Assistant 🎙️

James é um assistente virtual inteligente inspirado no JARVIS e na Alexa, construído com **Clean Architecture**. Ele possui a capacidade de reconhecer diferentes usuários pela assinatura vocal e manter um histórico de conversas persistente no MongoDB.

## ✨ Funcionalidades
- **Reconhecimento de Voz Individualizado:** Identifica quem está falando e chama pelo nome.
- **Memória de Longo Prazo:** Armazena conversas no MongoDB para consulta de contexto.
- **Inteligência Superior:** Alimentado pelo Claude 3.5 Sonnet.
- **Clean Architecture:** Código modular, testável e fácil de expandir.

## 🚀 Como Começar

### 1. Pré-requisitos
- Python 3.8+
- MongoDB (Rodando localmente ou via Atlas)
- Bibliotecas do sistema para áudio (Linux: `sudo apt install portaudio19-dev python3-pyaudio`)

### 2. Instalação
```bash
pip install -r requirements.txt
```

### 3. Configuração
Crie um arquivo `.env` na raiz do projeto baseado no `.env.example`:
```env
ANTHROPIC_API_KEY=sua_chave_aqui
MONGO_URI=mongodb://localhost:27017/
DB_NAME=james_assistant
```

### 4. Execução
```bash
python main.py
```

## 📂 Estrutura do Projeto
- `src/domain`: Entidades e Casos de Uso (Regras de Negócio).
- `src/interfaces`: Contratos e Repositórios.
- `src/infrastructure`: Implementações técnicas (DB, API, Voz).
- `main.py`: Ponto de entrada do sistema.
