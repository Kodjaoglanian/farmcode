import random
from typing import List, Dict, Callable, Optional
from data_models import Sector

class EventSystem:
    def __init__(self, sectors: Dict[str, Sector], on_event: Optional[Callable[[str], None]] = None):
        self.sectors = sectors
        self.active_events: List[Dict] = []
        self.timer = 0.0
        self.on_event = on_event

    def tick(self, dt: float):
        self.timer += dt
        # spawn event every ~30s
        if self.timer >= 30.0:
            self.timer = 0.0
            self._spawn_event()
        # expire events
        for ev in list(self.active_events):
            ev['remaining'] -= dt
            if ev['remaining'] <= 0:
                # revert multiplier
                for s in self.sectors.values():
                    s.event_multiplier /= ev['mult']
                self.active_events.remove(ev)
                if self.on_event:
                    self.on_event(f"Evento terminou: {ev['desc']}")

    def _spawn_event(self):
        mult = random.choice([1.2, 1.3, 0.8, 0.7])
        duration = random.randint(10,20)
        ev = {'mult': mult, 'remaining': float(duration), 'desc': f"Evento: multiplicador {mult:.2f} por {duration}s"}
        self.active_events.append(ev)
        for s in self.sectors.values():
            s.event_multiplier *= mult
        if self.on_event:
            self.on_event(ev['desc'])
