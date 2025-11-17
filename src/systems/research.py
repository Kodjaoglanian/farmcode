"""Sistema de pesquisa/tecnologia."""
from dataclasses import dataclass, field
from typing import Dict, List, Callable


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
    effects: Dict[str, any] = field(default_factory=dict)


class ResearchSystem:
    """Gerencia tecnologias e desbloqueios."""
    
    def __init__(self, researches: Dict[str, Research], resources: Dict, on_complete: Callable = None):
        self.researches = researches
        self.resources = resources
        self.on_complete = on_complete or (lambda r: None)
        self.active_research = None
    
    def can_research(self, key: str) -> bool:
        """Verifica se pode iniciar pesquisa."""
        research = self.researches.get(key)
        if not research or research.unlocked or research.researching:
            return False
        
        # Verificar pré-requisitos
        for prereq in research.prerequisites:
            if not self.researches.get(prereq, Research("", "", "", {})).unlocked:
                return False
        
        # Verificar recursos
        for res_key, amount in research.cost.items():
            if self.resources.get(res_key).amount < amount:
                return False
        
        return True
    
    def start_research(self, key: str) -> bool:
        """Inicia uma pesquisa."""
        if not self.can_research(key):
            return False
        
        research = self.researches[key]
        
        # Descontar recursos
        for res_key, amount in research.cost.items():
            self.resources[res_key].amount -= amount
        
        research.researching = True
        research.progress = 0.0
        self.active_research = key
        return True
    
    def tick(self, dt: float):
        """Avança progresso da pesquisa ativa."""
        if not self.active_research:
            return
        
        research = self.researches[self.active_research]
        if not research.researching:
            return
        
        research.progress += dt
        
        if research.progress >= research.time_sec:
            research.researching = False
            research.unlocked = True
            research.progress = 0.0
            self.on_complete(research)
            self.active_research = None
