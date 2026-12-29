# Lektion 10 – Forma resultat med funktioner

**Kursvideo:** [Forma resultat med funktioner](https://www.youtube.com/watch?v=aSpsg9vlYJc)  
**Föregående lektion:** [09 – Kombinera tabeller och räkna rätt](09_joins_and_counting.md)

## 1. Bearbeta data direkt i SQL

En SQL-fråga kan både hämta värden och skapa nya resultatkolumner. Vi kan till exempel kategorisera order, sätta ihop namn, bearbeta datum och hantera saknade värden innan resultatet skickas till Python.

```text
Lagrade data → SELECT med uttryck och funktioner → Bearbetat resultat
```

En vanlig SELECT ändrar inte lagrade värden. Det beräknade resultatet finns i frågans resultat, inte automatiskt i en ny kolumn i tabellen.

Vi följer kursens exempel med fyra order. Amount är ett decimalbelopp; 0 betyder kostnadsfritt och NULL betyder att beloppet saknas. Exemplet förutsätter att beloppen inte är negativa.

| OrderId | OrderDate | Amount (kr) |
|---:|---|---:|
| 201 | 2025-01-10 | 1200 |
| 202 | 2026-01-10 | 650 |
| 203 | 2026-01-20 | 0 |
| 204 | 2026-02-01 | NULL |

## 2. CASE – villkor och kategorisering

CASE motsvarar grundidén bakom if/elif/else i Python, men är ett SQL-uttryck som returnerar ett värde.

```sql
SELECT OrderId, Amount,
       CASE
           WHEN Amount IS NULL THEN N'Saknar belopp'
           WHEN Amount >= 1000 THEN N'Stor'
           WHEN Amount > 0 THEN N'Mindre'
           ELSE N'Ingen kostnad'
       END AS Kategori
FROM Orders
ORDER BY OrderId;
```

| Del | Betydelse |
|---|---|
| CASE | Inleder villkorsuttrycket |
| WHEN | Anger ett villkor |
| THEN | Värdet om detta är första sanna villkoret |
| ELSE | Värdet när inget WHEN uppfylls |
| END | Avslutar uttrycket |
| AS Kategori | Namn på resultatkolumnen |

### Resultat

| OrderId | Amount | Kategori |
|---:|---:|---|
| 201 | 1200 | Stor |
| 202 | 650 | Mindre |
| 203 | 0 | Ingen kostnad |
| 204 | NULL | Saknar belopp |

```mermaid
flowchart TD
    A["Amount"] --> B{"IS NULL?"}
    B -->|Ja| N["Saknar belopp"]
    B -->|Nej| C{">= 1000?"}
    C -->|Ja| S["Stor"]
    C -->|Nej| D{"> 0?"}
    D -->|Ja| M["Mindre"]
    D -->|Nej| Z["Ingen kostnad"]
```

CASE utvärderar WHEN-villkoren i angiven ordning och returnerar värdet för det första som är sant. Om Amount > 0 ligger före Amount >= 1000 hamnar även 1200 i Mindre. Börja därför med det mer specifika villkoret.

Utan ELSE blir resultatet NULL när inget WHEN är sant. Om negativa belopp förekommer, exempelvis krediteringar, behövs en särskild kategori i stället för att kalla dem kostnadsfria.

### Enkel CASE

När ett värde jämförs med flera fasta alternativ kan vi skriva:

```sql
SELECT Status,
       CASE Status
           WHEN N'B' THEN N'Betald'
           WHEN N'O' THEN N'Obetald'
           ELSE N'Annan status'
       END AS StatusText
FROM Orders;
```

Detta är ett separat exempel som förutsätter att Orders har en Status-kolumn med koder B och O. Den enkla CASE-formen jämför likhet; den första formen passar intervall och IS NULL.

### Egen sortering med CASE

```sql
SELECT OrderId, Amount
FROM Orders
ORDER BY CASE
             WHEN Amount IS NULL THEN 1
             ELSE 0
         END,
         Amount DESC;
```

Här visas order med belopp först, sorterade från högst till lägst, sedan order med saknade belopp. För deterministisk ordning när belopp är lika kan OrderId läggas sist.

### Villkorsstyrd aggregering

```sql
SELECT COUNT(*) AS AntalOrder,
       SUM(CASE WHEN Amount >= 1000 THEN 1 ELSE 0 END) AS StoraOrder,
       SUM(CASE WHEN Amount IS NULL THEN 1 ELSE 0 END) AS SaknarBelopp
FROM Orders;
```

| AntalOrder | StoraOrder | SaknarBelopp |
|---:|---:|---:|
| 4 | 1 | 1 |

Varje rad bidrar med 1 eller 0 till respektive summa. Detta gör det möjligt att skapa flera nyckeltal i samma fråga.

## 3. NULL – saknat värde

| Värde | Betydelse i orderexemplet |
|---|---|
| NULL | Okänt eller ännu inte registrerat belopp |
| 0 | Beloppet är känt och ordern är kostnadsfri |
| N'' | En tom textsträng, inte ett numeriskt belopp |

Använd IS NULL eller IS NOT NULL för att kontrollera saknade värden.

```sql
SELECT OrderId, Amount
FROM Orders
WHERE Amount IS NULL;
```

Resultat: order 204. Jämförelse med = NULL är inte ett korrekt test för saknade värden.

### COALESCE – första värdet som inte är NULL

```sql
SELECT COALESCE(CAST(NULL AS nvarchar(40)),
                N'Ingen kontaktuppgift') AS Kontakt;
```

Resultat: Ingen kontaktuppgift.

| Uttryck | Resultat |
|---|---|
| COALESCE(NULL, 5, 10) | 5 |
| COALESCE(0, 5) | 0 |
| COALESCE(N'', N'Saknas') | Tom text |
| COALESCE(CAST(NULL AS nvarchar(20)), N'Saknas') | Saknas |

COALESCE kan ta flera argument. SQL Server bestämmer resultatets typ utifrån argumentens datatyper och typprioritet, så det är bra att kombinera kompatibla typer.

SQL Servers ISNULL fyller en liknande uppgift med två argument, men datatypsreglerna skiljer sig från COALESCE.

```sql
SELECT ISNULL(CAST(NULL AS nvarchar(30)), N'Saknas') AS Kontakt;
```

### Räkna och summera saknade belopp

```sql
SELECT COUNT(*) AS AntalOrder,
       COUNT(Amount) AS AntalMedBelopp,
       SUM(Amount) AS Total,
       AVG(Amount) AS Medelbelopp
FROM Orders;
```

| AntalOrder | AntalMedBelopp | Total | Medelbelopp (ungefär) |
|---:|---:|---:|---:|
| 4 | 3 | 1850 | 616,67 |

SUM och AVG ignorerar NULL; 0 ingår däremot. AVG(COALESCE(Amount, 0)) skulle ge 462,50. Om det saknade beloppet faktiskt är okänt saknas stöd för att välja noll.

NULLIF kan exempelvis användas för att göra en nämnare som är 0 till NULL:

```sql
SELECT CAST(10 AS decimal(10,2)) / NULLIF(0, 0) AS Kvot;
```

Resultatet blir NULL i stället för divisionsfel.

## 4. Textfunktioner – string functions

| Funktion | Uppgift | Exempel | Resultat |
|---|---|---|---|
| CONCAT | Sätter ihop värden till text | CONCAT(N'Sara', N' ', N'Lind') | Sara Lind |
| UPPER | Versaler | UPPER(N'sara') | SARA |
| LOWER | Gemener | LOWER(N'SARA') | sara |
| TRIM | Tar bort vanliga inledande och avslutande mellanslag | TRIM(N' Sara ') | Sara |
| SUBSTRING | Hämtar en del av texten | SUBSTRING(N'Stockholm', 1, 5) | Stock |
| LEFT | Hämtar tecken från början | LEFT(N'Stockholm', 5) | Stock |
| RIGHT | Hämtar tecken från slutet | RIGHT(N'Stockholm', 4) | holm |
| REPLACE | Ersätter text | REPLACE(N'AB-123', N'-', N'') | AB123 |
| CHARINDEX | Söker efter text | CHARINDEX(N'@', N'sara@example.test') | 5 |
| LEN | Räknar tecken, förutom avslutande mellanslag | LEN(N'Sara ') | 4 |

### CONCAT och NULL

```sql
SELECT CONCAT(N'Kund ', CAST(NULL AS nvarchar(20))) AS MedConcat,
       N'Kund ' + CAST(NULL AS nvarchar(20)) AS MedPlus;
```

| MedConcat | MedPlus |
|---|---|
| Kund + avslutande mellanslag | NULL |

CONCAT behandlar NULL som tom text, medan + i den aktuella SQL Server-versionen ger NULL vid textaddition om en del är NULL.

### Sätt ihop namn från biblioteket

```sql
SELECT MemberId,
       CONCAT(FirstName, N' ', LastName) AS FullName
FROM Members;
```

SELECT behåller FirstName och LastName i grundtabellen men visar en sammanfogad kolumn.

### Rensa text

```sql
SELECT UPPER(TRIM(N' sara ')) AS RensatNamn;
```

Uttrycket längst in körs först: TRIM tar bort mellanslagen, UPPER ändrar textens bokstäver. Resultat: SARA.

### Läs ut en del av text

```text
Stockholm
123456789
^^^^^
Stock
```

```sql
SELECT SUBSTRING(N'Stockholm', 1, 5) AS Del;
```

Startpositionen är 1, inte 0 som vid Python-indexering.

Ett praktiskt exempel är att extrahera domänen från e-post:

```sql
SELECT Email,
       CASE
           WHEN CHARINDEX(N'@', Email) > 0
           THEN SUBSTRING(Email, CHARINDEX(N'@', Email) + 1, LEN(Email))
           ELSE NULL
       END AS Doman
FROM Members;
```

| Email | Doman |
|---|---|
| sara@example.test | example.test |
| ogiltig-adress | NULL |
| NULL | NULL |

CHARINDEX ger 0 om texten inte hittas och NULL om argument saknas. Detta är enkel textextraktion, inte fullständig validering av e-postadresser.

## 5. Datumfunktioner – date functions

| Funktion | Uppgift |
|---|---|
| GETDATE() | Serverns nuvarande datum och tid |
| YEAR(datum) | Årtal som heltal |
| MONTH(datum) | Månadsnummer 1–12 |
| DAY(datum) | Dag i månaden |
| DATEADD(enhet, antal, datum) | Lägg till eller dra ifrån tid |
| DATEDIFF(enhet, start, slut) | Antal passerade gränser för tidsenheten |
| DATENAME(enhet, datum) | Namn på en datumdel; språk beror på inställningar |
| EOMONTH(datum) | Månadens sista datum |

### DATEADD – nytt datum

```sql
SELECT DATEADD(day, 14, CAST('20260110' AS date)) AS Forfallodatum;
```

```text
2026-01-10  +  14 dagar  →  2026-01-24
```

Negativt antal flyttar bakåt.

### DATEDIFF – passerade gränser

```sql
SELECT DATEDIFF(day, '20260131', '20260201') AS Dagar,
       DATEDIFF(month, '20260131', '20260201') AS Manadsgranser;
```

| Dagar | Manadsgranser |
|---:|---:|
| 1 | 1 |

Från 31 januari till 1 februari har en månadsgräns passerats, även om bara en dag gått. DATEDIFF(year, Fodelsedatum, GETDATE()) räknar årsskiften och kan ge en ålder ett år för hög om födelsedagen ännu inte inträffat.

I biblioteket kan man beräkna antal passerade dygnsgränser sedan utlåning:

```sql
SELECT LoanId, LoanDate,
       DATEDIFF(day, LoanDate, GETDATE()) AS DagarSedanLan
FROM Loans
WHERE ReturnDate IS NULL;
```

GETDATE förändras med serverns klocka, varför resultatet kan skilja sig mellan körningar. DATEDIFF(day) är inte ett mått på antalet fulla 24-timmarsperioder.

### Gruppera order per kalenderperiod

```sql
SELECT YEAR(OrderDate) AS Ar,
       MONTH(OrderDate) AS Manad,
       COUNT(*) AS AntalOrder
FROM Orders
GROUP BY YEAR(OrderDate), MONTH(OrderDate)
ORDER BY Ar, Manad;
```

| Ar | Manad | AntalOrder |
|---:|---:|---:|
| 2025 | 1 | 1 |
| 2026 | 1 | 2 |
| 2026 | 2 | 1 |

Om GROUP BY endast använder MONTH slås januari 2025 och januari 2026 ihop: januari får 3 order. Både år och månad behövs för en tidsserie över flera år.

### DATEFROMPARTS – ett datum per månad

I AdventureWorks kan en riktig datumkolumn för månadens första dag vara praktisk för pandas och visualisering:

```sql
SELECT DATEFROMPARTS(YEAR(OrderDate), MONTH(OrderDate), 1) AS Manad,
       COUNT(*) AS AntalOrder,
       SUM(SubTotal) AS Forsaljning
FROM Sales.SalesOrderHeader
GROUP BY DATEFROMPARTS(YEAR(OrderDate), MONTH(OrderDate), 1)
ORDER BY Manad;
```

Här räknas order från orderhuvudet där varje rad är en order. SubTotal är ordervärdet före skatt och frakt. Resultatet innehåller en rad per månad som förekommer i tabellen.

## 6. CAST och CONVERT – ändra datatyp

CAST omvandlar ett värde till en annan datatyp i resultatet.

```sql
SELECT 2 / 3 AS Heltalsdivision,
       CAST(2 AS decimal(10,2)) / 3 * 100 AS AndelProcent;
```

| Heltalsdivision | AndelProcent |
|---:|---:|
| 0 | cirka 66,67 |

Eftersom 2 och 3 är heltal blir 2 / 3 heltalsdivision i SQL Server. Att konvertera efter divisionen fungerar inte: CAST(2 / 3 AS decimal(10,2)) blir 0,00.

```sql
SELECT CAST(CAST(2 AS decimal(10,2)) / 3 * 100
            AS decimal(5,2)) AS AndelProcent;
```

Resultat: 66,67.

CONVERT kan också omvandla datatyp och stöder stilargument, exempelvis för datumformat.

```sql
SELECT CONVERT(char(10), CAST('20260110' AS date), 23) AS DatumText;
```

Resultat: 2026-01-10 som text. För vidare datumräkning och visualisering är det ofta bättre att behålla datatypen date.

TRY_CAST ger NULL vid vanliga misslyckade konverteringar, till exempel TRY_CAST(N'abc' AS int). Detta kan användas vid datakvalitetskontroller, men NULL behöver sedan tolkas och hanteras.

## 7. Beräkna rätt andel på rätt nivå

I en tabell med fyra order, varav tre har registrerat belopp, är andelen order med känt belopp:

```sql
SELECT CAST(100.0 * COUNT(Amount) / NULLIF(COUNT(*), 0)
            AS decimal(5,2)) AS AndelMedBelopp
FROM Orders;
```

Resultat: 75,00 procent.

NULLIF förhindrar division med noll om tabellen är tom. COUNT(Amount) räknar både 1200, 650 och 0 eftersom alla tre är kända belopp.

Efter JOIN behöver vi säkerställa att täljaren och nämnaren räknar rätt entitet. En andel kunder ska räkna kunder, inte orderrader.

[Fortsätt till lektion 11 – Förstå index och undersök prestanda](11_indexes_and_performance.md)
