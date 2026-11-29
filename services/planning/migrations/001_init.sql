CREATE TABLE budgets (
    id INT IDENTITY(1,1) PRIMARY KEY,
    category VARCHAR(50) NOT NULL,
    limit_amount FLOAT NOT NULL,
    period VARCHAR(20) NOT NULL
);
