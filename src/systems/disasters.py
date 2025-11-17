"""Sistema de Desastres - Eventos raros que causam grandes perdas."""
import random
from typing import Dict, Callable


class DisasterSystem:
    """Gerencia desastres raros e devastadores."""
    
    def __init__(self, resources: Dict, sectors: Dict, on_disaster: Callable = None):
        self.resources = resources
        self.sectors = sectors
        self.on_disaster = on_disaster or (lambda disaster: None)
        self.insurance_system = None  # Será setado depois
        
        self.disaster_timer = 0.0
        self.disaster_interval = 180.0  # Desastre a cada 3 minutos (em média)
        self.disaster_chance = 0.3  # 30% de chance quando o timer expira
        
        # Pool de desastres
        self.disasters = [
            {
                "name": "🌋 Erupção Vulcânica",
                "description": "Um vulcão entrou em erupção! 50% dos recursos foram destruídos.",
                "effect": self.volcanic_eruption,
            },
            {
                "name": "🦗 Praga de Gafanhotos",
                "description": "Gafanhotos devoraram as plantações! Grãos e População reduzidos.",
                "effect": self.locust_plague,
            },
            {
                "name": "💥 Grande Explosão",
                "description": "Uma explosão destruiu parte da infraestrutura!",
                "effect": self.great_explosion,
            },
            {
                "name": "🌊 Inundação Massiva",
                "description": "Enchentes destruíram recursos e paralisaram setores!",
                "effect": self.massive_flood,
            },
            {
                "name": "🔥 Incêndio Generalizado",
                "description": "Incêndios consumiram Madeira e Energia!",
                "effect": self.widespread_fire,
            },
            {
                "name": "💸 Crise Econômica",
                "description": "O mercado colapsou! 70% das Moedas perdidas!",
                "effect": self.economic_crisis,
            },
            {
                "name": "👻 Maldição Antiga",
                "description": "Uma maldição reduziu a eficiência de todos os setores!",
                "effect": self.ancient_curse,
            },
        ]
    
    def tick(self, dt: float):
        """Atualiza temporizador de desastres."""
        self.disaster_timer += dt
        
        if self.disaster_timer >= self.disaster_interval:
            if random.random() < self.disaster_chance:
                self.trigger_disaster()
            
            # Resetar com variação
            self.disaster_timer = 0.0
            self.disaster_interval = random.uniform(150.0, 240.0)
    
    def trigger_disaster(self):
        """Dispara um desastre aleatório."""
        # Verificar proteção de seguro
        protection = 0.0
        if self.insurance_system and self.insurance_system.has_active_insurance():
            protection = self.insurance_system.get_total_protection()
        
        # Se tem proteção total, cancelar desastre
        if protection >= 1.0:
            return
        
        disaster = random.choice(self.disasters)
        
        # Executar efeito (com proteção aplicada)
        self.current_protection = protection
        disaster["effect"]()
        self.current_protection = 0.0
        
        # Notificar
        self.on_disaster(disaster)
    
    def apply_damage_multiplier(self, base_multiplier: float) -> float:
        """Aplica proteção de seguro ao dano."""
        if hasattr(self, 'current_protection'):
            # Reduz o dano baseado na proteção
            # Ex: 50% proteção = 0.5, então dano vira 1.0 - (1.0-base)*0.5
            damage = 1.0 - ((1.0 - base_multiplier) * (1.0 - self.current_protection))
            return damage
        return base_multiplier
    
    def volcanic_eruption(self):
        """Erupção vulcânica: perde 50% de todos os recursos."""
        multiplier = self.apply_damage_multiplier(0.5)
        for resource in self.resources.values():
            resource.amount *= multiplier
    
    def locust_plague(self):
        """Praga de gafanhotos: perde Grãos e População."""
        if "Graos" in self.resources:
            multiplier = self.apply_damage_multiplier(0.2)
            self.resources["Graos"].amount *= multiplier
        if "Populacao" in self.resources:
            multiplier = self.apply_damage_multiplier(0.3)
            self.resources["Populacao"].amount *= multiplier
    
    def great_explosion(self):
        """Grande explosão: desativa setores aleatórios."""
        active_sectors = [k for k, s in self.sectors.items() if s.active]
        if active_sectors:
            num_to_disable = max(1, len(active_sectors) // 2)
            to_disable = random.sample(active_sectors, num_to_disable)
            
            for sector_key in to_disable:
                self.sectors[sector_key].active = False
                self.sectors[sector_key].level = max(1, self.sectors[sector_key].level - 2)
    
    def massive_flood(self):
        """Inundação massiva: perde recursos e paralisa setores."""
        if "Madeira" in self.resources:
            self.resources["Madeira"].amount *= 0.1
        if "Graos" in self.resources:
            self.resources["Graos"].amount *= 0.3
        
        # Reduz multiplicadores
        for sector in self.sectors.values():
            sector.output_multiplier *= 0.7
    
    def widespread_fire(self):
        """Incêndio: consome Madeira e Energia."""
        if "Madeira" in self.resources:
            self.resources["Madeira"].amount *= 0.1
        if "Energia" in self.resources:
            self.resources["Energia"].amount *= 0.2
        
        # Penalidade em setores
        for key in ["Serra", "Usina"]:
            if key in self.sectors:
                self.sectors[key].active = False
    
    def economic_crisis(self):
        """Crise econômica: perde 70% das Moedas."""
        if "Moedas" in self.resources:
            self.resources["Moedas"].amount *= 0.3
    
    def ancient_curse(self):
        """Maldição antiga: reduz eficiência permanentemente."""
        for sector in self.sectors.values():
            sector.output_multiplier *= 0.85
    
    def get_time_until_next_check(self) -> float:
        """Retorna tempo até próxima verificação de desastre."""
        return max(0.0, self.disaster_interval - self.disaster_timer)
