from typing import Dict, Optional, Callable
from data_models import QuickAction, Resource, PlayerProfile

class QuickActionSystem:
    def __init__(self, actions: Dict[str, QuickAction], resources: Dict[str, Resource], profile: PlayerProfile,
                 on_trigger: Optional[Callable[[QuickAction], None]] = None):
        self.actions = actions
        self.resources = resources
        self.profile = profile
        self.on_trigger = on_trigger

    def tick(self, dt: float):
        for action in self.actions.values():
            if action.remaining > 0:
                action.remaining = max(0.0, action.remaining - dt)

    def trigger(self, key: str) -> bool:
        action = self.actions[key]
        if action.remaining > 0:
            return False
        for res, amount in action.rewards.items():
            r = self.resources.get(res)
            if r:
                r.amount = min(r.capacity, r.amount + amount)
        action.remaining = action.cooldown
        self.profile.total_clicks += 1
        if self.on_trigger:
            self.on_trigger(action)
        return True
