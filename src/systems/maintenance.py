"""Sistema de Manutenção - Setores consomem recursos para se manter ativos."""
from typing import Dict, Callable, TYPE_CHECKING

if TYPE_CHECKING:
    from systems.boosts import BoostSystem


class MaintenanceSystem:
    """Gerencia manutenção de setores."""
    
    def __init__(self, resources: Dict, sectors: Dict, on_maintenance_failed: Callable = None, boost_system=None):
        self.resources = resources
        self.sectors = sectors
        self.on_maintenance_failed = on_maintenance_failed or (lambda sector_name: None)
        self.boost_system = boost_system  # Referência ao sistema de boosts
        
        self.maintenance_timer = 0.0
        self.maintenance_interval = 45.0  # Manutenção a cada 45 segundos
        
        # Custos de manutenção por setor
        self.maintenance_costs = {
            "Fazenda": {"Moedas": 20, "Madeira": 5},
            "Mina": {"Moedas": 30, "Madeira": 8},
            "Serra": {"Moedas": 25, "Madeira": 3},
            "MinaGemas": {"Moedas": 50, "Minerio": 15},
            "Usina": {"Moedas": 60, "Energia": 10},
            "Vila": {"Moedas": 40, "Graos": 20},
        }
    
    def tick(self, dt: float):
        """Atualiza manutenção."""
        self.maintenance_timer += dt
        
        if self.maintenance_timer >= self.maintenance_interval:
            self.perform_maintenance()
            self.maintenance_timer = 0.0
    
    def perform_maintenance(self):
        """Cobra manutenção de todos os setores ativos."""
        # Verificar se o boost "sem_custos" está ativo
        if self.boost_system and self.boost_system.has_free_costs_boost():
            return  # Manutenção grátis!
        
        for sector_key, sector in self.sectors.items():
            if not sector.active:
                continue
            
            costs = self.maintenance_costs.get(sector_key, {})
            
            # Aumentar custo baseado no nível
            adjusted_costs = {k: v * (1 + sector.level * 0.2) for k, v in costs.items()}
            
            # Verificar se tem recursos
            can_afford = all(
                self.resources.get(res_key).amount >= amount
                for res_key, amount in adjusted_costs.items()
                if res_key in self.resources
            )
            
            if can_afford:
                # Cobrar manutenção
                for res_key, amount in adjusted_costs.items():
                    if res_key in self.resources:
                        self.resources[res_key].amount -= amount
            else:
                # Desativar setor por falta de manutenção
                sector.active = False
                sector.output_multiplier *= 0.5  # Penalidade de 50%
                self.on_maintenance_failed(sector.name)
    
    def get_time_until_next_maintenance(self) -> float:
        """Retorna tempo até próxima manutenção."""
        return max(0.0, self.maintenance_interval - self.maintenance_timer)
    
    def get_sector_maintenance_cost(self, sector_key: str) -> Dict[str, float]:
        """Retorna custo de manutenção de um setor."""
        if sector_key not in self.sectors:
            return {}
        
        sector = self.sectors[sector_key]
        costs = self.maintenance_costs.get(sector_key, {})
        
        return {k: v * (1 + sector.level * 0.2) for k, v in costs.items()}
