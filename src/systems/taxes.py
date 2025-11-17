"""Sistema de Impostos - Cobrança periódica baseada em produção."""
from typing import Dict, Callable, TYPE_CHECKING

if TYPE_CHECKING:
    from systems.boosts import BoostSystem


class TaxSystem:
    """Gerencia impostos e taxas periódicas."""
    
    def __init__(self, resources: Dict, sectors: Dict, on_tax_collected: Callable = None, boost_system=None):
        self.resources = resources
        self.sectors = sectors
        self.on_tax_collected = on_tax_collected or (lambda amount: None)
        self.boost_system = boost_system  # Referência ao sistema de boosts
        
        self.tax_timer = 0.0
        self.tax_interval = 60.0  # Imposto a cada 60 segundos
        self.tax_rate = 0.15  # 15% dos recursos
        self.last_tax_amount = 0.0
        
    def tick(self, dt: float):
        """Atualiza o temporizador de impostos."""
        self.tax_timer += dt
        
        if self.tax_timer >= self.tax_interval:
            self.collect_taxes()
            self.tax_timer = 0.0
    
    def collect_taxes(self):
        """Cobra impostos baseados em recursos e produção."""
        # Verificar se o boost "sem_custos" está ativo
        if self.boost_system and self.boost_system.has_free_costs_boost():
            self.last_tax_amount = 0.0
            return
        
        total_tax = 0.0
        
        # Imposto sobre Moedas
        if "Moedas" in self.resources:
            coin_tax = self.resources["Moedas"].amount * self.tax_rate
            if coin_tax > 0:
                self.resources["Moedas"].amount -= coin_tax
                total_tax += coin_tax
        
        # Imposto sobre setores ativos (taxa fixa por setor)
        active_sectors = sum(1 for s in self.sectors.values() if s.active)
        sector_tax = active_sectors * 50 * (1 + active_sectors * 0.1)
        
        if "Moedas" in self.resources and sector_tax > 0:
            tax_amount = min(sector_tax, self.resources["Moedas"].amount)
            self.resources["Moedas"].amount -= tax_amount
            total_tax += tax_amount
        
        self.last_tax_amount = total_tax
        
        if total_tax > 0:
            self.on_tax_collected(total_tax)
    
    def get_time_until_next_tax(self) -> float:
        """Retorna tempo até próxima cobrança."""
        return max(0.0, self.tax_interval - self.tax_timer)
    
    def get_estimated_next_tax(self) -> float:
        """Estima quanto será o próximo imposto."""
        estimated = 0.0
        
        if "Moedas" in self.resources:
            estimated += self.resources["Moedas"].amount * self.tax_rate
        
        active_sectors = sum(1 for s in self.sectors.values() if s.active)
        estimated += active_sectors * 50 * (1 + active_sectors * 0.1)
        
        return estimated
