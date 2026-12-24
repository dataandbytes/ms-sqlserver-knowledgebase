---
topic: Row-level security for Power BI over SQL Server, in the model or in the database
keywords: [row-level security, RLS, USERPRINCIPALNAME, security policy, SUSER_SNAME, single sign-on, Kerberos, gateway, DirectQuery, Viewer]
use_when: Restricting which rows each Power BI user sees, or deciding whether the model or SQL Server should enforce it.
---

# Row-Level Security

| | In the Power BI model | In SQL Server |
|---|---|---|
| Works with | Import and DirectQuery | DirectQuery with single sign-on only |
| Protects | This model | Every tool that queries the database |
| User identity | `USERPRINCIPALNAME()` | The Windows login, passed by Kerberos through the gateway |

## Rules in the model

Keep who-sees-what in a SQL table, so access changes are data changes:

```sql
CREATE TABLE dw.UserRegion (
    UserPrincipalName NVARCHAR(256) NOT NULL,
    LoginName         NVARCHAR(128) NOT NULL,   -- DOMAIN\user, used by the database rule below
    Region            NVARCHAR(50)  NOT NULL,
    CONSTRAINT PK_UserRegion PRIMARY KEY (UserPrincipalName, Region)
);
GO
CREATE VIEW pbi.[User Region] AS
SELECT UserPrincipalName, Region FROM dw.UserRegion;
GO
```

Import `User Region` as a hidden, unrelated table, and add this rule to `Customer` in a role:

```dax
'Customer'[Region] IN
    CALCULATETABLE (
        VALUES ( 'User Region'[Region] ),
        'User Region'[UserPrincipalName] = USERPRINCIPALNAME ()
    )
```

## Rules in the database

```sql
CREATE FUNCTION dw.fn_CustomerAccess (@CustomerKey INT)
RETURNS TABLE WITH SCHEMABINDING AS
RETURN
    SELECT 1 AS allowed
    FROM dw.DimCustomer c
    JOIN dw.UserRegion u ON u.Region = c.Region
    WHERE c.CustomerKey = @CustomerKey AND u.LoginName = SUSER_SNAME();
GO
CREATE SECURITY POLICY dw.SalesAccess
    ADD FILTER PREDICATE dw.fn_CustomerAccess(CustomerKey) ON dw.FactSales
    WITH (STATE = OFF);   -- turn on after testing
GO
```

**Key rules:**
- Model RLS restricts only users with the Viewer role in the workspace. Admins, Members and Contributors see everything.
- Without single sign-on, DirectQuery uses the stored credentials for everyone, so a SQL Server policy sees one login and cannot tell users apart.
- Do not combine a SQL Server policy with Import and expect per-user results. The policy filters the refresh account, so the model can silently load only part of the data.
- SQL Server rejects a security policy on a table that an indexed view references (error 33265). Drop the indexed view, or enforce security in the model.
- A policy on the fact does not protect copies of it. Summary tables such as `dw.AggSales` need their own.
- For guests, check what `USERPRINCIPALNAME()` returns before relying on it. It can differ from their email address.
- A user missing from `User Region` sees no rows, which is the safe default. Test with **View as** in Desktop and **Test as role** in the service.
