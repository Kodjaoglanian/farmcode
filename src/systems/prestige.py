"""Sistema de Prestígio - Reset com bônus permanentes."""
from typing import Dict


class PrestigeSystem:
    """Gerencia o sistema de prestígio e multiplicadores permanentes."""
    
    def __init__(self, resources: Dict, sectors: Dict):
        self.resources = resources
        self.sectors = sectors
        self.prestige_points = 0  # Pontos de prestígio acumulados
        self.multipliers = {
            "production": 0,
            "resource_gain": 0,
            "prestige_gain": 0,
        }
    
    def calculate_prestige_gain(self) -> int:
        """Calcula quantos pontos de prestígio serão ganhos."""
        # Fórmula baseada em recursos totais
        total_value = 0
        if "Moedas" in self.resources:
            total_value += self.resources["Moedas"].amount * 0.1
        if "Artefato" in self.resources:
            total_value += self.resources["Artefato"].amount * 5.0
        if "Gemas" in self.resources:
            total_value += self.resources["Gemas"].amount * 2.0
        if "Energia" in self.resources:
            total_value += self.resources["Energia"].amount * 1.5
        
        # Bonus por multiplicador de prestígio
        bonus = 1.0 + (self.multipliers.get("prestige_gain", 0) * 0.1)
        return int((total_value ** 0.5) * bonus)  # Raiz quadrada para scaling
    
    def do_prestige(self):
        """Executa o prestígio (reseta recursos/setores e ganha pontos)."""
        gain = self.calculate_prestige_gain()
        if gain <= 0:
            return 0
        
        # Ganhar pontos de prestígio
        self.prestige_points += gain
        
        # Resetar recursos (manter moedas iniciais)
        for key in self.resources:
            if key == "Moedas":
                self.resources[key].amount = 150
            else:
                self.resources[key].amount = 0
        
        # Resetar setores
        for sector in self.sectors.values():
            sector.active = False
            sector.level = 1
            sector.output_multiplier = 1.0
        
        return gain
    
    def buy_multiplier(self, mult_type: str) -> bool:
        """Compra um upgrade de multiplicador permanente."""
        cost = self.get_upgrade_cost(mult_type)
        
        if self.prestige_points < cost:
            return False
        
        self.prestige_points -= cost
        self.multipliers[mult_type] = self.multipliers.get(mult_type, 0) + 1
        
        return True
    
    def get_upgrade_cost(self, mult_type: str) -> int:
        """Calcula o custo do próximo upgrade."""
        base_costs = {
            "production": 5,
            "resource_gain": 8,
            "prestige_gain": 10,
        }
        
        base = base_costs.get(mult_type, 10)
        current_level = self.multipliers.get(mult_type, 0)
        
        # Custo aumenta exponencialmente: base * (1.5 ^ level)
        return int(base * (1.5 ** current_level))
    
    def get_production_multiplier(self) -> float:
        """Retorna o multiplicador de produção."""
        return 1.0 + (self.multipliers.get("production", 0) * 0.1)
    
    def get_resource_gain_multiplier(self) -> float:
        """Retorna o multiplicador de ganho de recursos."""
        return 1.0 + (self.multipliers.get("resource_gain", 0) * 0.1)

        times_upgraded = int((current_mult - 1.0) / 0.1)
        return int(base * (1.5 ** times_upgraded))
