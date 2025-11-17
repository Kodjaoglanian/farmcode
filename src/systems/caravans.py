"""Sistema de Caravanas - Comerciantes viajantes com ofertas especiais."""
import random
from dataclasses import dataclass, field
from typing import Dict, Callable, List


@dataclass
class CaravanOffer:
    """Representa uma oferta de caravana."""
    offer_type: str  # 'buy', 'sell', 'trade'
    resource_key: str
    amount: float
    cost: Dict[str, float] = field(default_factory=dict)
    discount: float = 0.0  # Percentual de desconto
    bonus: float = 0.0  # Recursos extras


class CaravanSystem:
    """Gerencia caravanas de comerciantes."""
    
    def __init__(self, resources: Dict, on_arrival: Callable = None):
        self.resources = resources
        self.on_arrival = on_arrival or (lambda: None)
        self.current_caravan: List[CaravanOffer] = []
        self.time_until_next = 0.0
        self.caravan_interval = 120.0  # 2 minutos entre caravanas
        self.caravan_duration = 60.0  # Caravana fica 1 minuto
        self.caravan_active = False
        self.caravan_timer = 0.0
    
    def tick(self, dt: float):
        """Atualiza o sistema de caravanas."""
        if self.caravan_active:
            self.caravan_timer -= dt
            if self.caravan_timer <= 0:
                self.caravan_active = False
                self.current_caravan = []
        else:
            self.time_until_next -= dt
            if self.time_until_next <= 0:
                self.spawn_caravan()
    
    def spawn_caravan(self):
        """Gera uma nova caravana com ofertas."""
        self.caravan_active = True
        self.caravan_timer = self.caravan_duration
        self.current_caravan = []
        
        # Gerar 3-5 ofertas aleatórias
        num_offers = random.randint(3, 5)
        
        resources_pool = ["Graos", "Minerio", "Madeira", "Gemas", "Energia"]
        
        for _ in range(num_offers):
            offer_type = random.choice(["buy", "sell", "trade"])
            resource = random.choice(resources_pool)
            
            if offer_type == "buy":
                # Caravana quer comprar seus recursos por um bom preço
                amount = random.uniform(50, 200)
                coins_offered = amount * random.uniform(1.2, 2.0)  # 20-100% bonus
                
                offer = CaravanOffer(
                    offer_type="buy",
                    resource_key=resource,
                    amount=amount,
                    cost={"Moedas": -coins_offered},  # Negativo = você recebe
                    bonus=0.5  # 50% bonus
                )
            
            elif offer_type == "sell":
                # Caravana vende recursos com desconto
                amount = random.uniform(100, 300)
                discount = random.uniform(0.2, 0.4)  # 20-40% desconto
                normal_price = amount * 1.0
                
                offer = CaravanOffer(
                    offer_type="sell",
                    resource_key=resource,
                    amount=amount,
                    cost={"Moedas": normal_price * (1 - discount)},
                    discount=discount
                )
            
            else:  # trade
                # Troca de recursos
                other_resource = random.choice([r for r in resources_pool if r != resource])
                amount = random.uniform(50, 150)
                trade_amount = amount * random.uniform(0.7, 1.3)
                
                offer = CaravanOffer(
                    offer_type="trade",
                    resource_key=resource,
                    amount=amount,
                    cost={other_resource: trade_amount}
                )
            
            self.current_caravan.append(offer)
        
        self.time_until_next = self.caravan_interval
        self.on_arrival()
    
    def accept_offer(self, offer_index: int) -> bool:
        """Aceita uma oferta da caravana."""
        if not self.caravan_active or offer_index >= len(self.current_caravan):
            return False
        
        offer = self.current_caravan[offer_index]
        
        # Verificar se tem recursos suficientes
        for res_key, amount in offer.cost.items():
            if amount > 0 and self.resources.get(res_key).amount < amount:
                return False
        
        # Executar a transação
        for res_key, amount in offer.cost.items():
            if amount > 0:
                self.resources[res_key].amount -= amount
            else:
                self.resources[res_key].amount += abs(amount)
        
        # Adicionar o recurso comprado/trocado
        if offer.offer_type in ["sell", "trade"]:
            self.resources[offer.resource_key].amount += offer.amount
        elif offer.offer_type == "buy":
            # Caravana compra de você
            if self.resources[offer.resource_key].amount >= offer.amount:
                self.resources[offer.resource_key].amount -= offer.amount
            else:
                return False
        
        # Remover oferta aceita
        self.current_caravan.pop(offer_index)
        
        return True
    
    def get_time_until_next(self) -> float:
        """Retorna tempo até próxima caravana."""
        if self.caravan_active:
            return 0.0
        return max(0.0, self.time_until_next)
    
    def get_time_remaining(self) -> float:
        """Retorna tempo restante da caravana atual."""
        if not self.caravan_active:
            return 0.0
        return max(0.0, self.caravan_timer)
