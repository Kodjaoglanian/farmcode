"""Sistema de Boosts Temporários - Aumentos temporários de produção."""
from typing import Dict, Callable


class BoostSystem:
    """Gerencia boosts temporários que o jogador pode comprar."""
    
    def __init__(self, resources: Dict, on_boost_activated: Callable = None):
        self.resources = resources
        self.on_boost_activated = on_boost_activated or (lambda boost_type: None)
        
        # Boosts ativos {tipo: {multiplier, duration}}
        self.active_boosts = {}
        
        # Tipos de boost disponíveis
        self.boost_types = {
            "producao_2x": {
                "name": "Produção 2x",
                "cost": 300,
                "duration": 60.0,
                "multiplier": 2.0,
                "description": "Dobra produção de todos setores por 60s",
                "icon": "⚡"
            },
            "producao_3x": {
                "name": "Produção 3x",
                "cost": 800,
                "duration": 45.0,
                "multiplier": 3.0,
                "description": "Triplica produção de todos setores por 45s",
                "icon": "🔥"
            },
            "producao_5x": {
                "name": "Produção 5x",
                "cost": 2000,
                "duration": 30.0,
                "multiplier": 5.0,
                "description": "Quintuplica produção de todos setores por 30s",
                "icon": "💥"
            },
            "sem_custos": {
                "name": "Sem Custos",
                "cost": 1500,
                "duration": 60.0,
                "multiplier": 1.0,  # Não afeta produção
                "description": "Impostos, manutenção e salários grátis por 60s",
                "icon": "💰"
            },
            "sorte": {
                "name": "Super Sorte",
                "cost": 1000,
                "duration": 90.0,
                "multiplier": 1.0,
                "description": "Caravanas com 50% mais ofertas por 90s",
                "icon": "🍀"
            },
        }
    
    def tick(self, dt: float):
        """Atualiza boosts ativos."""
        expired = []
        for boost_type, data in self.active_boosts.items():
            data["remaining"] -= dt
            if data["remaining"] <= 0:
                expired.append(boost_type)
        
        for boost_type in expired:
            del self.active_boosts[boost_type]
    
    def buy_boost(self, boost_type: str):
        """Compra e ativa um boost."""
        if boost_type not in self.boost_types:
            return False, "Boost não encontrado."
        
        boost_info = self.boost_types[boost_type]
        cost = boost_info["cost"]
        
        if "Moedas" not in self.resources:
            return False, "Recurso de moedas não disponível."
        
        if self.resources["Moedas"].amount < cost:
            return False, f"Moedas insuficientes. Necessário: {cost:.0f}"
        
        if boost_type in self.active_boosts:
            return False, f"Boost {boost_info['name']} já está ativo!"
        
        # Cobrar
        self.resources["Moedas"].amount -= cost
        
        # Ativar boost
        self.active_boosts[boost_type] = {
            "multiplier": boost_info["multiplier"],
            "remaining": boost_info["duration"]
        }
        
        self.on_boost_activated(boost_type)
        return True, f"⚡ Boost {boost_info['name']} ativado!"
    
    def get_production_multiplier(self) -> float:
        """Retorna multiplicador total de produção dos boosts."""
        multiplier = 1.0
        for boost_type, data in self.active_boosts.items():
            if boost_type.startswith("producao_"):
                multiplier *= data["multiplier"]
        return multiplier
    
    def has_free_costs_boost(self) -> bool:
        """Verifica se tem boost de custos grátis ativo."""
        return "sem_custos" in self.active_boosts
    
    def has_luck_boost(self) -> bool:
        """Verifica se tem boost de sorte ativo."""
        return "sorte" in self.active_boosts
    
    def get_active_boosts_info(self) -> Dict:
        """Retorna informações dos boosts ativos."""
        return self.active_boosts.copy()
