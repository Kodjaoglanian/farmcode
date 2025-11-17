from dataclasses import dataclass, field
from typing import Dict, List, Optional
import time

@dataclass
class Research:
    """Representa uma tecnologia pesquisável."""
    key: str
    name: str
    description: str
    cost: Dict[str, float]
    time_sec: float = 30.0
    unlocked: bool = False
    researching: bool = False
    progress: float = 0.0
    prerequisites: List[str] = field(default_factory=list)

@dataclass
class Resource:
    name: str
    amount: float = 0.0
    capacity: float = 1e9
    base_rate: float = 0.0  # per second

@dataclass
class Sector:
    name: str
    level: int = 1
    base_output: Dict[str, float] = field(default_factory=dict)  # resource -> per second
    upgrade_cost: Dict[str, float] = field(default_factory=dict)
    output_multiplier: float = 1.0
    event_multiplier: float = 1.0
    active: bool = False
    activation_cost: Dict[str, float] = field(default_factory=dict)

@dataclass
class Upgrade:
    key: str
    name: str
    description: str
    level: int = 0
    max_level: int = 10
    cost_curve: Dict[str, float] = field(default_factory=dict)  # base costs
    effect_multiplier: float = 1.15

    def current_costs(self) -> Dict[str,float]:
        return {r: v * (1.4 ** self.level) for r,v in self.cost_curve.items()}

@dataclass
class CraftRecipe:
    key: str
    inputs: Dict[str, float]
    outputs: Dict[str, float]
    time_sec: float
    progress: float = 0.0
    active: bool = False

@dataclass
class Achievement:
    key: str
    name: str
    condition: Dict[str, float]  # resource >= value or other numeric metrics
    unlocked: bool = False

@dataclass
class Mission:
    key: str
    description: str
    target: Dict[str, float]
    progress_cache: Dict[str, float] = field(default_factory=dict)
    completed: bool = False
    daily: bool = True
    last_reset_day: int = field(default_factory=lambda: int(time.time() // 86400))

@dataclass
class PlayerProfile:
    play_time_sec: float = 0.0
    total_clicks: int = 0
    start_time: float = field(default_factory=lambda: time.time())
    prestige_count: int = 0

@dataclass
class QuickAction:
    key: str
    label: str
    rewards: Dict[str, float]
    cooldown: float
    description: str
    remaining: float = 0.0

@dataclass
class TutorialStep:
    key: str
    message: str
    target_event: str
    hint: str
    completed: bool = False

@dataclass
class NotificationEntry:
    text: str
    timestamp: float
