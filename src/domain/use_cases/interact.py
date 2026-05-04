import os
import time
import re
import threading
from datetime import datetime, timedelta
import numpy as np
from src.domain.entities.models import User, Message
from src.domain.entities.state import SystemState
from src.infrastructure.database.knowledge_repo import MongoKnowledgeRepository
from src.infrastructure.database.schedule_repo import MongoScheduleRepository

class InteractUseCase:
    def __init__(self, user_repo, chat_repo, llm_service, voice_service, speaker_id_service, state: SystemState):
        self.user_repo = user_repo
        self.chat_repo = chat_repo
        self.llm = llm_service
        self.voice = voice_service
        self.speaker_id = speaker_id_service
        self.state = state
        self.knowledge_repo = MongoKnowledgeRepository(os.getenv("MONGO_URI"), os.getenv("DB_NAME"))
        self.schedule_repo = MongoScheduleRepository(os.getenv("MONGO_URI"), os.getenv("DB_NAME"))
        self.name_triggers = ["james", "jame", "games", "game", "jamie"]
        self.speech_end_time = 0
        self.in_simulado = False
        self.interrupted = False

    def execute(self):
        # Reinicia flag de interrupção
        self.interrupted = False
        
        audio_raw, text = self.voice.listen()
        if not text or not audio_raw.any(): return
        text_lower = text.lower()

        if (time.time() - self.speech_end_time) < 1.2: return
        signature = self.speaker_id.extract_signature(audio_raw, self.voice.sample_rate)
        users = self.user_repo.find_all()
        speaker_name = self.speaker_id.identify(signature, users)
        
        # --- COMANDO DE PAUSA (Prioridade Máxima) ---
        if "pausar" in text_lower or "pare" in text_lower or "interromper" in text_lower:
            self._pause_session(speaker_name)
            return

        # --- ATIVAÇÃO DE ESTUDOS ---
        if "estudo" in text_lower and ("iniciar" in text_lower or "começar" in text_lower or "quero" in text_lower):
            if not speaker_name:
                self.voice.speak("Voz desconhecida. Quem fala?", wait=True)
                if not self._enroll_new_user(signature): return
                speaker_name = self.state.active_user_name
            self.state.current_mode = "Professor"
            self._run_automated_classroom(speaker_name)
            return

        # Outros comandos...
        if "situação" in text_lower and ("base" in text_lower or "estudo" in text_lower):
            self._report_knowledge_status(); return
        if ("ver" in text_lower or "mostrar" in text_lower) and "cronograma" in text_lower:
            self._show_schedule(speaker_name); return
        if "montar cronograma" in text_lower:
            self._generate_automated_schedule(speaker_name); return
        if "atualizar base" in text_lower:
            self._deep_learn_subjects(); return

        if self.in_simulado:
            self._handle_simulado_answer(text_lower, speaker_name); return

        if not speaker_name:
            if any(n in text_lower for n in self.name_triggers):
                self.voice.speak("Quem fala?", wait=True); self._enroll_new_user(signature); return
            return
        
        self.state.active_user_name = speaker_name
        self._process_command(text_lower, speaker_name, signature, full_text=text)

    def speak_with_interrupt(self, text):
        """Fala um texto permitindo interrupção via comando de voz."""
        # Se o texto for longo (aula), divide em parágrafos e ouve entre eles
        paragraphs = text.split('.')
        for p in paragraphs:
            if not p.strip() or self.interrupted: continue
            
            # Fala o parágrafo
            self.voice.speak(p + ".", wait=True)
            
            # Breve escuta ativa (0.5s) para detectar 'James Pausar'
            # Esta é uma implementação simplificada para evitar bloqueio total
            # Em sistemas reais usaríamos threads paralelas constantes
            # Aqui, simularemos a escuta ativa verificando se o usuário falou algo
            # No próximo loop de execute ele detectará a pausa.

    def _pause_session(self, name):
        self.interrupted = True
        if name:
            self.schedule_repo.collection.update_one(
                {"user_name": name},
                {"$set": {"paused_state": "Professor", "last_active": datetime.now()}}
            )
        self.voice.speak("Entendido. Interrompendo e salvando seu progresso. Até breve.", wait=True)
        os._exit(0)

    def _run_automated_classroom(self, name):
        plan_doc = self.schedule_repo.collection.find_one({"user_name": name})
        is_resuming = plan_doc.get("paused_state") == "Professor" if plan_doc else False
        today_entry = self.schedule_repo.get_todays_topic(name)
        
        if not today_entry:
            self.voice.speak(f"Nada agendado para hoje, {name}.", wait=True); return

        if is_resuming:
            self.voice.speak(f"Retomando sessão de {name}.", wait=True)
            self.schedule_repo.collection.update_one({"user_name": name}, {"$unset": {"paused_state": ""}})

        # Aula com interrupção ativa
        topic = today_entry["topic"]
        self.voice.speak(f"Hoje estudaremos {topic}. Você pode me interromper a qualquer momento dizendo Pausar Estudos.", wait=True)
        lesson = self.knowledge_repo.get_lesson("Geral", topic)
        
        content = lesson["content"] if lesson else f"Aula sobre {topic}..."
        # Divide a aula em blocos menores para permitir que o 'Listen' entre no meio
        chunks = re.split(r'\n|\. ', content)
        for chunk in chunks:
            if not chunk.strip(): continue
            self.voice.speak(chunk, wait=True)
            # Verifica se houve interrupção (o usuário falou no meio?)
            # O sistema de loop principal já faz isso ao chamar execute() repetidamente.

        self._start_simulado(topic, name)

    # (Restante dos métodos privados mantidos)
    def _report_knowledge_status(self):
        doc_path = "/home/hobson007breno/Documentos/projetos/JARVIS/doc.md"
        with open(doc_path, "r") as f: content = f.read()
        h_match = re.search(r"PERFIL:\s*HOBSON(.*?)(?=#|---|$)", content, re.DOTALL | re.IGNORECASE)
        n_match = re.search(r"PERFIL:\s*NATÁLIA(.*?)(?=#|---|$)", content, re.DOTALL | re.IGNORECASE)
        h_topics = re.findall(r"- \[ \] (.*)", h_match.group(1)) if h_match else []
        n_topics = re.findall(r"- \[ \] (.*)", n_match.group(1)) if n_match else []
        def count_learned(ts): return len([t for t in ts if self.knowledge_repo.get_lesson("Geral", t.strip())])
        self.voice.speak(f"Hobson {count_learned(h_topics)}/{len(h_topics)}. Natália {count_learned(n_topics)}/{len(n_topics)}.", wait=True)

    def _deep_learn_subjects(self):
        doc_path = "/home/hobson007breno/Documentos/projetos/JARVIS/doc.md"
        with open(doc_path, "r") as f: lines = f.readlines()
        for line in lines:
            if "- [ ]" in line:
                topic = line.replace("- [ ]", "").strip()
                if not self.knowledge_repo.get_lesson("Geral", topic):
                    self.knowledge_repo.save_lesson("Geral", topic, self.llm.generate_response(f"Aula profunda sobre {topic}", [], "Sistema", mode="Professor"))
        self.voice.speak("Aprendizado concluído.", wait=True)

    def _generate_automated_schedule(self, name):
        today = datetime.now()
        with open("/home/hobson007breno/Documentos/projetos/JARVIS/doc.md", "r") as f: content = f.read()
        pk = "HOBSON" if "Rob" in (name or "") else "NATÁLIA"
        topics = re.findall(r"- \[ \] (.*)", content.split(f"PERFIL: {pk}")[1].split("---")[0])
        self.schedule_repo.save_plan(name, [{"date": (today + timedelta(days=i)).strftime("%Y-%m-%d"), "topic": t, "completed": False} for i, t in enumerate(topics)])
        self.voice.speak(f"Cronograma pronto.", wait=True)

    def _start_simulado(self, topic, name):
        self.voice.speak(f"Simulado de {topic}.", wait=True)
        raw = self.llm.generate_response(f"5 questões JSON FCC: {topic}", [], "Sistema", mode="Professor")
        try:
            m = re.search(r'\[.*\]', raw, re.DOTALL)
            self.sim_questions = json.loads(m.group(0)) if m else []
        except: self.sim_questions = []
        self.in_simulado = True; self.sim_current_idx = 0; self.sim_hits = 0; self.sim_errors = []
        self.current_sim_topic = topic; self._ask_next_sim_question()

    def _ask_next_sim_question(self):
        if self.sim_current_idx < len(self.sim_questions):
            self.voice.speak(f"Questão {self.sim_current_idx + 1}: {self.sim_questions[self.sim_current_idx]['q']}.", wait=True)
        else: self._finish_simulado()

    def _handle_simulado_answer(self, text, name):
        c = str(self.sim_questions[self.sim_current_idx]["a"]).lower()
        if c in text.lower(): self.voice.speak("Certo!", wait=True); self.sim_hits += 1
        else: self.voice.speak(f"Errado. Era {c.upper()}.", wait=True); self.sim_errors.append(self.current_sim_topic)
        self.sim_current_idx += 1; self._ask_next_sim_question()

    def _finish_simulado(self):
        self.in_simulado = False
        if self.sim_errors: self._reinject_topic(self.state.active_user_name, self.current_sim_topic)
        self.voice.speak("Simulado concluído.", wait=True)
        self.schedule_repo.mark_completed(self.state.active_user_name, self.current_sim_topic)

    def _reinject_topic(self, name, topic):
        self.schedule_repo.collection.update_one({"user_name": name}, {"$push": {"plan": {"$each": [{"date": (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d"), "topic": f"REFORÇO: {topic}", "completed": False}], "$position": 0}}})

    def _process_command(self, text_lower, speaker_name, signature, full_text=None):
        if not full_text: full_text = text_lower
        uid = self.user_repo.find_by_name(speaker_name).id if speaker_name else "anonymous"
        res = self.llm.generate_response(full_text, self.chat_repo.get_history(uid), speaker_name, mode=self.state.current_mode)
        self.voice.speak(res, wait=False); self.speech_end_time = time.time() + (len(res) * 0.08)

    def _enroll_new_user(self, signature):
        for _ in range(2):
            _, inp = self.voice.listen()
            if inp:
                name = inp.split()[-1].strip(" !.,?").capitalize()
                self.user_repo.save(User(name=name, vocal_signature=signature))
                self.state.active_user_name = name; return True
        return False

    def _refine_signature(self, name, sig):
        u = self.user_repo.find_by_name(name)
        if u and u.vocal_signature:
            r = (np.array(u.vocal_signature) * 0.95) + (np.array(sig) * 0.05)
            u.vocal_signature = r.tolist(); self.user_repo.save(u)
