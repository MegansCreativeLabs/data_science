# Lektion 12 – Ladda in och orientera dig i databasen

**Kursvideo (Windows och SSMS):** [Ladda in AdventureWorks i SQL Server Management Studio](https://www.youtube.com/watch?v=Sb2NwN309g8)  
**Kursvideo (Docker):** [Ladda in AdventureWorks i Docker](https://www.youtube.com/watch?v=_0CLZptMU3s)  
**Föregående lektion:** [11 – Förstå index och undersök prestanda](11_indexes_and_performance.md)

## 1. Från exempeldata till en större databas

AdventureWorks är Microsofts exempeldatabas med bland annat kunder, order, produkter, försäljningsregioner och personal. Vi använder AdventureWorks2025 i SQL Server 2025.

Det tidigare biblioteksexemplet räckte för att lära oss tabeller, nycklar och JOIN. I AdventureWorks finns fler verklighetsnära relationer och ett betydligt större analysunderlag.

Det är samma grundprinciper som tidigare:

- förstå vad en rad i tabellen representerar,
- hitta uppgifterna som behövs,
- följa primärnycklar och främmande nycklar,
- formulera en SQL-fråga,
- kontrollera resultatet innan det används till analys.

Eftersom du redan arbetar med AdventureWorks2025 i SSMS behöver du inte göra om en fungerande återställning. Installationsstegen är här dokumentation för framtida bruk.

## 2. Backup och återställning

Kursfilen heter **AdventureWorks2025.bak**.

En .bak-fil är en säkerhetskopia av en SQL Server-databas. Det är inte en SQL-fil med textkommandon och filen kan inte användas direkt som en vanlig tabell eller DataFrame.

```mermaid
flowchart TD
    B["AdventureWorks2025.bak"] --> R["RESTORE – SQL Server"]
    R --> D["AdventureWorks2025 – databas"]
    D --> S["SSMS / VS Code / Python"]
```

| Begrepp | Betydelse |
|---|---|
| Backup | Säkerhetskopia av databasen |
| Restore | Återställning av databasen från backup |
| MDF | Vanlig primär datafil i SQL Server |
| LDF | Transaktionsloggfil |
| SQL Server | Servermotorn som läser och återställer backupen |
| SSMS | Klientverktyg för att styra och arbeta med servern |

Kursens backup kommer från SQL Server 2025. En äldre databasmotor kan inte återställa en backup från en nyare version. En uppgradering av klientverktyget SSMS ändrar inte servermotorns version.

AdventureWorksDW och AdventureWorksLT är andra varianter av exempeldatabasen. Kursen använder AdventureWorks2025, inte dessa alternativ.

## 3. Servern behöver tillgång till backupfilen

Det är SQL Server som läser backupen. Därför behöver serverns tjänst behörighet att läsa filen på den angivna sökvägen.

| Miljö | Var filen måste vara åtkomlig |
|---|---|
| SQL Server lokalt i Windows | På en plats SQL Servers Windows-tjänst kan läsa |
| SQL Server i Docker | Inne i containern eller i en monterad katalog |
| SQL Server på en annan dator | På en plats den andra datorns SQL Server kan läsa |

Att du kan se filen i Hämtade filer i Windows betyder inte alltid att SQL Servers tjänst har tillgång till den.

Detta är en vanlig skillnad mellan klientens sökväg och serverns sökväg.

## 4. Återställ i SSMS – huvudspår

Om AdventureWorks2025 ännu inte är installerad på den aktuella servern:

1. Hämta kursens AdventureWorks2025.bak från kurstillbehören.
2. Anslut till SQL Server i SSMS.
3. I **Object Explorer**, högerklicka på **Databases**.
4. Välj **Restore Database**.
5. Under Source, välj **Device** och öppna filväljaren.
6. Välj **Add** och lägg till backupfilen.
7. Kontrollera att Destination heter AdventureWorks2025.
8. Kontrollera på fliken **Files** att data- och loggfilerna ska skapas på giltiga platser på din server.
9. Välj **OK** och vänta på besked om att återställningen lyckats.
10. Uppdatera listan med **Refresh** vid behov.

```text
Object Explorer
└── Databases
    └── AdventureWorks2025
        ├── Database Diagrams
        ├── Tables
        ├── Views
        └── Programmability
```

Om databasen redan finns, kontrollera först om den går att använda. Återställ inte rutinmässigt ovanpå den befintliga databasen; det riskerar att skriva över arbete som redan lagrats.

## 5. Alternativ: återställ i Docker

Detta avsnitt är relevant om SQL Server körs i en container. För ditt Windows/SSMS-upplägg behövs det normalt inte.

Kontrollera containerns namn i terminalen:

```bash
docker ps
```

Gör backupen tillgänglig i containern. Exempel, med ett påhittat containernamn:

```bash
docker exec sql2025 mkdir -p /var/opt/mssql/backup
docker cp AdventureWorks2025.bak sql2025:/var/opt/mssql/backup/AdventureWorks2025.bak
```

Anpassa containernamnet och värddatorns sökväg. SQL Server måste ha rätt att läsa filen. En monterad mapp är också ett alternativ.

### Läs backupens logiska filnamn

Kör SQL-kommandot i ett frågefönster anslutet till servern:

```sql
RESTORE FILELISTONLY
FROM DISK = N'/var/opt/mssql/backup/AdventureWorks2025.bak';
```

Kommandot visar filinformation men återställer inte databasen.

I kursens backup är de logiska namnen AdventureWorks och AdventureWorks_log. Kontrollera ändå de faktiska namnen i FILELISTONLY.

| Typ | Logiskt namn i backupen | Exempel på fysisk sökväg |
|---|---|---|
| Data | AdventureWorks | /var/opt/mssql/data/AdventureWorks2025.mdf |
| Logg | AdventureWorks_log | /var/opt/mssql/data/AdventureWorks2025_log.ldf |

### RESTORE DATABASE

Om databasen inte redan finns och filnamnen och sökvägarna är korrekta:

```sql
RESTORE DATABASE [AdventureWorks2025]
FROM DISK = N'/var/opt/mssql/backup/AdventureWorks2025.bak'
WITH
    MOVE N'AdventureWorks'
        TO N'/var/opt/mssql/data/AdventureWorks2025.mdf',
    MOVE N'AdventureWorks_log'
        TO N'/var/opt/mssql/data/AdventureWorks2025_log.ldf';
```

MOVE kopplar backupens logiska filnamn till en fysisk plats för den återställda databasen. Det här exemplet innehåller inte REPLACE för att inte avsiktligt skriva över en befintlig databas.

Microsofts [guide för återställning i en SQL Server-container](https://learn.microsoft.com/en-us/sql/linux/migrate/tutorial-restore-backup-sql-server-container?view=sql-server-ver17) är en kompletterande referens. Anpassa guidens exempel till kursens faktiska fil och databas.

## 6. Kontrollera server och databas

```sql
SELECT DB_NAME() AS AktuellDatabas;
```

Resultat när rätt databas är vald:

| AktuellDatabas |
|---|
| AdventureWorks2025 |

Du kan också ange databas explicit när du öppnar ett skript i SSMS:

```sql
USE AdventureWorks2025;
GO

SELECT DB_NAME() AS AktuellDatabas;
```

GO är en batchavgränsare i klientverktyg som SSMS, inte ett T-SQL-kommando som ska skickas till servern via Python.

Att du är ansluten till SQL Server betyder inte automatiskt att frågefönstret använder AdventureWorks2025. Kontrollera databasvalet ovanför frågan.

## 7. Databas, schema och tabell

I AdventureWorks finns flera scheman. Ett schema är en namngiven grupp av databasobjekt och en del av objektets fullständiga namn.

```text
SQL Server
└── AdventureWorks2025                 Databas
    ├── Sales                           Schema
    │   ├── Customer                    Tabell
    │   ├── SalesOrderHeader             Tabell
    │   ├── SalesOrderDetail             Tabell
    │   └── SalesTerritory               Tabell
    ├── Production                     Schema
    │   ├── Product                     Tabell
    │   ├── ProductSubcategory           Tabell
    │   └── ProductCategory              Tabell
    ├── Person                         Schema
    │   └── Person                       Tabell
    └── HumanResources                 Schema
        └── Employee                    Tabell
```

När vi skriver Sales.SalesOrderHeader betyder det **schema.tabell**, inte databas.tabell.

Ett fullständigare namn är AdventureWorks2025.Sales.SalesOrderHeader: **databas.schema.tabell**.

```sql
SELECT TOP (5) SalesOrderID, CustomerID, OrderDate
FROM Sales.SalesOrderHeader
ORDER BY SalesOrderID;
```

TOP begränsar antalet rader, medan ORDER BY avgör vilka fem rader som visas först.

### Orientera dig med SQL

```sql
SELECT TABLE_SCHEMA, TABLE_NAME
FROM INFORMATION_SCHEMA.TABLES
WHERE TABLE_TYPE = 'BASE TABLE'
ORDER BY TABLE_SCHEMA, TABLE_NAME;
```

Visar tabellnamn och tillhörande scheman för tabeller som är synliga med dina behörigheter.

```sql
SELECT COLUMN_NAME, DATA_TYPE, IS_NULLABLE
FROM INFORMATION_SCHEMA.COLUMNS
WHERE TABLE_SCHEMA = 'Sales'
  AND TABLE_NAME = 'SalesOrderHeader'
ORDER BY ORDINAL_POSITION;
```

Visar kolumner, datatyper och om NULL är tillåtet. Det är metadata om tabellens struktur, inte lagrade order.

I videon tittar läraren även på Person.Person och HumanResources.Employee:

```sql
SELECT TOP (5) BusinessEntityID, FirstName, LastName
FROM Person.Person
ORDER BY BusinessEntityID;

SELECT TOP (5) BusinessEntityID, JobTitle, HireDate
FROM HumanResources.Employee
ORDER BY BusinessEntityID;
```

## 8. Läs ett avgränsat ER-diagram

För att förstå försäljningsdata räcker det att börja med tre tabeller och deras relationer.

```mermaid
erDiagram
    CUSTOMER ||--o{ SALES_ORDER_HEADER : CustomerID
    SALES_ORDER_HEADER ||--o{ SALES_ORDER_DETAIL : SalesOrderID
    CUSTOMER {
        int CustomerID PK
    }
    SALES_ORDER_HEADER {
        int SalesOrderID PK
        int CustomerID FK
        datetime OrderDate
    }
    SALES_ORDER_DETAIL {
        int SalesOrderID PK, FK
        int SalesOrderDetailID PK
        int ProductID
        smallint OrderQty
    }
```

Diagrammet är ett förenklat utsnitt; de verkliga tabellerna har fler kolumner och relationer.

| Tabell | En rad motsvarar | Identifierare |
|---|---|---|
| Sales.Customer | En kund | CustomerID |
| Sales.SalesOrderHeader | En order | SalesOrderID |
| Sales.SalesOrderDetail | En orderrad | SalesOrderID + SalesOrderDetailID |

SalesOrderDetail har en sammansatt primärnyckel. SalesOrderID är både del av primärnyckeln och främmande nyckel till SalesOrderHeader.

I SSMS kan ett databasdiagram skapas från **Database Diagrams → New Database Diagram** när behörigheterna och diagramstödet finns. Välj gärna några relevanta tabeller först, eftersom ett diagram med samtliga AdventureWorks-tabeller kan bli svåröverskådligt.

## 9. Följ ID-värden från kund till orderrad

Påhittade värden, för att visa relationerna:

**Sales.Customer**

| CustomerID |
|---:|
| 10 |

**Sales.SalesOrderHeader**

| SalesOrderID | CustomerID | OrderDate |
|---:|---:|---|
| 1001 | 10 | 2025-01-15 |

**Sales.SalesOrderDetail**

| SalesOrderID | SalesOrderDetailID | ProductID | OrderQty |
|---:|---:|---:|---:|
| 1001 | 1 | 501 | 2 |
| 1001 | 2 | 502 | 1 |
| 1001 | 3 | 503 | 4 |

```mermaid
flowchart LR
    C["CustomerID 10"] --> H["Order 1001"]
    H --> D1["Rad 1 – 2 st"]
    H --> D2["Rad 2 – 1 st"]
    H --> D3["Rad 3 – 4 st"]
    classDef match fill:#f9e4b7,stroke:#a77b32,color:#35280b
    class C,H match
```

| Vad vi räknar | Antal i exemplet |
|---|---:|
| Kunder | 1 |
| Order | 1 |
| Orderrader | 3 |
| Sålda enheter (SUM(OrderQty)) | 7 |

Att en order visas tre gånger efter JOIN betyder inte att kunden har tre order.

```sql
SELECT h.CustomerID, h.SalesOrderID,
       d.SalesOrderDetailID, d.ProductID, d.OrderQty
FROM Sales.SalesOrderHeader AS h
INNER JOIN Sales.SalesOrderDetail AS d
    ON h.SalesOrderID = d.SalesOrderID
ORDER BY h.SalesOrderID, d.SalesOrderDetailID;
```

## 10. Kopplingar i försäljningsanalysen

I din tidigare uppgift behövde du analysera försäljning per produktkategori, månad och region. Varje analys har en väg genom AdventureWorks.

### Produktkategori

```text
Sales.SalesOrderDetail
     ProductID
         ↓
Production.Product
     ProductSubcategoryID
         ↓
Production.ProductSubcategory
     ProductCategoryID
         ↓
Production.ProductCategory
     Name
```

```sql
SELECT pc.Name AS Kategori,
       SUM(d.LineTotal) AS Forsaljning
FROM Sales.SalesOrderDetail AS d
INNER JOIN Production.Product AS p
    ON d.ProductID = p.ProductID
INNER JOIN Production.ProductSubcategory AS ps
    ON p.ProductSubcategoryID = ps.ProductSubcategoryID
INNER JOIN Production.ProductCategory AS pc
    ON ps.ProductCategoryID = pc.ProductCategoryID
GROUP BY pc.ProductCategoryID, pc.Name
ORDER BY Forsaljning DESC;
```

INNER JOIN innebär att endast orderrader som matchar hela kategorikedjan kommer med. Om även produkter utan kategori ska inkluderas krävs en annan koppling, exempelvis LEFT JOIN, och en tydlig kategori för saknade matchningar. Kontrollera totalsumman mot den orderradsdata som ska ingå.

### Kalendermånad

```sql
SELECT YEAR(h.OrderDate) AS Ar,
       MONTH(h.OrderDate) AS Manad,
       SUM(d.LineTotal) AS Forsaljning
FROM Sales.SalesOrderHeader AS h
INNER JOIN Sales.SalesOrderDetail AS d
    ON h.SalesOrderID = d.SalesOrderID
GROUP BY YEAR(h.OrderDate), MONTH(h.OrderDate)
ORDER BY Ar, Manad;
```

Orderdatum kommer från orderhuvudet, beloppet LineTotal från respektive orderrad.

### Region

```sql
SELECT COALESCE(t.Name, N'Saknar region') AS Region,
       SUM(d.LineTotal) AS Forsaljning
FROM Sales.SalesOrderDetail AS d
INNER JOIN Sales.SalesOrderHeader AS h
    ON d.SalesOrderID = h.SalesOrderID
LEFT JOIN Sales.SalesTerritory AS t
    ON h.TerritoryID = t.TerritoryID
GROUP BY t.TerritoryID, t.Name
ORDER BY Forsaljning DESC;
```

Här används orderns TerritoryID, inte exempelvis kundens adress. Vilken geografisk definition som är relevant beror på verksamhetens fråga. LEFT JOIN gör att orderrader utan matchande försäljningsregion inte tappas enbart på grund av den kopplingen.

Frågorna är exempel för att knyta samman kursens begrepp med ditt tidigare arbete; de har inte körts mot din egen installation i detta arbete.

[Fortsätt till lektion 13 – Hämta SQL-data från Python](13_sql_from_python.md)
