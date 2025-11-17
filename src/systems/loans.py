"""Sistema de Empréstimos - Pegar dinheiro emprestado com juros."""
from typing import Dict, Callable, List
from dataclasses import dataclass


@dataclass
class Loan:
    """Representa um empréstimo."""
    amount: float
    interest_rate: float
    remaining_payments: int
    payment_amount: float
    payment_timer: float = 0.0
    payment_interval: float = 30.0  # Parcelas a cada 30 segundos


class LoanSystem:
    """Gerencia empréstimos."""
    
    def __init__(self, resources: Dict, on_loan_taken: Callable = None, on_payment_made: Callable = None, on_loan_defaulted: Callable = None):
        self.resources = resources
        self.on_loan_taken = on_loan_taken or (lambda amount: None)
        self.on_payment_made = on_payment_made or (lambda amount: None)
        self.on_loan_defaulted = on_loan_defaulted or (lambda: None)
        
        self.active_loans: List[Loan] = []
        
        # Opções de empréstimo
        self.loan_options = {
            "pequeno": {
                "name": "Empréstimo Pequeno",
                "amount": 500,
                "interest_rate": 0.1,  # 10%
                "payments": 3,
                "description": "500 Moedas com 10% de juros (3x de 183)",
            },
            "medio": {
                "name": "Empréstimo Médio",
                "amount": 1500,
                "interest_rate": 0.15,  # 15%
                "payments": 5,
                "description": "1500 Moedas com 15% de juros (5x de 345)",
            },
            "grande": {
                "name": "Empréstimo Grande",
                "amount": 5000,
                "interest_rate": 0.2,  # 20%
                "payments": 8,
                "description": "5000 Moedas com 20% de juros (8x de 750)",
            },
        }
    
    def tick(self, dt: float):
        """Atualiza pagamentos de empréstimos."""
        for loan in self.active_loans[:]:  # Cópia da lista
            loan.payment_timer += dt
            
            if loan.payment_timer >= loan.payment_interval:
                self.process_payment(loan)
                loan.payment_timer = 0.0
    
    def process_payment(self, loan: Loan):
        """Processa pagamento de uma parcela."""
        if "Moedas" not in self.resources:
            return
        
        if self.resources["Moedas"].amount >= loan.payment_amount:
            # Pagar parcela
            self.resources["Moedas"].amount -= loan.payment_amount
            loan.remaining_payments -= 1
            self.on_payment_made(loan.payment_amount)
            
            # Empréstimo quitado?
            if loan.remaining_payments <= 0:
                self.active_loans.remove(loan)
        else:
            # Não conseguiu pagar: penalidades!
            self.default_loan(loan)
    
    def default_loan(self, loan: Loan):
        """Aplica penalidades por não pagar."""
        # Penalidade: perde recursos
        for resource in self.resources.values():
            resource.amount *= 0.8  # Perde 20% de todos recursos
        
        self.active_loans.remove(loan)
        self.on_loan_defaulted()
    
    def take_loan(self, loan_type: str) -> bool:
        """Pega um empréstimo."""
        if loan_type not in self.loan_options:
            return False
        
        # Limite de empréstimos simultâneos
        if len(self.active_loans) >= 3:
            return False
        
        option = self.loan_options[loan_type]
        amount = option["amount"]
        interest_rate = option["interest_rate"]
        payments = option["payments"]
        
        # Calcular valor total com juros
        total_with_interest = amount * (1 + interest_rate)
        payment_amount = total_with_interest / payments
        
        # Criar empréstimo
        loan = Loan(
            amount=amount,
            interest_rate=interest_rate,
            remaining_payments=payments,
            payment_amount=payment_amount
        )
        
        self.active_loans.append(loan)
        
        # Dar o dinheiro
        if "Moedas" in self.resources:
            self.resources["Moedas"].amount += amount
        
        self.on_loan_taken(amount)
        return True
    
    def get_total_debt(self) -> float:
        """Retorna dívida total restante."""
        total = 0.0
        for loan in self.active_loans:
            total += loan.payment_amount * loan.remaining_payments
        return total
    
    def get_next_payment_info(self) -> tuple:
        """Retorna informações do próximo pagamento."""
        if not self.active_loans:
            return (0.0, 0.0)
        
        # Próximo pagamento mais próximo
        next_loan = min(self.active_loans, key=lambda l: l.payment_timer)
        time_until = next_loan.payment_interval - next_loan.payment_timer
        amount = next_loan.payment_amount
        
        return (amount, time_until)
