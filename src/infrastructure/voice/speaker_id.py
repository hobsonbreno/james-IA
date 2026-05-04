import numpy as np
import librosa
from typing import List, Optional
from scipy.spatial.distance import cosine

class SpeakerIdentifier:
    def __init__(self, threshold: float = 0.25): # Mais tolerante no início para evitar limbo
        self.threshold = threshold

    def extract_signature(self, audio_data: np.ndarray, sr: int) -> Optional[List[float]]:
        # Reduzi o tempo mínimo para 0.3s para capturar nomes curtos
        if len(audio_data) < sr * 0.3: 
            return None
            
        mfccs = librosa.feature.mfcc(y=audio_data, sr=sr, n_mfcc=20)
        # Normalização robusta
        mfccs = (mfccs - np.mean(mfccs)) / (np.std(mfccs) + 1e-6)
        signature = np.mean(mfccs, axis=1)
        
        return signature.tolist()

    def identify(self, current_signature: List[float], stored_users: List) -> Optional[str]:
        if not stored_users or not current_signature:
            return None

        best_match = None
        min_distance = float('inf')
        current_sig_np = np.array(current_signature)

        for user in stored_users:
            if not user.vocal_signature: continue
            
            stored_sig_np = np.array(user.vocal_signature)
            
            if stored_sig_np.shape != current_sig_np.shape:
                continue
            
            dist = cosine(current_sig_np, stored_sig_np)
            
            if dist < min_distance:
                min_distance = dist
                best_match = user

        # Log de debug interno (visível no console)
        if best_match:
            print(f"[DIM]Distância vocal para {best_match.name}: {min_distance:.4f}[/DIM]")

        if min_distance < self.threshold:
            return best_match.name
        
        return None
