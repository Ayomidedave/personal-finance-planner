from sqlalchemy.orm import Session

from app.models import Transaction
from app.schemas import TransactionCreate


def create_transaction(
    db: Session,
    transaction_data: TransactionCreate,
) -> Transaction:
    transaction = Transaction(**transaction_data.model_dump())
    db.add(transaction)
    db.commit()
    db.refresh(transaction)
    return transaction


def get_transactions(db: Session) -> list[Transaction]:
    return db.query(Transaction).order_by(Transaction.date.desc()).all()


def calculate_total_income(transactions: list[Transaction]) -> float:
    return sum(t.amount for t in transactions if t.type == "income")


def calculate_total_expenses(transactions: list[Transaction]) -> float:
    return sum(t.amount for t in transactions if t.type == "expense")


def calculate_balance(transactions: list[Transaction]) -> float:
    return calculate_total_income(transactions) - calculate_total_expenses(transactions)
