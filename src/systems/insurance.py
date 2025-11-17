"""Sistema de Seguros - Proteção contra desastres."""
from typing import Dict, Callable


class InsuranceSystem:
    """Gerencia seguros contra desastres."""
    
    def __init__(self, resources: Dict, on_insurance_bought: Callable = None):
        self.resources = resources
        self.on_insurance_bought = on_insurance_bought or (lambda ins_type: None)
        
        # Seguros ativos {tipo: tempo_restante}
        self.active_insurances = {}
        
        # Tipos de seguro
        self.insurance_types = {
            "basico": {
                "name": "Seguro Básico",
                "cost": 500,
                "duration": 120.0,  # 2 minutos
                "protection": 0.5,  # Reduz dano em 50%
                "description": "Reduz danos de desastres em 50%",
            },
            "premium": {
                "name": "Seguro Premium",
                "cost": 1500,
                "duration": 180.0,  # 3 minutos
                "protection": 0.75,  # Reduz dano em 75%
                "description": "Reduz danos de desastres em 75%",
            },
            "total": {
                "name": "Seguro Total",
                "cost": 3000,
                "duration": 120.0,  # 2 minutos
                "protection": 1.0,  # Imunidade total
                "description": "Imunidade completa contra desastres",
            },
        }
    
    def tick(self, dt: float):
        """Atualiza duração dos seguros."""
        expired = []
        for ins_type, remaining in self.active_insurances.items():
            remaining -= dt
            if remaining <= 0:
                expired.append(ins_type)
            else:
                self.active_insurances[ins_type] = remaining
        
        for ins_type in expired:
            del self.active_insurances[ins_type]
    
    def buy_insurance(self, ins_type: str) -> bool:
        """Compra um seguro."""
        if ins_type not in self.insurance_types:
            return False
        
        cost = self.insurance_types[ins_type]["cost"]
        
        if "Moedas" not in self.resources:
            return False
        
        if self.resources["Moedas"].amount < cost:
            return False
        
        # Cobrar
        self.resources["Moedas"].amount -= cost
        
        # Ativar seguro
        duration = self.insurance_types[ins_type]["duration"]
        self.active_insurances[ins_type] = duration
        
        self.on_insurance_bought(ins_type)
        return True
    
    def get_total_protection(self) -> float:
        """Retorna proteção total atual."""
        if not self.active_insurances:
            return 0.0
        
        # Pega o melhor seguro ativo
        max_protection = 0.0
        for ins_type in self.active_insurances:
            protection = self.insurance_types[ins_type]["protection"]
            max_protection = max(max_protection, protection)
        
        return max_protection
    
    def has_active_insurance(self) -> bool:
        """Verifica se tem algum seguro ativo."""
        return len(self.active_insurances) > 0
    
    def get_active_insurances_info(self) -> Dict[str, float]:
        """Retorna informações dos seguros ativos."""
        return self.active_insurances.copy()
