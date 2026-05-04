from dataclasses import dataclass
from typing import Optional

@dataclass
class SystemState:
    is_paused: bool = False
    primary_user_name: str = "Robson"
    current_mode: str = "Geral"
    
    # Gerenciamento de Interrupção
    active_user_name: Optional[str] = None
    interrupter_name: Optional[str] = None
    interrupter_signature: Optional[list] = None
    is_awaiting_permission: bool = False
    previous_user_name: Optional[str] = None
