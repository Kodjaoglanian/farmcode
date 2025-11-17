"""Sistema de Desafios Diários - Missões que resetam diariamente."""
from typing import Dict, Callable
import time


class DailyChallengeSystem:
    """Gerencia desafios que resetam a cada 24h."""
    
    def __init__(self, resources: Dict, on_challenge_complete: Callable = None):
        self.resources = resources
        self.on_challenge_complete = on_challenge_complete or (lambda challenge_name, reward: None)
        
        self.last_reset_time = time.time()
        self.reset_interval = 86400  # 24 horas (para teste, pode reduzir para 300 = 5min)
        
        self.challenges = {
            "produtor": {
                "name": "Produtor Eficiente",
                "description": "Produza 1000 de qualquer recurso",
                "target": 1000,
                "progress": 0,
                "completed": False,
                "reward": {"Moedas": 500, "Gemas": 10},
                "emoji": "⚒️"
            },
            "colecionador": {
                "name": "Colecionador",
                "description": "Acumule 5000 Moedas",
                "target": 5000,
                "progress": 0,
                "completed": False,
                "reward": {"Moedas": 1000, "Gemas": 25},
                "emoji": "💰"
            },
            "comerciante": {
                "name": "Comerciante Astuto",
                "description": "Faça 20 transações no mercado",
                "target": 20,
                "progress": 0,
                "completed": False,
                "reward": {"Moedas": 750, "Gemas": 15},
                "emoji": "🏪"
            },
            "gestor": {
                "name": "Gestor Competente",
                "description": "Ative 4 setores diferentes",
                "target": 4,
                "progress": 0,
                "completed": False,
                "reward": {"Moedas": 600, "Gemas": 20},
                "emoji": "🏗️"
            },
            "sobrevivente": {
                "name": "Sobrevivente",
                "description": "Sobreviva sem falir por 10 minutos",
                "target": 600,  # 600 segundos
                "progress": 0,
                "completed": False,
                "reward": {"Moedas": 2000, "Gemas": 50},
                "emoji": "🛡️"
            }
        }
    
    def tick(self, dt: float):
        """Atualiza desafios e verifica reset."""
        # Verificar se passou 24h para reset
        if time.time() - self.last_reset_time >= self.reset_interval:
            self.reset_challenges()
        
        # Atualizar progresso de "sobrevivente"
        if not self.challenges["sobrevivente"]["completed"]:
            self.challenges["sobrevivente"]["progress"] += dt
            if self.challenges["sobrevivente"]["progress"] >= self.challenges["sobrevivente"]["target"]:
                self.complete_challenge("sobrevivente")
    
    def reset_challenges(self):
        """Reseta todos os desafios."""
        for challenge in self.challenges.values():
            challenge["progress"] = 0
            challenge["completed"] = False
        self.last_reset_time = time.time()
    
    def update_progress(self, challenge_key: str, amount: float):
        """Atualiza progresso de um desafio."""
        if challenge_key not in self.challenges:
            return
        
        challenge = self.challenges[challenge_key]
        
        if challenge["completed"]:
            return
        
        challenge["progress"] += amount
        
        if challenge["progress"] >= challenge["target"]:
            self.complete_challenge(challenge_key)
    
    def complete_challenge(self, challenge_key: str):
        """Completa um desafio e dá recompensa."""
        challenge = self.challenges[challenge_key]
        
        if challenge["completed"]:
            return
        
        challenge["completed"] = True
        
        # Dar recompensas
        for res_key, amount in challenge["reward"].items():
            if res_key in self.resources:
                self.resources[res_key].amount += amount
        
        self.on_challenge_complete(challenge["name"], challenge["reward"])
    
    def get_active_challenges(self) -> Dict:
        """Retorna desafios não completados."""
        return {k: v for k, v in self.challenges.items() if not v["completed"]}
    
    def get_completed_today(self) -> int:
        """Retorna quantos desafios foram completados hoje."""
        return sum(1 for c in self.challenges.values() if c["completed"])
    
    def get_time_until_reset(self) -> float:
        """Retorna tempo até próximo reset."""
        return max(0.0, self.reset_interval - (time.time() - self.last_reset_time))
