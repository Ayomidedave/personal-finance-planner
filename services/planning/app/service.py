from sqlalchemy.orm import Session

from app.models import Budget, SavingsGoal
from app.schemas import BudgetCreate, SavingsGoalCreate


def create_budget(
    db: Session,
    budget_data: BudgetCreate,
) -> Budget:
    budget = Budget(**budget_data.model_dump())
    db.add(budget)
    db.commit()
    db.refresh(budget)
    return budget


def get_budgets(db: Session) -> list[Budget]:
    return db.query(Budget).all()


def create_savings_goal(
    db: Session,
    goal_data: SavingsGoalCreate,
) -> SavingsGoal:
    goal = SavingsGoal(**goal_data.model_dump())
    db.add(goal)
    db.commit()
    db.refresh(goal)
    return goal


def get_savings_goals(db: Session) -> list[SavingsGoal]:
    return db.query(SavingsGoal).all()


def calculate_budget_remaining(
    budget: Budget,
    spending: float,
) -> float:
    return budget.limit_amount - spending


def is_budget_exceeded(
    budget: Budget,
    spending: float,
) -> bool:
    return spending > budget.limit_amount


def calculate_savings_progress(goal: SavingsGoal) -> float:
    return (goal.current_amount / goal.target_amount) * 100


def calculate_savings_remaining(goal: SavingsGoal) -> float:
    return max(goal.target_amount - goal.current_amount, 0)


def is_savings_goal_completed(goal: SavingsGoal) -> bool:
    return goal.current_amount >= goal.target_amount

def get_budget_overview(db: Session) -> dict:
    from app.clients import fetch_transactions

    budgets = get_budgets(db)
    transactions = fetch_transactions()

    if transactions is None:
        return {
            "status": "degraded",
            "message": "Transactions service is currently unavailable. Spending information could not be calculated.",
            "budgets": [
                {
                    "category": budget.category,
                    "limit_amount": budget.limit_amount,
                    "spending": None,
                    "remaining": None,
                    "exceeded": None,
                }
                for budget in budgets
            ],
        }

    overview = []

    for budget in budgets:
        spending = sum(
            transaction["amount"]
            for transaction in transactions
            if transaction["type"] == "expense"
            and transaction["category"].lower() == budget.category.lower()
        )

        overview.append({
            "category": budget.category,
            "limit_amount": budget.limit_amount,
            "spending": spending,
            "remaining": calculate_budget_remaining(budget, spending),
            "exceeded": is_budget_exceeded(budget, spending),
        })

    return {
        "status": "ok",
        "message": "Budget overview calculated successfully.",
        "budgets": overview,
    }
