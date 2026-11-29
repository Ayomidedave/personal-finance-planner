import os

os.environ.setdefault("DATABASE_URL", "sqlite://")

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base
from app import service
from app.schemas import TransactionCreate


@pytest.fixture
def db():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)

    TestingSession = sessionmaker(bind=engine)
    session = TestingSession()

    yield session

    session.close()
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


def test_create_and_get_transaction(db):
    data = TransactionCreate(
        amount=50,
        type="expense",
        category="Food",
        description="Lunch",
        date="2026-11-29",
    )

    created = service.create_transaction(db, data)
    transactions = service.get_transactions(db)

    assert created.amount == 50
    assert created.category == "Food"
    assert len(transactions) == 1


def test_calculate_total_income(db):
    transactions = [
        type("Transaction", (), {"amount": 200, "type": "income"})(),
        type("Transaction", (), {"amount": 50, "type": "expense"})(),
    ]

    assert service.calculate_total_income(transactions) == 200


def test_calculate_total_expenses(db):
    transactions = [
        type("Transaction", (), {"amount": 200, "type": "income"})(),
        type("Transaction", (), {"amount": 50, "type": "expense"})(),
    ]

    assert service.calculate_total_expenses(transactions) == 50


def test_calculate_balance(db):
    transactions = [
        type("Transaction", (), {"amount": 200, "type": "income"})(),
        type("Transaction", (), {"amount": 50, "type": "expense"})(),
    ]

    assert service.calculate_balance(transactions) == 150
