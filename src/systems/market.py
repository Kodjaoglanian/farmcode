import random
from typing import Dict
from data_models import Resource

class MarketSystem:
    def __init__(self, resources: Dict[str, Resource], currency_key: str = 'Moedas'):
        self.resources = resources
        self.prices = {k: 1.0 for k in resources.keys()}
        self.base_prices = {k: 1.0 for k in resources.keys()}
        self.time_acc = 0.0
        self.currency_key = currency_key
        self.price_momentum = {k: 0.0 for k in resources.keys()}
        self.demand_factor = {k: 1.0 for k in resources.keys()}

    def tick(self, dt: float):
        self.time_acc += dt
        if self.time_acc >= 5.0:  # update prices every 5 seconds
            self.time_acc = 0.0
            for k in self.prices.keys():
                if k == self.currency_key:
                    continue
                
                # IA: Calcular demanda baseada no estoque do jogador
                player_stock = self.resources[k].amount
                stock_factor = 1.0
                if player_stock > 1000:
                    stock_factor = 0.8  # Muito estoque = preço cai (oferta alta)
                elif player_stock > 500:
                    stock_factor = 0.9
                elif player_stock < 100:
                    stock_factor = 1.2  # Pouco estoque = preço sobe (escassez)
                elif player_stock < 50:
                    stock_factor = 1.3
                
                # IA: Momentum (tendência de mercado)
                random_change = random.uniform(-0.1, 0.12)
                self.price_momentum[k] = self.price_momentum[k] * 0.7 + random_change * 0.3
                
                # IA: Combinação de fatores
                total_change = (self.price_momentum[k] + (stock_factor - 1.0) * 0.5)
                new_price = self.prices[k] * (1.0 + total_change)
                
                # Limitar variação para evitar preços extremos
                min_price = self.base_prices[k] * 0.3
                max_price = self.base_prices[k] * 3.0
                self.prices[k] = max(min_price, min(max_price, new_price))

    def buy(self, res: str, amount: float) -> bool:
        cost = self.prices[res] * amount
        money = self.resources.get(self.currency_key)
        if not money or money.amount < cost:
            return False
        money.amount -= cost
        self.resources[res].amount = min(self.resources[res].capacity, self.resources[res].amount + amount)
        return True

    def sell(self, res: str, amount: float) -> bool:
        r = self.resources[res]
        if r.amount < amount:
            return False
        r.amount -= amount
        coins = self.resources.get(self.currency_key)
        if coins:
            coins.amount += self.prices[res] * amount * 0.9  # tax
        return True
    
    def sell_all(self, res: str) -> tuple:
        """Vende todo o estoque de um recurso."""
        r = self.resources[res]
        amount = r.amount
        if amount <= 0:
            return False, 0.0
        
        r.amount = 0
        value = self.prices[res] * amount * 0.9  # 10% de taxa
        coins = self.resources.get(self.currency_key)
        if coins:
            coins.amount += value
        return True, value
