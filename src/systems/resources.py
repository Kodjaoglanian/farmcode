from typing import Dict
from data_models import Resource, Sector

class ResourceSystem:
    def __init__(self, resources: Dict[str, Resource], sectors: Dict[str, Sector]):
        self.resources = resources
        self.sectors = sectors
        self.production_multiplier = 1.0  # Multiplicador global de produção

    def set_production_multiplier(self, multiplier: float):
        """Define o multiplicador global de produção."""
        self.production_multiplier = multiplier

    def tick(self, dt: float):
        # Passive sector production
        for sector in self.sectors.values():
            if not sector.active:
                continue
            mult = sector.output_multiplier * self.production_multiplier  # Aplicar multiplicador global
            for res_name, rate in sector.base_output.items():
                produced = rate * mult * dt
                r = self.resources[res_name]
                r.amount = min(r.capacity, r.amount + produced)

    def spend(self, costs: Dict[str,float]) -> bool:
        if any(self.resources[k].amount < v for k,v in costs.items()):
            return False
        for k,v in costs.items():
            self.resources[k].amount -= v
        return True
