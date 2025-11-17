"""Sistema de Deterioração - Recursos perecíveis."""
from typing import Dict, Callable


class DecaySystem:
    """Gerencia deterioração de recursos perecíveis."""
    
    def __init__(self, resources: Dict, on_decay: Callable = None):
        self.resources = resources
        self.on_decay = on_decay or (lambda res, amount: None)
        
        # Taxa de deterioração por recurso (% por segundo)
        self.decay_rates = {
            "Graos": 0.002,      # 0.2% por segundo = ~12% por minuto
            "Populacao": 0.001,  # 0.1% por segundo = ~6% por minuto
            "Energia": 0.003,    # 0.3% por segundo = ~18% por minuto
        }
        
        self.decay_timer = 0.0
        self.decay_interval = 5.0  # Deteriora a cada 5 segundos
        
    def tick(self, dt: float):
        """Atualiza deterioração."""
        self.decay_timer += dt
        
        if self.decay_timer >= self.decay_interval:
            self.apply_decay()
            self.decay_timer = 0.0
    
    def apply_decay(self):
        """Aplica deterioração aos recursos perecíveis."""
        for res_key, decay_rate in self.decay_rates.items():
            if res_key not in self.resources:
                continue
            
            resource = self.resources[res_key]
            if resource.amount <= 0:
                continue
            
            # Calcular perda (taxa * intervalo * quantidade atual)
            loss = resource.amount * decay_rate * self.decay_interval
            
            if loss > 0.1:  # Só notificar se perder mais de 0.1
                resource.amount = max(0, resource.amount - loss)
                self.on_decay(res_key, loss)
    
    def get_decay_info(self) -> Dict[str, float]:
        """Retorna informações sobre deterioração."""
        info = {}
        for res_key, decay_rate in self.decay_rates.items():
            if res_key in self.resources:
                current = self.resources[res_key].amount
                loss_per_minute = current * decay_rate * 60
                info[res_key] = loss_per_minute
        return info
