from typing import Dict
from data_models import Achievement, Resource, PlayerProfile

class AchievementSystem:
    def __init__(self, achievements: Dict[str, Achievement], resources: Dict[str, Resource], profile: PlayerProfile):
        self.achievements = achievements
        self.resources = resources
        self.profile = profile

    def tick(self, dt: float):
        for a in self.achievements.values():
            if not a.unlocked:
                cond_met = True
                for k,v in a.condition.items():
                    if k == 'play_time_sec':
                        if self.profile.play_time_sec < v:
                            cond_met = False
                            break
                    else:
                        if self.resources[k].amount < v:
                            cond_met = False
                            break
                if cond_met:
                    a.unlocked = True
