import time
from typing import Dict
from typing import Optional, Callable
from data_models import Mission, Resource

class MissionSystem:
    def __init__(self, missions: Dict[str, Mission], resources: Dict[str, Resource], on_complete: Optional[Callable[[Mission], None]] = None):
        self.missions = missions
        self.resources = resources
        self.on_complete = on_complete

    def tick(self, dt: float):
        day = int(time.time() // 86400)
        for m in self.missions.values():
            if m.daily and m.last_reset_day != day:
                m.completed = False
                m.progress_cache = {}
                m.last_reset_day = day
            if not m.completed:
                # progress check
                if all(self.resources[k].amount >= v for k,v in m.target.items()):
                    m.completed = True
                    if self.on_complete:
                        self.on_complete(m)
