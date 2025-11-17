from typing import Dict
from data_models import Upgrade, Sector

class UpgradeSystem:
    def __init__(self, upgrades: Dict[str, Upgrade], sectors: Dict[str, Sector]):
        self.upgrades = upgrades
        self.sectors = sectors
        self.current_multiplier = 1.0

    def apply_upgrade_effects(self):
        # Simple: each upgrade increases all sector multipliers slightly
        total_multiplier = 1.0
        for up in self.upgrades.values():
            if up.level > 0:
                total_multiplier *= (1.0 + (up.level * 0.05))
        self.current_multiplier = total_multiplier
        for s in self.sectors.values():
            s.output_multiplier = total_multiplier * s.event_multiplier
