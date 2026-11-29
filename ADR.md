# Architecture Decision Records

## ADR-1: Use FastAPI for the Backend

**Status:** Accepted

**Context:**
The application needs a lightweight Python backend capable of exposing HTTP endpoints while keeping the project simple enough for a single-process monolithic application.

**Decision:**
Use FastAPI as the backend web framework.

**Consequences:**
FastAPI provides automatic API documentation, request validation, and straightforward dependency injection. It also works well with Python and keeps the application lightweight. The project remains a single backend process without introducing unnecessary infrastructure.

---

## ADR-2: Use a Modular Monolith with Two Feature Domains

**Status:** Accepted

**Context:**
The application must contain at least two genuinely distinct backend feature domains while remaining a single-process application for this assignment.

**Decision:**
Organize the application into two domains: **Transactions** and **Planning**. Each domain has its own models, schemas, services, and API router.

**Consequences:**
The application remains simple to run as a monolith while maintaining clear boundaries between responsibilities. The separation also provides seams that could support extracting the domains into separate services in future work.

---

## ADR-3: Use SQLite for Persistence

**Status:** Accepted

**Context:**
The application requires persistent storage for both backend domains but external managed databases are outside the scope of the assignment.

**Decision:**
Use SQLite with SQLAlchemy as the persistence layer.

The database contains three main tables:

* `transactions`
* `budgets`
* `savings_goals`

The domains do not depend on direct relationships between their tables.

**Consequences:**
SQLite keeps deployment simple because the application requires only a local database file. SQLAlchemy provides a consistent database interface and keeps database operations separate from the domain logic. The database can be replaced by another relational database in future work if required.

---

## ADR-4: Use pytest and pytest-cov for Automated Testing

**Status:** Accepted

**Context:**
The assignment requires automated unit tests for the core business logic of both domains and at least 70% code coverage.

**Decision:**
Use pytest for automated testing and pytest-cov for measuring code coverage.

Tests cover the financial calculations in the Transactions and Planning domains as well as service operations and API endpoints.

**Consequences:**
Business logic can be verified automatically during development. Coverage measurement provides evidence that the application meets the assignment's testing requirement. The latest test run contains 15 passing tests with 99% coverage.

---

## ADR-5: Use Environment Variables for Runtime Configuration

**Status:** Accepted

**Context:**
The application must be runnable as a single process while allowing the runtime port and SQLite storage location to be configured without modifying source code.

**Decision:**
Use the `PORT` environment variable for the HTTP port and `DATA_DIR` for the SQLite database directory. The application uses port `8000` and the current directory as defaults.

**Consequences:**
The same application can run in different environments without source-code changes. The application binds to `0.0.0.0`, reads its port from the environment, and stores its SQLite database as `finance.db` inside the configured data directory.

---

## ADR-6: Split the Backend into Two Independent Services

**Status:** Accepted

**Context:**
Assignment 2 requires the original modular monolith to be decomposed into two independently deployable backend services while preserving the existing Transactions and Planning functionality.

**Decision:**
Separate the application into two FastAPI services:

* Transactions Service: responsible for transaction creation, retrieval, and financial transaction calculations.
* Planning Service: responsible for budgets, savings goals, and budget calculations.

Each service has its own application code, API router, tests, dependencies, Dockerfile, and OpenAPI specification.

**Consequences:**
The services can be developed, tested, built, and deployed independently. This introduces additional operational complexity and requires communication between services where functionality depends on data owned by another service.

---

## ADR-7: Use Separate SQL Server Databases for Each Service

**Status:** Accepted

**Context:**
The two backend services require persistent storage and must maintain independent data ownership. Sharing one application database would create unnecessary coupling between the services.

**Decision:**
Use Microsoft SQL Server as the relational database system. Create two separate databases:

* `TransactionsDb`, owned by the Transactions service.
* `PlanningDb`, owned by the Planning service.

Each service uses a separate SQL login and database user with permissions limited to its own database. Locally, both databases run inside one SQL Server container.

**Consequences:**
Each service controls its own data and database credentials. This reduces coupling and supports independent service development. Running both databases on one SQL Server instance simplifies local development, although they still share the same database server infrastructure.

---

## ADR-8: Use Versioned SQL Migrations for Database Changes

**Status:** Accepted

**Context:**
The services need a reliable way to create and evolve their database schemas without losing existing financial records. Repeated container starts must not execute the same schema changes multiple times.

**Decision:**
Store SQL migration scripts in a dedicated `migrations` directory within each service. Each service maintains a `schema_migrations` table recording successfully applied migration files.

The migration runner checks which migrations have already been applied and executes only unapplied migrations during service startup.

**Consequences:**
Database schema changes are version-controlled, repeatable, and tracked. Existing records can be preserved when applying compatible schema changes. The migration history also provides evidence that each migration was applied only once.

---

## ADR-9: Use HTTP for Inter-Service Communication with Graceful Degradation

**Status:** Accepted

**Context:**
The Planning service needs transaction information to calculate actual spending against budget limits. However, the Transactions service may become temporarily unavailable.

**Decision:**
The Planning service communicates with the Transactions service through its HTTP API using the `httpx` library. The service URL is configured through the `TRANSACTIONS_SERVICE_URL` environment variable.

Requests use a three-second timeout. If the Transactions service is unavailable, returns an unsuccessful response, or provides invalid data, the Planning service returns saved budgets with a degraded status instead of failing the entire request.

**Consequences:**
The services remain independently deployable and communicate through a clearly defined API boundary. Timeouts prevent requests from waiting indefinitely, while graceful degradation allows users to retrieve their saved budgets even when transaction information cannot be obtained. Spending calculations are unavailable until the dependency recovers.

---

## ADR-10: Containerise Backend Services and Separate the Static UI

**Status:** Accepted

**Context:**
The application must support independent backend services and a separate frontend without introducing an unnecessary third custom backend service.

**Decision:**
Package the Transactions and Planning services in separate Docker images. Use Docker Compose for local orchestration, with a SQL Server container for persistence and the official Nginx Alpine image to serve the static frontend.

The frontend communicates directly with both backend APIs through configurable API URLs. The same separation allows the static frontend to be hosted independently from the backend services in the target cloud deployment.

**Consequences:**
Each backend service has its own container image and can be built and deployed independently. Docker Compose provides a reproducible local environment, while Nginx serves the frontend without requiring another custom backend. The separate frontend and backend deployment model also supports the planned cloud architecture.
