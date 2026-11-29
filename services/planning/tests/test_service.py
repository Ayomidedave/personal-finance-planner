
import os

os.environ.setdefault("DATABASE_URL", "sqlite://")

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base
from app import service
from app.models import Budget, SavingsGoal
from app.schemas import BudgetCreate, SavingsGoalCreate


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


def test_create_and_get_budget(db):
    data = BudgetCreate(
        category="Food",
        limit_amount=300,
        period="monthly",
    )

    created = service.create_budget(db, data)
    budgets = service.get_budgets(db)

    assert created.category == "Food"
    assert created.limit_amount == 300
    assert len(budgets) == 1


def test_create_and_get_savings_goal(db):
    data = SavingsGoalCreate(
        name="Holiday",
        target_amount=2000,
        current_amount=500,
        deadline="2027-12-31",
    )

    created = service.create_savings_goal(db, data)
    goals = service.get_savings_goals(db)

    assert created.name == "Holiday"
    assert created.target_amount == 2000
    assert len(goals) == 1


def test_budget_calculations(db):
    budget = Budget(
        category="Food",
        limit_amount=300,
        period="monthly",
    )

    assert service.calculate_budget_remaining(budget, 50) == 250
    assert service.is_budget_exceeded(budget, 250) is False
    assert service.is_budget_exceeded(budget, 350) is True


def test_savings_calculations(db):
    goal = SavingsGoal(
        name="Laptop",
        target_amount=1000,
        current_amount=400,
        deadline="2027-06-30",
    )

    assert service.calculate_savings_progress(goal) == 40
    assert service.calculate_savings_remaining(goal) == 600
    assert service.is_savings_goal_completed(goal) is False

    goal.current_amount = 1000

    assert service.calculate_savings_remaining(goal) == 0
    assert service.is_savings_goal_completed(goal) is True


def test_budget_overview_success(db, monkeypatch):
    budget = Budget(
        category="Food",
        limit_amount=300,
        period="monthly",
    )
    db.add(budget)
    db.commit()

    transactions = [
        {"amount": 50, "type": "expense", "category": "Food"},
        {"amount": 100, "type": "income", "category": "Salary"},
    ]

    monkeypatch.setattr(
        "app.clients.fetch_transactions",
        lambda: transactions,
    )

    result = service.get_budget_overview(db)

    assert result["status"] == "ok"
    assert result["budgets"][0]["spending"] == 50
    assert result["budgets"][0]["remaining"] == 250


def test_budget_overview_degraded(db, monkeypatch):
    budget = Budget(
        category="Food",
        limit_amount=300,
        period="monthly",
    )
    db.add(budget)
    db.commit()

    monkeypatch.setattr(
        "app.clients.fetch_transactions",
        lambda: None,
    )

    result = service.get_budget_overview(db)

    assert result["status"] == "degraded"
    assert len(result["budgets"]) == 1
    assert result["budgets"][0]["spending"] is None
    assert result["budgets"][0]["remaining"] is None
