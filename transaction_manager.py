"""
Transaction management system
"""
from database import SessionLocal, User, Transaction
from datetime import datetime
from config import MAX_WITHDRAWAL, MIN_DEPOSIT
from typing import Tuple, List

class TransactionManager:
    """Manage financial transactions"""
    
    def __init__(self):
        self.db = SessionLocal()
    
    def deposit(self, user_id: int, amount: float, description: str = "Para yatırma") -> Tuple[bool, str]:
        """
        Deposit money to account
        
        Args:
            user_id: User ID
            amount: Amount to deposit
            description: Transaction description
            
        Returns:
            Tuple of (success, message)
        """
        try:
            user = self.db.query(User).filter(User.id == user_id).first()
            
            if not user:
                return False, "Kullanıcı bulunamadı"
            
            if amount < MIN_DEPOSIT:
                return False, f"Minimum yatırma miktarı {MIN_DEPOSIT} olmalıdır"
            
            previous_balance = user.balance
            user.balance += amount
            
            # Create transaction record
            transaction = Transaction(
                user_id=user_id,
                transaction_type='deposit',
                amount=amount,
                previous_balance=previous_balance,
                new_balance=user.balance,
                description=description,
                status='completed'
            )
            
            self.db.add(transaction)
            self.db.commit()
            
            return True, f"₺{amount:.2f} başarıyla yatırıldı. Yeni bakiye: ₺{user.balance:.2f}"
        
        except Exception as e:
            self.db.rollback()
            return False, f"Hata: {str(e)}"
    
    def withdraw(self, user_id: int, amount: float, description: str = "Para çekme") -> Tuple[bool, str]:
        """
        Withdraw money from account
        
        Args:
            user_id: User ID
            amount: Amount to withdraw
            description: Transaction description
            
        Returns:
            Tuple of (success, message)
        """
        try:
            user = self.db.query(User).filter(User.id == user_id).first()
            
            if not user:
                return False, "Kullanıcı bulunamadı"
            
            if amount > MAX_WITHDRAWAL:
                return False, f"Maksimum çekme miktarı ₺{MAX_WITHDRAWAL} dir"
            
            if amount > user.balance:
                return False, f"Yetersiz bakiye. Mevcut bakiye: ₺{user.balance:.2f}"
            
            previous_balance = user.balance
            user.balance -= amount
            
            # Create transaction record
            transaction = Transaction(
                user_id=user_id,
                transaction_type='withdrawal',
                amount=amount,
                previous_balance=previous_balance,
                new_balance=user.balance,
                description=description,
                status='completed'
            )
            
            self.db.add(transaction)
            self.db.commit()
            
            return True, f"₺{amount:.2f} başarıyla çekildi. Yeni bakiye: ₺{user.balance:.2f}"
        
        except Exception as e:
            self.db.rollback()
            return False, f"Hata: {str(e)}"
    
    def transfer(self, from_user_id: int, to_user_id: int, amount: float, description: str = "Transfer") -> Tuple[bool, str]:
        """
        Transfer money between users
        
        Args:
            from_user_id: Sender user ID
            to_user_id: Receiver user ID
            amount: Amount to transfer
            description: Transfer description
            
        Returns:
            Tuple of (success, message)
        """
        try:
            from_user = self.db.query(User).filter(User.id == from_user_id).first()
            to_user = self.db.query(User).filter(User.id == to_user_id).first()
            
            if not from_user or not to_user:
                return False, "Kullanıcı(lar) bulunamadı"
            
            if amount > from_user.balance:
                return False, f"Yetersiz bakiye. Mevcut bakiye: ₺{from_user.balance:.2f}"
            
            # Perform transfer
            from_prev_balance = from_user.balance
            to_prev_balance = to_user.balance
            
            from_user.balance -= amount
            to_user.balance += amount
            
            # Create transaction records
            from_transaction = Transaction(
                user_id=from_user_id,
                transaction_type='transfer',
                amount=amount,
                previous_balance=from_prev_balance,
                new_balance=from_user.balance,
                description=f"{description} -> {to_user.username}",
                status='completed'
            )
            
            to_transaction = Transaction(
                user_id=to_user_id,
                transaction_type='transfer',
                amount=amount,
                previous_balance=to_prev_balance,
                new_balance=to_user.balance,
                description=f"{description} <- {from_user.username}",
                status='completed'
            )
            
            self.db.add(from_transaction)
            self.db.add(to_transaction)
            self.db.commit()
            
            return True, f"₺{amount:.2f} başarıyla {to_user.username} kullanıcısına gönderildi"
        
        except Exception as e:
            self.db.rollback()
            return False, f"Hata: {str(e)}"
    
    def get_balance(self, user_id: int) -> float:
        """Get user balance"""
        user = self.db.query(User).filter(User.id == user_id).first()
        return user.balance if user else 0.0
    
    def get_transaction_history(self, user_id: int, limit: int = 50) -> List[Transaction]:
        """Get transaction history"""
        return self.db.query(Transaction).filter(
            Transaction.user_id == user_id
        ).order_by(Transaction.timestamp.desc()).limit(limit).all()
    
    def __del__(self):
        """Cleanup"""
        self.db.close()
