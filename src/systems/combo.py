"""Sistema de Combo - Multiplica recompensas com ações consecutivas."""
from typing import Dict, Callable
import time


class ComboSystem:
    """Sistema que recompensa ações rápidas e consecutivas."""
    
    def __init__(self, resources: Dict, on_combo_level_up: Callable = None):
        self.resources = resources
        self.on_combo_level_up = on_combo_level_up or (lambda level, multiplier: None)
        
        self.combo_count = 0
        self.combo_multiplier = 1.0
        self.last_action_time = 0.0
        self.combo_window = 3.0  # 3 segundos para manter combo
        
        # Níveis de combo
        self.combo_levels = {
            5: {"name": "COMBO x2!", "multiplier": 2.0, "emoji": "🔥"},
            10: {"name": "SUPER COMBO x3!", "multiplier": 3.0, "emoji": "🔥🔥"},
            20: {"name": "MEGA COMBO x5!", "multiplier": 5.0, "emoji": "🔥🔥🔥"},
            50: {"name": "ULTRA COMBO x10!", "multiplier": 10.0, "emoji": "💥💥💥"},
        }
    
    def register_action(self):
        """Registra uma ação do jogador."""
        current_time = time.time()
        
        # Verificar se está dentro da janela de combo
        if current_time - self.last_action_time <= self.combo_window:
            self.combo_count += 1
            
            # Verificar se alcançou novo nível de combo
            for threshold, data in sorted(self.combo_levels.items()):
                if self.combo_count == threshold:
                    self.combo_multiplier = data["multiplier"]
                    self.on_combo_level_up(self.combo_count, self.combo_multiplier)
                    break
        else:
            # Combo quebrado
            if self.combo_count > 0:
                self.reset_combo()
            self.combo_count = 1
            self.combo_multiplier = 1.0
        
        self.last_action_time = current_time
    
    def reset_combo(self):
        """Reseta o combo."""
        self.combo_count = 0
        self.combo_multiplier = 1.0
    
    def tick(self, dt: float):
        """Verifica se o combo expirou."""
        if self.combo_count > 0:
            elapsed = time.time() - self.last_action_time
            if elapsed > self.combo_window:
                self.reset_combo()
    
    def get_multiplier(self) -> float:
        """Retorna o multiplicador atual do combo."""
        return self.combo_multiplier
    
    def get_combo_info(self) -> Dict:
        """Retorna informações sobre o combo atual."""
        remaining = max(0.0, self.combo_window - (time.time() - self.last_action_time))
        
        return {
            "count": self.combo_count,
            "multiplier": self.combo_multiplier,
            "time_remaining": remaining,
            "is_active": self.combo_count > 0 and remaining > 0
        }
    
    def get_next_combo_threshold(self) -> tuple:
        """Retorna o próximo nível de combo e quantas ações faltam."""
        for threshold in sorted(self.combo_levels.keys()):
            if self.combo_count < threshold:
                return threshold, threshold - self.combo_count
        return None, 0
