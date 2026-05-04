from dataclasses import dataclass, field
from typing import List, Optional
from datetime import datetime

@dataclass
class User:
    name: str
    vocal_signature: List[float]
    id: Optional[str] = None
    role: Optional[str] = None # Ex: amigo, familiar, esposa, filho
    created_at: datetime = field(default_factory=datetime.now)

@dataclass
class Message:
    text: str
    role: str # user ou assistant
    user_id: str
    timestamp: datetime = field(default_factory=datetime.now)
