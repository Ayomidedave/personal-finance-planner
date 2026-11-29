const transactionsApi = window.APP_CONFIG.TRANSACTIONS_API_URL;
const planningApi = window.APP_CONFIG.PLANNING_API_URL;

async function apiRequest(url, options = {}) {
    const response = await fetch(url, {
        ...options,
        signal: AbortSignal.timeout(5000)
    });

    if (!response.ok) {
        const error = await response.text();
        throw new Error(error || `Request failed: ${response.status}`);
    }

    return response.json();
}

function showMessage(elementId, message, isError = false) {
    const element = document.getElementById(elementId);
    element.textContent = message;
    element.style.color = isError ? "#b91c1c" : "#166534";
}

function createItem(containerId, lines) {
    const container = document.getElementById(containerId);
    const item = document.createElement("div");
    item.className = "item";

    lines.forEach(line => {
        const paragraph = document.createElement("p");
        paragraph.textContent = line;
        item.appendChild(paragraph);
    });

    container.appendChild(item);
}

async function loadTransactions() {
    const container = document.getElementById("transactions-list");
    container.replaceChildren();

    try {
        const transactions = await apiRequest(
            `${transactionsApi}/transactions/`
        );

        if (transactions.length === 0) {
            container.textContent = "No transactions yet.";
            return;
        }

        transactions.forEach(transaction => {
            createItem("transactions-list", [
                `${transaction.type.toUpperCase()} � �${transaction.amount.toFixed(2)}`,
                `${transaction.category}: ${transaction.description}`,
                `Date: ${transaction.date}`
            ]);
        });
    } catch (error) {
        container.textContent = "Could not load transactions. Please try again.";
        console.error(error);
    }
}

async function loadBudgets() {
    const container = document.getElementById("budgets-list");
    container.replaceChildren();

    try {
        const budgets = await apiRequest(
            `${planningApi}/planning/budgets`
        );

        if (budgets.length === 0) {
            container.textContent = "No budgets yet.";
            return;
        }

        budgets.forEach(budget => {
            createItem("budgets-list", [
                budget.category,
                `Limit: �${budget.limit_amount.toFixed(2)}`,
                `Period: ${budget.period}`
            ]);
        });
    } catch (error) {
        container.textContent = "Could not load budgets. Please try again.";
        console.error(error);
    }
}

async function loadGoals() {
    const container = document.getElementById("goals-list");
    container.replaceChildren();

    try {
        const goals = await apiRequest(
            `${planningApi}/planning/savings-goals`
        );

        if (goals.length === 0) {
            container.textContent = "No savings goals yet.";
            return;
        }

        goals.forEach(goal => {
            const progress = (goal.current_amount / goal.target_amount) * 100;
            const remaining = Math.max(
                goal.target_amount - goal.current_amount,
                0
            );

            createItem("goals-list", [
                goal.name,
                `Saved: �${goal.current_amount.toFixed(2)} of �${goal.target_amount.toFixed(2)}`,
                `Remaining: �${remaining.toFixed(2)}`,
                `Progress: ${progress.toFixed(1)}%`,
                `Deadline: ${goal.deadline}`
            ]);
        });
    } catch (error) {
        container.textContent = "Could not load savings goals. Please try again.";
        console.error(error);
    }
}

document.getElementById("transaction-form").addEventListener("submit", async event => {
    event.preventDefault();

    const transaction = {
        amount: Number(document.getElementById("transaction-amount").value),
        type: document.getElementById("transaction-type").value,
        category: document.getElementById("transaction-category").value,
        description: document.getElementById("transaction-description").value,
        date: document.getElementById("transaction-date").value
    };

    try {
        await apiRequest(`${transactionsApi}/transactions/`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(transaction)
        });

        showMessage("transaction-message", "Transaction added successfully.");
        event.target.reset();
        await loadTransactions();
    } catch (error) {
        showMessage("transaction-message", "Could not add transaction. Please try again.", true);
        console.error(error);
    }
});

document.getElementById("budget-form").addEventListener("submit", async event => {
    event.preventDefault();

    const budget = {
        category: document.getElementById("budget-category").value,
        limit_amount: Number(document.getElementById("budget-limit").value),
        period: document.getElementById("budget-period").value
    };

    try {
        await apiRequest(`${planningApi}/planning/budgets`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(budget)
        });

        showMessage("budget-message", "Budget added successfully.");
        event.target.reset();
        await loadBudgets();
    } catch (error) {
        showMessage("budget-message", "Could not add budget. Please try again.", true);
        console.error(error);
    }
});

document.getElementById("goal-form").addEventListener("submit", async event => {
    event.preventDefault();

    const goal = {
        name: document.getElementById("goal-name").value,
        target_amount: Number(document.getElementById("goal-target").value),
        current_amount: Number(document.getElementById("goal-current").value),
        deadline: document.getElementById("goal-deadline").value
    };

    try {
        await apiRequest(`${planningApi}/planning/savings-goals`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(goal)
        });

        showMessage("goal-message", "Savings goal added successfully.");
        event.target.reset();
        await loadGoals();
    } catch (error) {
        showMessage("goal-message", "Could not add savings goal. Please try again.", true);
        console.error(error);
    }
});

async function loadDashboard() {
    await Promise.all([
        loadTransactions(),
        loadBudgets(),
        loadGoals()
    ]);
}

loadDashboard();
