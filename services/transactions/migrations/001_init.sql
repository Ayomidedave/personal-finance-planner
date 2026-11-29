CREATE TABLE transactions (
    id INT IDENTITY(1,1) PRIMARY KEY,
    amount FLOAT NOT NULL,
    type VARCHAR(10) NOT NULL,
    category VARCHAR(50) NOT NULL,
    description VARCHAR(255) NOT NULL,
    date DATE NOT NULL
);
