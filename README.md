# Personal Finance Planner

A containerised personal finance application developed for DevOps Individual Assignment 2. The application allows users to manage financial transactions, budgets, and savings goals through two independently running FastAPI services and a static web interface.

## Features

### Transactions Service

Responsible for recording and retrieving financial transactions.

* Create and retrieve transactions
* Calculate total income
* Calculate total expenses
* Calculate current balance
* Store transaction data in its own SQL Server database

### Planning Service

Responsible for financial planning.

* Create and retrieve budgets
* Calculate remaining budget
* Determine whether a budget has been exceeded
* Create and retrieve savings goals
* Calculate savings progress and remaining savings
* Calculate budget spending using data retrieved from the Transactions service
* Return saved budgets with a degraded status when the Transactions service is unavailable

### Web Interface

The static frontend allows users to:

* Add and view transactions
* Create and view budgets
* Create and view savings goals
* View budget spending information

## Architecture

The application is split into two independently running backend services.

```text
                    User's Browser
                          |
                          v
                   Static Web UI
                    Nginx :8080
                          |
               +----------+----------+
               |                     |
               v                     v
       Transactions API        Planning API
          :8001                    :8002
               |                     |
               v                     |
       TransactionsDb                |
                                     |
                           HTTP request to
                           Transactions API
                                     |
                                     v
                              TransactionsDb

       Both databases run on one local SQL Server
       container, but have separate database users.
```

The Transactions service owns transaction data. The Planning service owns budgets and savings goals. Planning retrieves transaction information through the Transactions HTTP API rather than accessing its database directly.

The frontend is served independently using the official Nginx Alpine image. It communicates directly with both backend APIs.

## Technology Stack

* Python 3.13
* FastAPI
* Uvicorn
* SQLAlchemy
* Microsoft SQL Server
* pyodbc and ODBC Driver 18
* httpx
* Docker
* Docker Compose
* Nginx
* pytest
* pytest-cov
* GitHub Actions
* uv

## Project Structure

```text
personal-finance-planner/
|
|-- app/                         # Original Assignment 1 monolith
|-- tests/                       # Original Assignment 1 tests
|
|-- services/
|   |-- transactions/
|   |   |-- app/
|   |   |-- tests/
|   |   |-- migrations/
|   |   |-- Dockerfile
|   |   |-- pyproject.toml
|   |   |-- openapi.yaml
|   |
|   |-- planning/
|       |-- app/
|       |-- tests/
|       |-- migrations/
|       |-- Dockerfile
|       |-- pyproject.toml
|       |-- openapi.yaml
|
|-- db/
|   |-- init.sql
|
|-- ui/
|   |-- index.html
|   |-- style.css
|   |-- config.js
|   |-- app.js
|
|-- .github/
|   |-- workflows/
|       |-- ci.yml
|
|-- docker-compose.yml
|-- system.yaml
|-- system.schema.json
|-- ADR.md
|-- AI_USAGE.md
|-- README.md
```

## Prerequisites

Install the following before running the application:

* Docker Desktop with Docker Compose
* Git
* Python 3.13 or later and uv (for running tests locally)

Docker Desktop must be running before starting the application.

## Environment Configuration

The project uses a local `.env` file for database credentials. Create this file in the project root.

It must define the following variables:

```text
MSSQL_SA_PASSWORD
TRANSACTIONS_DB_PASSWORD
PLANNING_DB_PASSWORD
```

Use strong passwords that satisfy SQL Server password requirements. The Compose configuration uses these variables to initialise SQL Server and create separate database users.

Do not commit `.env` or publish its credentials. The file is excluded through `.gitignore`.

## Running the Application

From the project root, start the complete application:

```powershell
docker compose up -d --build
```

Docker Compose starts:

* SQL Server
* A one-off database initialisation container
* Transactions service
* Planning service
* Nginx static web interface

The database initialisation container exits after successfully creating the databases and users. This is expected.

Check the running containers:

```powershell
docker compose ps
```

View service logs:

```powershell
docker compose logs -f transactions
docker compose logs -f planning
```

## Accessing the Application

| Component | Local URL |
|---|---|
| Web interface | http://localhost:8080 |
| Transactions API | http://localhost:8001 |
| Transactions API documentation | http://localhost:8001/docs |
| Planning API | http://localhost:8002 |
| Planning API documentation | http://localhost:8002/docs |
| Transactions health check | http://localhost:8001/health |
| Planning health check | http://localhost:8002/health |

The frontend is available at `http://localhost:8080`.

## Database Architecture

A local SQL Server container hosts two separate databases.

### TransactionsDb

Owned by the Transactions service.

Stores financial transactions in the `transactions` table.

### PlanningDb

Owned by the Planning service.

Stores:

* `budgets`
* `savings_goals`

Each service has its own SQL login and database user. The services use separate database connection strings supplied through the `DATABASE_URL` environment variable.

Docker Compose uses a named volume to persist SQL Server data between container restarts.

## Database Migrations

Each backend service has its own versioned SQL migration scripts.

Migration files are stored in:

```text
services/transactions/migrations/
services/planning/migrations/
```

Each service maintains a `schema_migrations` table recording successfully applied migrations.

During startup, the migration runner checks the recorded migration history and executes only migrations that have not already been applied.

This supports repeatable startup and helps preserve existing records when database schemas are updated.

## Inter-Service Communication

The Planning service retrieves transaction data from the Transactions service through:

```text
GET /transactions/
```

The service URL is configured using:

```text
TRANSACTIONS_SERVICE_URL
```

The HTTP request has a three-second timeout.

If the Transactions service is unavailable, the Planning service returns the saved budgets with a `degraded` status and explains that spending information cannot currently be calculated.

This allows users to retrieve their saved planning data even when the Transactions service is unavailable.

## API Endpoints

### Transactions Service

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/transactions/` | Create a transaction |
| GET | `/transactions/` | Retrieve transactions |
| GET | `/health` | Check service and database health |

### Planning Service

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/planning/budgets` | Create a budget |
| GET | `/planning/budgets` | Retrieve budgets |
| GET | `/planning/budgets/overview` | Retrieve budget spending overview |
| POST | `/planning/savings-goals` | Create a savings goal |
| GET | `/planning/savings-goals` | Retrieve savings goals |
| GET | `/health` | Check service and database health |

Interactive API documentation is available through the `/docs` endpoint of each service.

OpenAPI specifications are stored in:

```text
services/transactions/openapi.yaml
services/planning/openapi.yaml
```

## Testing

Each service has its own automated test suite.

Run the Transactions tests:

```powershell
cd services/transactions
uv sync --group dev
uv run pytest --cov=app.service --cov-report=term-missing --cov-fail-under=70
```

Run the Planning tests:

```powershell
cd ..\planning
uv sync --group dev
uv run pytest --cov=app.service --cov-report=term-missing --cov-fail-under=70
```

Both test suites use pytest and pytest-cov. The coverage threshold is enforced at 70%.

## Continuous Integration

GitHub Actions runs the CI workflow defined in:

```text
.github/workflows/ci.yml
```

The workflow includes five jobs:

1. Run Transactions service tests and check coverage.
2. Run Planning service tests and check coverage.
3. Validate `system.yaml` against the official JSON schema.
4. Build both backend Docker images.
5. Validate both OpenAPI specifications.

The workflow runs on pushes to the configured branches and pull requests targeting `main`.

## System Configuration

The system architecture and deployment configuration are described in:

```text
system.yaml
```

The file defines the student identifier, application prefix, UI configuration, Azure resource names, service directories, environment variables, API dependencies, and migration locations.

The configuration is validated against:

```text
system.schema.json
```

## Architecture Decision Records

Architectural decisions are documented in `ADR.md`.

The document preserves the five original Assignment 1 decisions and adds five Assignment 2 decisions covering:

1. Independent Transactions and Planning services.
2. Separate SQL Server databases and users.
3. Versioned SQL database migrations.
4. HTTP communication and graceful degradation.
5. Containerisation and separation of the static UI.

## AI Usage

AI assistance was used during development for understanding requirements, discussing implementation approaches, explaining technical concepts, reviewing code and helping with documentation.

A detailed record of AI assistance and its use is available in:

```text
AI_USAGE.md
```

## Assignment 1 and Assignment 2

The original Assignment 1 monolithic application remains in the root `app/` directory, with its original tests in `tests/`.

Assignment 2 introduces the independently running services under `services/`, SQL Server persistence, database migrations, Docker Compose, a static frontend, OpenAPI specifications, and automated CI validation.

Cloud deployment is a separate remaining deployment task; the local Docker Compose environment is the current runnable implementation.
