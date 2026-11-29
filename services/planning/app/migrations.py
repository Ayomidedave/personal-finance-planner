from pathlib import Path

from sqlalchemy import text

from app.database import engine


MIGRATIONS_DIR = Path(__file__).resolve().parent.parent / "migrations"


def run_migrations():
    with engine.begin() as connection:
        connection.execute(text("""
            IF OBJECT_ID(N'dbo.schema_migrations', N'U') IS NULL
            BEGIN
                CREATE TABLE dbo.schema_migrations (
                    migration_id NVARCHAR(255) PRIMARY KEY,
                    applied_at DATETIME2 NOT NULL
                        DEFAULT SYSUTCDATETIME()
                );
            END
        """))

        applied = {
            row[0]
            for row in connection.execute(
                text("SELECT migration_id FROM dbo.schema_migrations")
            )
        }

        for migration_file in sorted(MIGRATIONS_DIR.glob("*.sql")):
            if migration_file.name in applied:
                continue

            sql = migration_file.read_text(encoding="utf-8")

            connection.exec_driver_sql(sql)

            connection.execute(
                text("""
                    INSERT INTO dbo.schema_migrations (migration_id)
                    VALUES (:migration_id)
                """),
                {"migration_id": migration_file.name},
            )
