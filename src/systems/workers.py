"""Sistema de Trabalhadores - Automação e assistentes."""
from typing import Dict, Callable


class WorkerSystem:
    """Gerencia trabalhadores e suas automações."""
    
    def __init__(self, resources: Dict, on_auto_click: Callable = None):
        self.resources = resources
        self.on_auto_click = on_auto_click or (lambda name, res, amt: None)
        self.auto_click_timer = 0.0
        self.auto_click_interval = 2.0  # Auto-click a cada 2 segundos
        
        # Dados dos trabalhadores {worker_id: {count: int, level: int}}
        self.workers = {
            "auto_clicker": {"count": 0, "level": 1},
            "production_booster": {"count": 0, "level": 1},
            "cost_reducer": {"count": 0, "level": 1},
        }
    
    def hire_worker(self, worker_id: str):
        """Contrata um trabalhador."""
        if worker_id in self.workers:
            self.workers[worker_id]["count"] += 1
    
    def upgrade_worker(self, worker_id: str):
        """Melhora um trabalhador."""
        if worker_id in self.workers:
            self.workers[worker_id]["level"] += 1
    
    def get_worker_cost(self, worker_id: str) -> float:
        """Calcula o custo para contratar próximo trabalhador."""
        count = self.workers.get(worker_id, {}).get("count", 0)
        base_costs = {
            "auto_clicker": 100,
            "production_booster": 200,
            "cost_reducer": 300,
        }
        base = base_costs.get(worker_id, 100)
        return base * (1.5 ** count)
    
    def get_upgrade_cost(self, worker_id: str) -> float:
        """Calcula o custo para melhorar trabalhador."""
        level = self.workers.get(worker_id, {}).get("level", 1)
        base_costs = {
            "auto_clicker": 150,
            "production_booster": 250,
            "cost_reducer": 350,
        }
        base = base_costs.get(worker_id, 150)
        return base * (1.8 ** level)
    
    def tick(self, dt: float):
        """Atualiza trabalhadores - auto-cliques, etc."""
        # Auto-clicker: gera recursos automaticamente
        auto_clicker_count = self.workers.get("auto_clicker", {}).get("count", 0)
        auto_clicker_level = self.workers.get("auto_clicker", {}).get("level", 1)
        
        if auto_clicker_count > 0:
            self.auto_click_timer += dt
            
            if self.auto_click_timer >= self.auto_click_interval:
                # Cada auto-clicker gera recursos
                amount = (auto_clicker_count * auto_clicker_level * 10)
                self.on_auto_click("auto_clicker", "Graos", amount)
                self.auto_click_timer = 0.0
    
    def get_production_boost(self) -> float:
        """Retorna boost total de produção dos trabalhadores."""
        booster_count = self.workers.get("production_booster", {}).get("count", 0)
        booster_level = self.workers.get("production_booster", {}).get("level", 1)
        
        # Cada production_booster aumenta produção em 5% * level
        return 1.0 + (booster_count * booster_level * 0.05)
    
    def get_cost_reduction(self) -> float:
        """Retorna redução de custos dos trabalhadores."""
        reducer_count = self.workers.get("cost_reducer", {}).get("count", 0)
        reducer_level = self.workers.get("cost_reducer", {}).get("level", 1)
        
        # Cada cost_reducer reduz custos em 3% * level
        reduction = reducer_count * reducer_level * 0.03
        
        # Multiplicador de custo (0.97 = 3% de redução)
        return max(0.5, 1.0 - reduction)  # Máximo 50% de redução
