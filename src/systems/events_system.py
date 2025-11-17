"""Sistema de Eventos Dinâmicos - Eventos aleatórios que afetam o jogo."""
import random
from dataclasses import dataclass
from typing import Dict, Callable, Optional


@dataclass
class GameEvent:
    """Representa um evento do jogo."""
    title: str
    description: str
    duration: float  # segundos
    effects: Dict[str, float]  # Multiplicadores de produção/custo
    resource_change: Dict[str, float] = None  # Mudanças instantâneas


class EventSystem:
    """Gerencia eventos aleatórios."""
    
    def __init__(self, resources: Dict, on_event_start: Callable = None):
        self.resources = resources
        self.on_event_start = on_event_start or (lambda event: None)
        self.active_event: Optional[GameEvent] = None
        self.event_timer = 0.0
        self.time_until_next = 0.0
        self.event_interval = 90.0  # 1.5 minutos entre eventos
        
        # Pool de eventos possíveis
        self.event_pool = [
            # Eventos positivos
            {
                "title": "🌞 Colheita Abundante",
                "description": "A colheita está excepcional! +50% produção de Grãos",
                "duration": 30.0,
                "effects": {"Fazenda_production": 1.5},
                "resource_change": {"Graos": 100}
            },
            {
                "title": "⛏️ Veio de Minério",
                "description": "Descoberta uma rica veia! +50% produção de Minério",
                "duration": 30.0,
                "effects": {"Mina_production": 1.5},
                "resource_change": {"Minerio": 75}
            },
            {
                "title": "🌲 Floresta Fértil",
                "description": "As árvores crescem rapidamente! +50% produção de Madeira",
                "duration": 30.0,
                "effects": {"Serra_production": 1.5},
                "resource_change": {"Madeira": 60}
            },
            {
                "title": "💎 Descoberta de Gemas",
                "description": "Encontradas gemas raras! +100% produção de Gemas",
                "duration": 25.0,
                "effects": {"MinaGemas_production": 2.0},
                "resource_change": {"Gemas": 20}
            },
            {
                "title": "⚡ Tempestade Elétrica",
                "description": "Raios energizam a Usina! +75% produção de Energia",
                "duration": 20.0,
                "effects": {"Usina_production": 1.75},
                "resource_change": {"Energia": 50}
            },
            {
                "title": "👥 Migração",
                "description": "Novos habitantes chegam! +100 População",
                "duration": 0.0,
                "effects": {},
                "resource_change": {"Populacao": 100}
            },
            {
                "title": "💰 Comerciantes Generosos",
                "description": "Comerciantes pagam preços altos! -30% custos por 40s",
                "duration": 40.0,
                "effects": {"upgrade_cost": 0.7, "craft_cost": 0.7},
                "resource_change": {"Moedas": 200}
            },
            {
                "title": "🎉 Festival",
                "description": "A vila celebra! +25% em todas produções",
                "duration": 45.0,
                "effects": {
                    "Fazenda_production": 1.25,
                    "Mina_production": 1.25,
                    "Serra_production": 1.25,
                    "MinaGemas_production": 1.25,
                    "Usina_production": 1.25,
                    "Vila_production": 1.25
                }
            },
            
            # Eventos negativos
            {
                "title": "🌧️ Tempestade",
                "description": "Chuvas intensas! -30% produção de Grãos",
                "duration": 35.0,
                "effects": {"Fazenda_production": 0.7},
                "resource_change": {"Graos": -50}
            },
            {
                "title": "💥 Desmoronamento",
                "description": "Parte da mina desabou! -40% produção de Minério",
                "duration": 40.0,
                "effects": {"Mina_production": 0.6},
                "resource_change": {"Minerio": -30}
            },
            {
                "title": "🐛 Pragas",
                "description": "Insetos atacam as plantações! -25% produção",
                "duration": 30.0,
                "effects": {"Fazenda_production": 0.75},
                "resource_change": {"Graos": -40}
            },
            {
                "title": "🔧 Equipamentos Quebrados",
                "description": "Máquinas precisam de reparo! +50% custos",
                "duration": 35.0,
                "effects": {"upgrade_cost": 1.5, "craft_cost": 1.5}
            },
            {
                "title": "🌪️ Tornado",
                "description": "Ventos fortes! -20% em todas produções",
                "duration": 25.0,
                "effects": {
                    "Fazenda_production": 0.8,
                    "Mina_production": 0.8,
                    "Serra_production": 0.8,
                    "MinaGemas_production": 0.8,
                    "Usina_production": 0.8,
                    "Vila_production": 0.8
                }
            }
        ]
    
    def tick(self, dt: float):
        """Atualiza o sistema de eventos."""
        if self.active_event:
            self.event_timer -= dt
            if self.event_timer <= 0:
                self.active_event = None
        else:
            self.time_until_next -= dt
            if self.time_until_next <= 0:
                self.spawn_event()
    
    def spawn_event(self):
        """Gera um novo evento aleatório."""
        event_data = random.choice(self.event_pool)
        
        self.active_event = GameEvent(
            title=event_data["title"],
            description=event_data["description"],
            duration=event_data["duration"],
            effects=event_data["effects"],
            resource_change=event_data.get("resource_change")
        )
        
        self.event_timer = self.active_event.duration
        self.time_until_next = self.event_interval + random.uniform(-20, 20)
        
        # Aplicar mudanças instantâneas de recursos
        if self.active_event.resource_change:
            for res_key, amount in self.active_event.resource_change.items():
                if res_key in self.resources:
                    self.resources[res_key].amount = max(0, self.resources[res_key].amount + amount)
        
        self.on_event_start(self.active_event)
    
    def get_production_multiplier(self, sector_key: str) -> float:
        """Retorna o multiplicador de produção para um setor."""
        if not self.active_event:
            return 1.0
        
        effect_key = f"{sector_key}_production"
        return self.active_event.effects.get(effect_key, 1.0)
    
    def get_cost_multiplier(self, cost_type: str = "upgrade") -> float:
        """Retorna o multiplicador de custo."""
        if not self.active_event:
            return 1.0
        
        effect_key = f"{cost_type}_cost"
        return self.active_event.effects.get(effect_key, 1.0)
    
    def get_time_remaining(self) -> float:
        """Retorna tempo restante do evento atual."""
        if not self.active_event:
            return 0.0
        return max(0.0, self.event_timer)
    
    def get_time_until_next(self) -> float:
        """Retorna tempo até o próximo evento."""
        if self.active_event:
            return 0.0
        return max(0.0, self.time_until_next)
