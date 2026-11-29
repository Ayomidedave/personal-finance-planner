CREATE TABLE savings_goals (
    id INT IDENTITY(1,1) PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    target_amount FLOAT NOT NULL,
    current_amount FLOAT NOT NULL,
    deadline DATE NOT NULL
);
