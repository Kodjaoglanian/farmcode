"""Sistema de Salários - Trabalhadores exigem pagamento periódico."""
from typing import Dict, Callable, TYPE_CHECKING

if TYPE_CHECKING:
    from systems.boosts import BoostSystem


class SalarySystem:
    """Gerencia pagamento de salários para trabalhadores."""
    
    def __init__(self, resources: Dict, worker_system, on_salary_paid: Callable = None, on_salary_failed: Callable = None, boost_system=None):
        self.resources = resources
        self.worker_system = worker_system
        self.on_salary_paid = on_salary_paid or (lambda amount: None)
        self.on_salary_failed = on_salary_failed or (lambda: None)
        self.boost_system = boost_system  # Referência ao sistema de boosts
        
        self.salary_timer = 0.0
        self.salary_interval = 40.0  # Salários a cada 40 segundos
        
    def tick(self, dt: float):
        """Atualiza temporizador de salários."""
        self.salary_timer += dt
        
        if self.salary_timer >= self.salary_interval:
            self.pay_salaries()
            self.salary_timer = 0.0
    
    def calculate_total_salary(self) -> float:
        """Calcula salário total devido."""
        total = 0.0
        
        # Salário por trabalhador
        for worker_id, data in self.worker_system.workers.items():
            count = data.get("count", 0)
            level = data.get("level", 1)
            
            # Salário base por tipo
            base_salary = {
                "auto_clicker": 15,
                "production_booster": 25,
                "cost_reducer": 30,
            }
            
            salary_per_worker = base_salary.get(worker_id, 20) * level
            total += count * salary_per_worker
        
        return total
    
    def pay_salaries(self):
        """Paga salários aos trabalhadores."""
        # Verificar se o boost "sem_custos" está ativo
        if self.boost_system and self.boost_system.has_free_costs_boost():
            return  # Salários grátis!
        
        total_salary = self.calculate_total_salary()
        
        if total_salary == 0:
            return
        
        if "Moedas" in self.resources and self.resources["Moedas"].amount >= total_salary:
            # Pagar salário
            self.resources["Moedas"].amount -= total_salary
            self.on_salary_paid(total_salary)
        else:
            # Não tem dinheiro: trabalhadores ficam menos eficientes
            self.apply_salary_penalty()
            self.on_salary_failed()
    
    def apply_salary_penalty(self):
        """Aplica penalidade por não pagar salários."""
        # Reduzir eficiência dos trabalhadores temporariamente
        # (isso seria aplicado no WorkerSystem, mas aqui fazemos uma simulação)
        pass
    
    def get_time_until_next_salary(self) -> float:
        """Retorna tempo até próximo pagamento."""
        return max(0.0, self.salary_interval - self.salary_timer)
