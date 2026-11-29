IF DB_ID(N'TransactionsDb') IS NULL
    CREATE DATABASE TransactionsDb;
GO

IF DB_ID(N'PlanningDb') IS NULL
    CREATE DATABASE PlanningDb;
GO

IF SUSER_ID(N'transactions_user') IS NULL
BEGIN
    EXEC(N'CREATE LOGIN [transactions_user] WITH PASSWORD = N''__TRANSACTIONS_DB_PASSWORD__'';');
END;
GO

IF SUSER_ID(N'planning_user') IS NULL
BEGIN
    EXEC(N'CREATE LOGIN [planning_user] WITH PASSWORD = N''__PLANNING_DB_PASSWORD__'';');
END;
GO

USE TransactionsDb;
GO

IF DATABASE_PRINCIPAL_ID(N'transactions_user') IS NULL
    CREATE USER [transactions_user] FOR LOGIN [transactions_user];
GO

IF NOT EXISTS (
    SELECT 1
    FROM sys.database_role_members drm
    JOIN sys.database_principals r ON drm.role_principal_id = r.principal_id
    JOIN sys.database_principals m ON drm.member_principal_id = m.principal_id
    WHERE r.name = N'db_datareader' AND m.name = N'transactions_user'
)
    ALTER ROLE db_datareader ADD MEMBER [transactions_user];
GO

IF NOT EXISTS (
    SELECT 1
    FROM sys.database_role_members drm
    JOIN sys.database_principals r ON drm.role_principal_id = r.principal_id
    JOIN sys.database_principals m ON drm.member_principal_id = m.principal_id
    WHERE r.name = N'db_datawriter' AND m.name = N'transactions_user'
)
    ALTER ROLE db_datawriter ADD MEMBER [transactions_user];
GO

IF NOT EXISTS (
    SELECT 1
    FROM sys.database_role_members drm
    JOIN sys.database_principals r ON drm.role_principal_id = r.principal_id
    JOIN sys.database_principals m ON drm.member_principal_id = m.principal_id
    WHERE r.name = N'db_ddladmin' AND m.name = N'transactions_user'
)
    ALTER ROLE db_ddladmin ADD MEMBER [transactions_user];
GO

USE PlanningDb;
GO

IF DATABASE_PRINCIPAL_ID(N'planning_user') IS NULL
    CREATE USER [planning_user] FOR LOGIN [planning_user];
GO

IF NOT EXISTS (
    SELECT 1
    FROM sys.database_role_members drm
    JOIN sys.database_principals r ON drm.role_principal_id = r.principal_id
    JOIN sys.database_principals m ON drm.member_principal_id = m.principal_id
    WHERE r.name = N'db_datareader' AND m.name = N'planning_user'
)
    ALTER ROLE db_datareader ADD MEMBER [planning_user];
GO

IF NOT EXISTS (
    SELECT 1
    FROM sys.database_role_members drm
    JOIN sys.database_principals r ON drm.role_principal_id = r.principal_id
    JOIN sys.database_principals m ON drm.member_principal_id = m.principal_id
    WHERE r.name = N'db_datawriter' AND m.name = N'planning_user'
)
    ALTER ROLE db_datawriter ADD MEMBER [planning_user];
GO

IF NOT EXISTS (
    SELECT 1
    FROM sys.database_role_members drm
    JOIN sys.database_principals r ON drm.role_principal_id = r.principal_id
    JOIN sys.database_principals m ON drm.member_principal_id = m.principal_id
    WHERE r.name = N'db_ddladmin' AND m.name = N'planning_user'
)
    ALTER ROLE db_ddladmin ADD MEMBER [planning_user];
GO
