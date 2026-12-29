# Lektion 13 – Hämta SQL-data från Python

**Kursvideo:** [Hämta SQL-data från Python](https://www.youtube.com/watch?v=aaFGmEtczoM)  
**Föregående lektion:** [12 – Ladda in och orientera dig i databasen](12_adventureworks_database.md)

## 1. SQL + Python i ett analysarbete

SQL kan hämta, filtrera, koppla ihop och sammanfatta data i databasen. Python kan sedan använda resultatet för fortsatt bearbetning, statistik och visualisering.

```mermaid
flowchart TD
    DB["AdventureWorks2025 – lagrade tabeller"] --> SQL["SQL: SELECT, JOIN, WHERE, GROUP BY"]
    SQL --> DF["pandas DataFrame"]
    DF --> AN["Python: analys, statistik och visualisering"]
```

Du behöver inte kopiera hela databasen till Python. Hämta de kolumner och rader som analysen behöver.

I ditt tidigare AdventureWorks-projekt användes just denna arbetsgång med pyodbc, SQLAlchemy och pandas samt funktionen query_df().

## 2. Hur Python kommunicerar med SQL Server

Python ansluter till SQL Server, inte till SSMS. SSMS är en annan klient och behöver inte vara öppet medan Python kör frågor. SQL Server måste däremot vara igång.

```mermaid
flowchart TD
    P["Pythonkod + pandas"]
    A["SQLAlchemy – anslutningar och SQL-uttryck"]
    O["pyodbc – Python till ODBC"]
    D["Microsoft ODBC Driver 18 – installerad på datorn"]
    S["SQL Server – AdventureWorks2025"]
    P -->|Fråga| A
    A --> O
    O --> D
    D --> S
    S -.->|Resultat tillbaka| D
    D -.-> O
    O -.-> A
    A -.-> P
```

| Del | Roll |
|---|---|
| Python | Språket och programmet som använder data |
| pandas | Läser frågeresultatet till en DataFrame |
| SQLAlchemy | Hanterar engine, anslutningar, SQL-uttryck och parametrar |
| pyodbc | Pythonpaket som kommunicerar genom ODBC |
| ODBC Driver 18 for SQL Server | Separat systemdrivrutin för kontakten med SQL Server |
| SQL Server | Kör SQL och lagrar databaser |
| SSMS | Separat klient som också kan jobba mot samma server |

ODBC står för Open Database Connectivity. Att installera pyodbc med pip installerar inte automatiskt Microsofts ODBC-drivrutin.

## 3. Projektmiljö i VS Code och Jupyter

Ditt tidigare projekt använder en virtuell Pythonmiljö, .venv, och Jupyter i VS Code. Det är viktigt att notebookens kernel pekar på den miljö där paketen finns.

I en notebook:

```python
import sys

print(sys.executable)
```

Detta visar vilken Pythoninstallation som faktiskt kör cellen.

Installera nödvändiga paket i den valda miljön vid behov. I en notebook kan du använda:

```python
%pip install pandas sqlalchemy pyodbc
```

I en terminal med rätt Pythonmiljö:

```bash
python -m pip install pandas sqlalchemy pyodbc
```

Kontrollera importerna och vilka ODBC-drivrutiner som är tillgängliga:

```python
import pandas as pd
import pyodbc

from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

print(pyodbc.drivers())
```

I listan ska ODBC Driver 18 for SQL Server finnas om den är korrekt installerad. Om listan saknar drivrutinen behöver systemdrivrutinen installeras separat, inte bara Pythonpaketen.

## 4. Anslutningsuppgifter

| Inställning | Betydelse |
|---|---|
| Server | Namn eller adress till SQL Server |
| Port | Nätverksport om en sådan behöver anges |
| Database | AdventureWorks2025 |
| Driver | ODBC Driver 18 for SQL Server |
| Authentication | Windowsidentitet eller SQL-inloggning |
| Encrypt | Kryptering av kommunikationen |
| TrustServerCertificate | Om servercertifikatets tillförlitlighet ska kontrolleras |

SQL Server Management Studio kan hjälpa dig att hitta servernamnet från den fungerande anslutningen. Det är samma databasmotor Python ska ansluta till.

Filmen visar även Docker och SQL-autentisering. Eftersom ditt huvudspår är SQL Server 2025 lokalt i Windows med Windows Authentication börjar vi med det.

## 5. Skapa en engine med Windowsautentisering

Importera paketen:

```python
import pandas as pd

from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL
```

Använd servernamnet från din fungerande SSMS-anslutning:

```python
server = r"DITT_SERVERNAMN"
database = "AdventureWorks2025"

connection_url = URL.create(
    "mssql+pyodbc",
    host=server,
    database=database,
    query={
        "driver": "ODBC Driver 18 for SQL Server",
        "Encrypt": "yes",
        "TrustServerCertificate": "no",
    },
)

engine = create_engine(connection_url)
```

Byt DITT_SERVERNAMN till ditt riktiga servernamn. För en namngiven instans kan det exempelvis se ut som r"DATORNAMN\INSTANS". Använd inte ett påhittat servernamn som om det vore din faktiska anslutning.

| Kodrad | Betydelse |
|---|---|
| mssql+pyodbc | SQL Server som databasdialekt och pyodbc som anslutningslager |
| host=server | Servernamnet |
| database=database | Vilken databas som ska användas |
| driver | Vilken installerad ODBC-drivrutin som används |
| Encrypt=yes | Krypterad kommunikation |
| TrustServerCertificate=no | Certifikatet ska verifieras |
| create_engine | Skapar SQLAlchemys engine |

När användarnamn och lösenord saknas i denna URL använder SQLAlchemys pyodbc-dialekt Windowsautentisering genom Trusted_Connection.

### Certifikat på en egen lokal utvecklingsserver

Om servern använder ett självsignerat certifikat kan ODBC Driver 18 ge ett certifikatfel. Den ordinarie lösningen är ett korrekt betrott certifikat.

På en egen, lokalt kontrollerad övningsserver kan man välja TrustServerCertificate=yes om man har verifierat att det är den avsedda lokala servern och förstår att certifikatkontrollen då kringgås. Det innebär inte att användaren är autentiserad och bör inte vara en generell lösning för fjärrservrar eller produktionsmiljöer.

Windows Authentication, kryptering och servercertifikatkontroll är tre skilda inställningar.

## 6. SQL-autentisering som alternativ

Om kursmiljön använder ett SQL-konto, exempelvis en container, kan anslutningen i stället byggas med SQL-autentisering.

```python
from getpass import getpass

server = "DITT_SERVERNAMN"
username = input("SQL-användarnamn: ")
password = getpass("SQL-lösenord: ")

connection_url = URL.create(
    "mssql+pyodbc",
    username=username,
    password=password,
    host=server,
    database="AdventureWorks2025",
    query={
        "driver": "ODBC Driver 18 for SQL Server",
        "Encrypt": "yes",
        "TrustServerCertificate": "no",
    },
)

engine = create_engine(connection_url)
```

För en container med publicerad TCP-port kan du lägga till port= i URL.create med rätt portnummer från din installation. Filmens port och användarnamn är exempel, inte inställningar som gäller alla.

URL.create hanterar anslutningsuppgifterna utan att du manuellt måste URL-koda specialtecken i lösenordet. URL-kodning är inte en krypteringsmetod.

Spara aldrig lösenord direkt i en notebook, i sparad utdata eller på GitHub. getpass döljer inmatningen men lösenordet finns fortfarande i processens minne. Miljövariabler är ett annat alternativ; en eventuell .env-fil med lösenord ska inte versionshanteras.

## 7. Testa anslutningen – en engine är inte en anslutning ännu

create_engine skapar ett objekt med inställningar för hur anslutningar ska öppnas och återanvändas. Själva serverkontakten sker normalt först när en anslutning används.

```python
with engine.connect() as connection:
    kontroll = pd.read_sql_query(
        text("SELECT DB_NAME() AS AktuellDatabas;"),
        connection
    )

display(kontroll)
```

Förväntat resultat när anslutningen är rätt:

| AktuellDatabas |
|---|
| AdventureWorks2025 |

with-blocket lämnar tillbaka anslutningen när det avslutas, även om något går fel. En fysisk anslutning kan ligga kvar i SQLAlchemys pool för återanvändning. Det betyder inte att du ska hålla ett aktivt connection-objekt öppet mellan notebookceller.

## 8. Bygg en återanvändbar funktion – query_df()

Precis som i ditt AdventureWorks-projekt kan vi samla upprepad anslutningskod i en funktion.

```python
def query_df(sql, params=None):
    with engine.connect() as connection:
        return pd.read_sql_query(
            text(sql),
            connection,
            params=params
        )
```

| Del | Uppgift |
|---|---|
| def query_df(sql, params=None) | Funktion som tar emot SQL-text och eventuella parametrar |
| engine.connect() | Hämtar en anslutning till databasen |
| text(sql) | Skapar SQLAlchemy-uttryck av SQL-texten |
| pd.read_sql_query | Kör en läsfråga och formar resultatet till en DataFrame |
| params=params | Skickar filtervärden separat |
| return | Returnerar DataFrame till anropande kod |

Nu slipper du öppna och stänga en anslutning manuellt varje gång du vill hämta ett resultat.

## 9. Hämta en DataFrame

```python
sql = """
SELECT TOP (5)
       ProductID,
       Name,
       ListPrice
FROM Production.Product
ORDER BY ProductID;
"""

df = query_df(sql)

display(df)
```

SQL Server utför SELECT, FROM, TOP och ORDER BY. Resultatet transporteras tillbaka och pandas skapar en DataFrame.

I ett illustrativt exempel kan en DataFrame se ut så här:

| DataFrame-index | ProductID | Name | ListPrice |
|---:|---:|---|---:|
| 0 | 101 | Produkt A | 500 |
| 1 | 102 | Produkt B | 1500 |
| 2 | 103 | Produkt C | 2500 |

Detta är påhittade värden för att visa strukturen, inte de faktiska fem första produkterna i AdventureWorks.

DataFrame-index 0, 1, 2 är inte samma sak som databasens ProductID. ProductID är produktens identifierare.

```python
df.head()
df.shape
df.dtypes
df.info()
```

| pandas-uttryck | Vad det visar |
|---|---|
| df.head() | Första fem raderna i redan hämtad DataFrame |
| df.shape | Antal rader och kolumner |
| df.dtypes | Datatyper i Python |
| df.info() | Struktur, datatyper och antal värden som inte saknas |

df.head() begränsar inte i efterhand mängden data som SQL Server redan skickat. Använd TOP och WHERE i SQL för att begränsa data innan överföring.

SQL Servers och pandas datatyper är inte alltid identiska. Exempelvis kan decimalvärden konverteras till flyttal av pandas standardinställning, och saknade värden kan visas som NaN, NaT eller None beroende på datatyp. Kontrollera datatyper och precision när exakta ekonomiska beräkningar är viktiga.

## 10. Parametrar – håll värden åtskilda från SQL

```python
sql = """
SELECT ProductID, Name, ListPrice
FROM Production.Product
WHERE ListPrice >= :min_pris
ORDER BY ProductID;
"""

df = query_df(sql, {"min_pris": 1000})
display(df)
```

```text
SQL-text:       WHERE ListPrice >= :min_pris
Parametrar:     min_pris = 1000
                           ↓
                    SQLAlchemy → pyodbc → SQL Server
                           ↓
                    DataFrame med matchande produkter
```

I det påhittade exemplet från avsnitt 9:

| ProductID | Name | ListPrice |
|---:|---|---:|
| 102 | Produkt B | 1500 |
| 103 | Produkt C | 2500 |

Vi kan ändra min_pris utan att skriva om SQL-frågan:

```python
df = query_df(sql, {"min_pris": 2000})
```

Parametern gäller ett värde, inte en SQL-identifierare som tabellnamn eller kolumnnamn.

### Undvik att bygga SQL med okontrollerade värden i en f-sträng

```python
# Rekommenderat:
sql = "SELECT ProductID, Name FROM Production.Product WHERE ListPrice >= :pris"
df = query_df(sql, {"pris": 1000})
```

Filtervärden skickas separat och behandlas som data. Att sammanfoga inmatade värden direkt med SQL-text kan göra att de feltolkas som kod. Parametrar hjälper både mot SQL-injektion och fel vid formatering av text, tal och datum.

## 11. Exempel från din försäljningsanalys

### Hämta försäljning per kalendermånad

```python
sql_manad = """
SELECT DATEFROMPARTS(YEAR(h.OrderDate), MONTH(h.OrderDate), 1) AS Manad,
       SUM(d.LineTotal) AS Forsaljning
FROM Sales.SalesOrderHeader AS h
INNER JOIN Sales.SalesOrderDetail AS d
    ON h.SalesOrderID = d.SalesOrderID
GROUP BY YEAR(h.OrderDate), MONTH(h.OrderDate)
ORDER BY Manad;
"""

df_manad = query_df(sql_manad)
df_manad["Manad"] = pd.to_datetime(df_manad["Manad"])

display(df_manad.head())
```

SQL räknar försäljning från varje orderrad och grupperar den per år och månad. En rad i resultatet är en månad. pandas tar emot en färdig tidsserie.

```python
import matplotlib.pyplot as plt

fig, ax = plt.subplots(figsize=(11, 5))

ax.plot(
    df_manad["Manad"],
    df_manad["Forsaljning"],
    color="#78917B",
    marker="o",
    linewidth=2
)

ax.set_title("Försäljning per kalendermånad")
ax.set_xlabel("Månad")
ax.set_ylabel("Försäljning (LineTotal)")
ax.grid(alpha=0.2)

fig.autofmt_xdate()
fig.tight_layout()
plt.show()
```

Färgen följer den mjuka salviagröna stil som användes i din månadsvisualisering. matplotlib måste finnas installerat i den valda kernelmiljön.

### Filtrera en vald period

```python
from datetime import date

sql_period = """
SELECT h.SalesOrderID, h.OrderDate, h.SubTotal
FROM Sales.SalesOrderHeader AS h
WHERE h.OrderDate >= :startdatum
  AND h.OrderDate < :slutdatum
ORDER BY h.OrderDate, h.SalesOrderID;
"""

df_period = query_df(
    sql_period,
    {
        "startdatum": date(2025, 1, 1),
        "slutdatum": date(2026, 1, 1)
    }
)
```

Detta exempel filtrerar kalenderåret 2025. Inga specifika AdventureWorks-resultat för perioden påstås här; databasens faktiska datumintervall avgör vilka rader som finns. Halvöppna intervall (inkluderande start, exkluderande slut) fungerar även när datumkolumnen innehåller klockslag.

## 12. Kontrollera SQL-resultatet och DataFrame

Gör gärna resultatkontrollen både i SSMS och Python med samma databas och samma urval.

```sql
SELECT COUNT(*) AS AntalOrder,
       MIN(OrderDate) AS ForstaOrderdatum,
       MAX(OrderDate) AS SistaOrderdatum,
       SUM(SubTotal) AS Forsaljning
FROM Sales.SalesOrderHeader;
```

```python
kontroll = query_df("""
SELECT COUNT(*) AS AntalOrder,
       MIN(OrderDate) AS ForstaOrderdatum,
       MAX(OrderDate) AS SistaOrderdatum,
       SUM(SubTotal) AS Forsaljning
FROM Sales.SalesOrderHeader
""")

display(kontroll)
```

Resultaten ska motsvara samma datauttag. För exakta belopp kan datatyp och konvertering i pandas behöva kontrolleras utöver att beloppen ser lika ut.

Observera att SELECT COUNT(*) på SQL Server räknar alla lagrade rader i det angivna urvalet, medan len(df) räknar raderna som faktiskt hämtats till en DataFrame.

### Bearbeta DataFrame lokalt

```python
df_sorterad = df_manad.sort_values("Forsaljning", ascending=False)
```

Denna kod förändrar inte databasens tabeller. Den skapar ett lokalt sorterat resultat för Pythonanalysen. Att skriva tillbaka data kräver en separat, uttrycklig databasoperation med rätt behörigheter.

## 13. Felsök anslutningen steg för steg

| Problem | Kontroll |
|---|---|
| ModuleNotFoundError | Är paketet installerat i notebookens valda kernel? |
| ODBC-drivrutin saknas | Kontrollera pyodbc.drivers(); paketet och systemdrivrutinen är olika |
| Servern hittas inte | Kontrollera servernamn, port och att SQL Server är igång |
| Login failed | Kontrollera autentisering och behörigheter; dela inte lösenord |
| Certifikatfel | Kontrollera certifikat och krypteringsinställningar |
| Invalid object name | Kontrollera DB_NAME(), schema och tabellnamn |
| Oväntat antal rader | Kör samma fråga i SSMS och jämför urval, JOIN och parametrar |

Om SSMS fungerar är det en bra utgångspunkt, men Python behöver fortfarande rätt driver, kernel och sina egna fungerande anslutningsinställningar.

När en engine inte längre behövs och inga aktiva arbetsanslutningar används kan dess pool frigöras:

```python
engine.dispose()
```

Det stänger resurserna i engine-poolen, inte SQL Server eller databasen.
