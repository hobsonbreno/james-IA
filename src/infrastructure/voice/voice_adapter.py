import asyncio
import edge_tts
import pygame
import speech_recognition as sr
import numpy as np
import os
import tempfile
import threading
import time
from rich.console import Console
from rich.panel import Panel

class VoiceAdapter:
    def __init__(self):
        self.recognizer = sr.Recognizer()
        self.recognizer.dynamic_energy_threshold = True
        self.recognizer.pause_threshold = 3.0
        self.recognizer.non_speaking_duration = 1.5
        self.microphone = sr.Microphone()
        self.console = Console()
        self.sample_rate = 16000
        self.voice = "pt-BR-AntonioNeural" 
        
        pygame.mixer.init()
        self._stop_event = threading.Event()
        self._is_speaking = False

    def speak(self, text: str, wait: bool = True):
        self.console.print(Panel(text, title="[bold blue]JAMES[/bold blue]", border_style="blue"))
        if wait:
            asyncio.run(self._generate_and_play(text))
        else:
            threading.Thread(target=lambda: asyncio.run(self._generate_and_play(text)), daemon=True).start()

    def stop_speaking(self):
        if pygame.mixer.music.get_busy():
            pygame.mixer.music.stop()
            self._is_speaking = False

    async def _generate_and_play(self, text: str):
        # Tenta até 3 vezes em caso de erro 503 ou conexão
        for attempt in range(3):
            try:
                self._is_speaking = True
                communicate = edge_tts.Communicate(text, self.voice)
                
                with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as tmp_file:
                    tmp_path = tmp_file.name
                    
                await communicate.save(tmp_path)
                
                pygame.mixer.music.load(tmp_path)
                pygame.mixer.music.play()
                
                while pygame.mixer.music.get_busy():
                    await asyncio.sleep(0.1)
                    
                pygame.mixer.music.unload()
                if os.path.exists(tmp_path):
                    os.remove(tmp_path)
                return # Sucesso!
            except Exception as e:
                if attempt < 2:
                    self.console.print(f"[yellow]Aviso: Falha na voz (tentativa {attempt+1}). Reentando...[/yellow]")
                    await asyncio.sleep(1)
                else:
                    self.console.print(f"[bold red]Erro crítico na voz:[/bold red] {e}")
            finally:
                self._is_speaking = False

    def listen(self):
        with self.microphone as source:
            self.console.print("[yellow]Ouvindo...[/yellow]")
            self.recognizer.adjust_for_ambient_noise(source, duration=0.3)
            try:
                audio = self.recognizer.listen(source, timeout=10, phrase_time_limit=45)
            except sr.WaitTimeoutError:
                return np.array([]), None

        try:
            audio_data = np.frombuffer(audio.get_raw_data(), dtype=np.int16).astype(np.float32) / 32768.0
            text = self.recognizer.recognize_google(audio, language='pt-BR')
            self.console.print(f"[bold green]Usuário:[/bold green] {text}")
            return audio_data, text
        except Exception:
            return np.array([]), None
        
    def is_speaking(self):
        return pygame.mixer.music.get_busy()

    def close(self):
        pygame.mixer.quit()
