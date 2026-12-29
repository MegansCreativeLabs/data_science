# Lektion 07 – Läs och sammanfatta data

> **Kurs:** SQL och relationsdatabaser  
> **Underlag:** Kursportalen, inledningen till Emils videotranskription samt de två bifogade bilderna om JOIN och gruppering. Kursportalens förklaringar styr resten av innehållet eftersom den fullständiga transkriptionen av filmen inte ingick.  
> **Föreslagen placering i GitHub:** `data_science/sql/07_select_and_aggregation.md`

**Kursvideo:** [Läs och sammanfatta data – SELECT](https://www.youtube.com/watch?v=tJnGoNSAqHY)  
**Föregående lektion:** [06 – Från modell till tabeller och data](06_from_model_to_tables_and_data.md)

## 1. SELECT – R i CRUD

SELECT är SQL-kommandot vi som analytiker framför allt använder för att hämta, filtrera, kombinera och sammanfatta data.

En vanlig SELECT-fråga skapar ett resultat av de lagrade uppgifterna utan att ändra grundtabellernas rader.

I tidigare lektioner skapade vi bibliotekets tabeller med CREATE TABLE och lade in rader med INSERT. Nu använder vi SQL för att besvara frågor om datan.

```text
Databastabeller
      ↓ SQL-fråga
Valda rader och kolumner
      ↓ eventuellt grupperade
Resultattabell för vidare analys
```

## 2. Kolumnval, filtrering och sortering

Vi använder de fem medlemmarna i kursens bifogade bild. MemberId 1–5 följer lektionens medlemslista. Observera att detta är kursbildens exempeldata, inte exakt de tre egna exempelmedlemmar som skapades i vår lektion 06.

**Members**

| MemberId | FirstName | LastName | MemberTypesId |
|---:|---|---|---:|
| 1 | Anna | Andersson | 1 |
| 2 | Bengt | Bergström | 2 |
| 3 | Cecilia | Karlsson | 3 |
| 4 | David | Danielsson | 1 |
| 5 | Eva | Eriksson | 2 |

**MemberTypes**

| MemberTypesId | TypeName |
|---:|---|
| 1 | Standard |
| 2 | Premium |
| 3 | Student |

I SQL skriver vi tabell- och kolumnnamnen enligt kursens modell. För att köra exemplen i SSMS behöver du ha rätt databas vald, exempelvis Library_db, och motsvarande tabeller och data.

### 2.1 Hämta alla kolumner

```sql
SELECT *
FROM dbo.Members;
```

Asterisken betyder samtliga kolumner i källan. Därför visas även Email om kolumnen finns, även om den inte visas i vår förenklade exempelbild.

SELECT * är praktiskt när du utforskar en okänd tabell. I en analys som bara behöver namn är det tydligare att välja just namnkolumnerna.

### 2.2 Välj specifika kolumner

```sql
SELECT FirstName, LastName
FROM dbo.Members;
```

| FirstName | LastName |
|---|---|
| Anna | Andersson |
| Bengt | Bergström |
| Cecilia | Karlsson |
| David | Danielsson |
| Eva | Eriksson |

Fem rader finns fortfarande i resultatet. Vi har bara valt två kolumner.

### 2.3 Välj rader med WHERE

**Analysfråga:** Vilka medlemmar har Premium?

```sql
SELECT FirstName, LastName
FROM dbo.Members
WHERE MemberTypesId = 2
ORDER BY LastName, FirstName, MemberId;
```

```text
FROM Members      → utgångspunkt: 5 rader
WHERE ... = 2     → behåll Bengt och Eva: 2 rader
SELECT            → Visa FirstName och LastName
ORDER BY          → Sortera de två valda raderna
```

| FirstName | LastName |
|---|---|
| Bengt | Bergström |
| Eva | Eriksson |

MemberTypesId behövs för att filtrera raderna, även om kolumnen inte returneras i resultatet.

**Förklaring:** SELECT väljer i detta exempel kolumnerna och WHERE väljer raderna. Det är två olika operationer. Vi har varken tagit bort de andra medlemmarna eller ändrat tabellens struktur.

### 2.4 Alias – tillfälliga namn

```sql
SELECT
    FirstName AS Fornamn,
    LastName AS Efternamn
FROM dbo.Members;
```

| Fornamn | Efternamn |
|---|---|
| Anna | Andersson |
| Bengt | Bergström |
| Cecilia | Karlsson |
| David | Danielsson |
| Eva | Eriksson |

AS ger kolumnen en tillfällig rubrik i resultatet. Det döper inte om kolumnen permanent i databasen.

Vi kan senare använda alias som `AntalLan` eller `TotalForsaljning` för beräkningar.

---

## 3. WHERE – jämförelser och logiska villkor

WHERE utvärderar ett villkor för varje rad och behåller den när villkoret är sant.

| Operator | Betydelse | Exempel |
|---|---|---|
| = | Lika med | MemberTypesId = 2 |
| <> eller != | Inte lika med | MemberTypesId <> 2 |
| > | Större än | PublicationYear > 2000 |
| >= | Större än eller lika med | PublicationYear >= 2000 |
| < | Mindre än | PublicationYear < 2000 |
| <= | Mindre än eller lika med | PublicationYear <= 2000 |

För ett textvärde använder vi citattecken, exempelvis `WHERE FirstName = N'Anna'`. För ett heltal skriver vi normalt värdet utan citattecken.

### 3.1 AND och OR

```sql
SELECT FirstName, LastName, MemberTypesId
FROM dbo.Members
WHERE MemberTypesId = 1 OR MemberTypesId = 2;
```

| FirstName | MemberTypesId | Ingår? |
|---|---:|---|
| Anna | 1 | Ja |
| Bengt | 2 | Ja |
| Cecilia | 3 | Nej |
| David | 1 | Ja |
| Eva | 2 | Ja |

OR innebär att minst ett av villkoren behöver vara sant.

```sql
SELECT FirstName, LastName, MemberTypesId
FROM dbo.Members
WHERE MemberTypesId = 1 AND MemberTypesId = 2;
```

Detta ger noll rader. En medlem i denna modell kan inte ha båda värdena i samma kolumn samtidigt.

Däremot kan vi kombinera villkor för olika kolumner:

```sql
SELECT FirstName, LastName
FROM dbo.Members
WHERE MemberTypesId = 2 AND FirstName = N'Bengt';
```

Resultat: Bengt Bergström.

### 3.2 Parenteser och prioritet

AND har normalt högre prioritet än OR i SQL.

```sql
WHERE (MemberTypesId = 1 OR MemberTypesId = 2)
  AND LastName LIKE N'A%'
```

Ger i våra exempel Anna Andersson.

Utan parenteser:

```sql
WHERE MemberTypesId = 1
   OR MemberTypesId = 2 AND LastName LIKE N'A%'
```

Läses som:

```text
MemberTypesId = 1
OR
(MemberTypesId = 2 AND LastName börjar på A)
```

Då får vi även med David Danielsson, eftersom alla med typ 1 uppfyller vänstra villkoret. Använd parenteser när avsikten annars kan misstolkas.

### 3.3 IN

```sql
SELECT FirstName, LastName
FROM dbo.Members
WHERE MemberTypesId IN (1, 2);
```

Ger samma medlemsurval som typ 1 OR typ 2: Anna, Bengt, David och Eva.

### 3.4 BETWEEN

```sql
SELECT Title, PublicationYear
FROM dbo.Books
WHERE PublicationYear BETWEEN 1945 AND 1950;
```

BETWEEN inkluderar båda gränserna.

| PublicationYear | Matchar? |
|---:|---|
| 1944 | Nej |
| 1945 | Ja |
| 1948 | Ja |
| 1950 | Ja |
| 1951 | Nej |
| NULL | Nej – villkoret blir okänt |

**Komplettering:** För tidsstämplar som innehåller klockslag är det ofta säkrare att ange ett intervall med inkluderad start och exkluderad nästa period, exempelvis:

```sql
WHERE OrderDate >= '20260101'
  AND OrderDate < '20260201'
```

Det inkluderar hela januari oavsett klockslag under den sista dagen, förutsatt att OrderDate har en lämplig datumtyp.

### 3.5 LIKE – matcha textmönster

| Mönster | Betydelse |
|---|---|
| N'An%' | Börjar med An |
| N'%son' | Slutar med son |
| N'%ann%' | Innehåller ann |
| N'A_a' | A, exakt ett valfritt tecken, sedan a |

Procenttecknet (%) matchar noll eller fler tecken. Understrecket (_) matchar exakt ett tecken.

```sql
SELECT FirstName, LastName
FROM dbo.Members
WHERE FirstName LIKE N'An%';
```

I exempelmedlemmarna får vi Anna. Om matchningen är känslig för stora och små bokstäver beror på kollationen.

Om du verkligen behöver söka efter ett bokstavligt procenttecken eller understreck finns särskilda sätt att uttrycka det i LIKE, exempelvis `LIKE N'%[_]%'` för text som innehåller ett understreck i SQL Server.

---

## 4. NULL – saknat värde och filtrering

Kursbilden använder följande fem lån. Bara relevanta kolumner visas.

**Loans**

| LoanId | MemberId | ReturnDate |
|---:|---:|---|
| 1 | 1 | 2025-01-15 |
| 2 | 2 | NULL |
| 3 | 1 | NULL |
| 4 | 3 | 2025-03-10 |
| 5 | 2 | NULL |

I kursmodellen betyder ReturnDate = saknat värde att boken ännu inte registrerats som återlämnad.

```sql
SELECT LoanId, MemberId, ReturnDate
FROM dbo.Loans
WHERE ReturnDate IS NULL;
```

| LoanId | MemberId | ReturnDate |
|---:|---:|---|
| 2 | 2 | NULL |
| 3 | 1 | NULL |
| 5 | 2 | NULL |

Tre aktiva lån enligt modellen.

Med `WHERE ReturnDate IS NOT NULL` får vi i stället lån 1 och 4.

### 4.1 Varför fungerar inte = NULL?

SQL har en trevärd logik för villkor: sant, falskt och okänt (UNKNOWN). En vanlig jämförelse med NULL ger normalt okänt. WHERE behåller endast rader där villkoret är sant.

| Villkor | När ReturnDate är NULL |
|---|---|
| ReturnDate IS NULL | Sant |
| ReturnDate IS NOT NULL | Falskt |
| ReturnDate = NULL | Okänt |
| ReturnDate <> NULL | Okänt |

NULL betyder inte automatiskt aktivt, nej eller noll. Det är kolumnens verksamhetsregel som ger NULL en betydelse i lånesammanhanget.

---

## 5. ORDER BY och TOP

`ORDER BY` styr resultatets radordning.

| SQL | Sortering |
|---|---|
| ORDER BY LastName ASC | Stigande ordning, normalt A–Ö enligt kollationen |
| ORDER BY PublicationYear DESC | Högsta årtal först |
| ORDER BY LastName, FirstName | Efternamn först, förnamn vid lika efternamn |

ASC är standard.

**Analysfråga:** Vilka tre böcker har högst registrerat utgivningsår?

```sql
SELECT TOP (3) Title, PublicationYear
FROM dbo.Books
ORDER BY PublicationYear DESC, BookId ASC;
```

TOP begränsar resultatet till högst tre rader. ORDER BY bestämmer urvalets ordning.

Vi visar principen med en separat, illustrativ boklista:

| BookId | Title | PublicationYear |
|---:|---|---:|
| 10 | Bok A | 2024 |
| 11 | Bok B | 2025 |
| 12 | Bok C | 2025 |
| 13 | Bok D | 2023 |
| 14 | Bok E | NULL |

Resultat efter ORDER BY PublicationYear DESC, BookId ASC och TOP (3):

| Title | PublicationYear |
|---|---:|
| Bok B | 2025 |
| Bok C | 2025 |
| Bok A | 2024 |

BookId fungerar som utslagskolumn när årtalen är lika. Utan ORDER BY garanteras inte vilka rader som hamnar i TOP-resultatet. Om de senaste böckerna måste ha ett känt utgivningsår kan vi även ange `WHERE PublicationYear IS NOT NULL`.

---

## 6. INNER JOIN – koppla ihop två tabeller

Vi har själva medlemslistan i Members och medlemsnamnet för varje typ i MemberTypes.

```text
Members.MemberTypesId (FK) ───────→ MemberTypes.MemberTypesId (PK)
```

### 6.1 Hur Bengts medlemskap matchas

```text
MEMBERS                                  MEMBERTYPES
FirstName   LastName    MemberTypesId    MemberTypesId   TypeName
Bengt       Bergström          2    ──────────→ 2        Premium
```

Vi hämtar uppgifter från båda tabellerna.

```sql
SELECT
    m.FirstName,
    m.LastName,
    mt.TypeName
FROM dbo.Members AS m
INNER JOIN dbo.MemberTypes AS mt
    ON m.MemberTypesId = mt.MemberTypesId
ORDER BY m.MemberId;
```

| FirstName | LastName | TypeName |
|---|---|---|
| Anna | Andersson | Standard |
| **Bengt** | **Bergström** | **Premium** |
| Cecilia | Karlsson | Student |
| David | Danielsson | Standard |
| Eva | Eriksson | Premium |

| SQL-del | Betydelse |
|---|---|
| FROM dbo.Members AS m | Utgår från medlemmar; m är tabellalias. |
| INNER JOIN dbo.MemberTypes AS mt | Kopplar medlemstyper med aliaset mt. |
| ON m.MemberTypesId = mt.MemberTypesId | Matchar lika ID-värden. |
| mt.TypeName | Hämtar textnamnet från den matchande medlemstypen. |

MedlemsID:n har inte ändrats i grundtabellerna. Vi har bara skapat en kombinerad resultattabell.

### 6.2 Vad händer vid en till många?

Om vi istället kopplar Members till Loans:

```sql
SELECT m.MemberId, m.FirstName, l.LoanId
FROM dbo.Members AS m
INNER JOIN dbo.Loans AS l
    ON m.MemberId = l.MemberId
ORDER BY m.MemberId, l.LoanId;
```

| MemberId | FirstName | LoanId |
|---:|---|---:|
| 1 | Anna | 1 |
| 1 | Anna | 3 |
| 2 | Bengt | 2 |
| 2 | Bengt | 5 |
| 3 | Cecilia | 4 |

David och Eva saknar lån i kursens fem lånerader och visas därför inte med INNER JOIN.

Resultatets detaljnivå blir en rad per matchande lånetillfälle. Det finns fem resultatrader men tre olika medlemmar. Detta blir särskilt viktigt när vi börjar räkna.

---

## 7. Aggregeringsfunktioner (Aggregate Functions)

Aggregeringar beräknar ett sammanfattande värde från flera rader.

| Funktion | Uppgift |
|---|---|
| COUNT(*) | Räknar samtliga resultatrader |
| COUNT(kolumn) | Räknar icke-NULL-värden i kolumnen |
| COUNT(DISTINCT kolumn) | Räknar olika icke-NULL-värden |
| SUM(kolumn) | Summerar värden |
| AVG(kolumn) | Beräknar medelvärde |
| MIN(kolumn) | Returnerar minsta värde |
| MAX(kolumn) | Returnerar största värde |

SUM, AVG, MIN och MAX ignorerar normalt NULL. Om inga värden kan aggregeras returnerar dessa funktioner NULL, medan COUNT returnerar 0, i ett ogrupperat aggregat. COUNT och gruppering behandlas mer ingående nedan.

### 7.1 COUNT(*) jämfört med COUNT(ReturnDate)

```sql
SELECT
    COUNT(*) AS AntalLan,
    COUNT(ReturnDate) AS AntalAterlamnade
FROM dbo.Loans;
```

I våra fem lånerader:

| AntalLan | AntalAterlamnade |
|---:|---:|
| 5 | 2 |

```text
COUNT(*)        → 1, 2, 3, 4, 5  = 5 rader
COUNT(ReturnDate) → 1, 4          = 2 värden som inte är NULL
```

Antal aktiva lån kan också beräknas som COUNT(*) minus COUNT(ReturnDate) om NULL entydigt motsvarar ett aktivt lån i datamodellen.

### 7.2 AVG och NULL

Vi använder en separat illustrativ lista över lånetider (dagar).

| Lån | AntalDagar |
|---|---:|
| A | 5 |
| B | 10 |
| C | NULL |
| D | 15 |

| Funktion | Beräkning | Resultat |
|---|---|---:|
| COUNT(*) | 4 rader | 4 |
| COUNT(AntalDagar) | 3 kända värden | 3 |
| SUM(AntalDagar) | 5 + 10 + 15 | 30 |
| AVG(AntalDagar) | 30 / 3 | 10 |
| MIN(AntalDagar) | min(5, 10, 15) | 5 |
| MAX(AntalDagar) | max(5, 10, 15) | 15 |

NULL räknas inte som noll i medelvärdet.

**Komplettering – SQL Server:** AVG över int-värden returnerar ett heltal. Om du vill bevara en decimal i medelvärdet, konvertera värdena innan beräkningen:

```sql
SELECT AVG(CAST(PublicationYear AS decimal(10,2))) AS GenomsnittligtAr
FROM dbo.Books;
```

Här används årtal endast för att illustrera typkonverteringen; ett genomsnittligt publiceringsår behöver också vara en meningsfull analysfråga.

---

## 8. GROUP BY – från enskilda rader till grupper

**Analysfråga:** Hur många lån har varje medlem i Loans?

```sql
SELECT MemberId, COUNT(*) AS AntalLan
FROM dbo.Loans
GROUP BY MemberId
ORDER BY MemberId;
```

```text
Lån 1: MemberId 1 ─────┐
Lån 3: MemberId 1 ─────┴──→ Grupp 1 → COUNT(*) = 2

Lån 2: MemberId 2 ─────┐
Lån 5: MemberId 2 ─────┴──→ Grupp 2 → COUNT(*) = 2

Lån 4: MemberId 3 ────────→ Grupp 3 → COUNT(*) = 1
```

| MemberId | AntalLan |
|---:|---:|
| 1 | 2 |
| 2 | 2 |
| 3 | 1 |

**Detaljnivån har ändrats:**

- Före GROUP BY: en rad per lån.
- Efter GROUP BY: en rad per medlem som har minst ett lån i det valda underlaget.

Vill vi också visa medlemmarnas namn behöver vi koppla Members. Vill vi inkludera medlemmar utan lån måste vi tänka annorlunda kring JOIN – det kommer i lektion 09.

### 8.1 Vad behöver ingå i GROUP BY?

Om SELECT innehåller vanliga kolumnuttryck som inte ingår i aggregeringar ska SQL Server ha motsvarande grupperingsuttryck så att varje grupp ger ett entydigt värde.

```sql
SELECT
    m.MemberId,
    m.FirstName,
    m.LastName,
    COUNT(*) AS AntalLan
FROM dbo.Members AS m
INNER JOIN dbo.Loans AS l
    ON m.MemberId = l.MemberId
GROUP BY m.MemberId, m.FirstName, m.LastName;
```

MemberId är viktig trots att flera rader kan ha samma namn. Om vi endast grupperade på samma för- och efternamn skulle två personer med identiska namn kunna hamna i samma grupp.

---

## 9. WHERE kontra HAVING – följ varje rad

**Fråga:** Vilka medlemmar har fler än ett aktivt lån?

### Steg 1: utgångsläge och JOIN

Kursbildens fem lån har kopplats till Members via MemberId.

| LoanId | MemberId | FirstName | ReturnDate |
|---:|---:|---|---|
| 1 | 1 | Anna | 2025-01-15 |
| 2 | 2 | Bengt | NULL |
| 3 | 1 | Anna | NULL |
| 4 | 3 | Cecilia | 2025-03-10 |
| 5 | 2 | Bengt | NULL |

### Steg 2: WHERE väljer aktiva lån

```sql
WHERE l.ReturnDate IS NULL
```

| LoanId | MemberId | FirstName | ReturnDate |
|---:|---:|---|---|
| 2 | 2 | Bengt | NULL |
| 3 | 1 | Anna | NULL |
| 5 | 2 | Bengt | NULL |

Tre resultatrader återstår.

### Steg 3: GROUP BY och COUNT(*)

```sql
GROUP BY m.MemberId, m.FirstName, m.LastName
```

| MemberId | FirstName | LastName | AntalLan |
|---:|---|---|---:|
| 1 | Anna | Andersson | 1 |
| 2 | Bengt | Bergström | 2 |

Nu har vi två grupper, inte tre lånerader.

### Steg 4: HAVING väljer grupper

```sql
HAVING COUNT(*) > 1
```

| MemberId | FirstName | LastName | AntalLan |
|---:|---|---|---:|
| 2 | Bengt | Bergström | 2 |

```text
5 lån → WHERE → 3 aktiva lån → GROUP BY → 2 medlemsgrupper
                                  ↓ HAVING COUNT(*) > 1
                                  1 grupp: Bengt
```

### Hela frågan

```sql
SELECT
    m.MemberId,
    m.FirstName,
    m.LastName,
    COUNT(*) AS AntalLan
FROM dbo.Members AS m
INNER JOIN dbo.Loans AS l
    ON m.MemberId = l.MemberId
WHERE l.ReturnDate IS NULL
GROUP BY m.MemberId, m.FirstName, m.LastName
HAVING COUNT(*) > 1
ORDER BY AntalLan DESC, m.MemberId;
```

| WHERE | HAVING |
|---|---|
| Filtrerar enskilda rader före grupperingen. | Filtrerar grupper efter grupperingen. |
| Exempel: ReturnDate IS NULL. | Exempel: COUNT(*) > 1. |
| Bestämmer vilka lån som får ingå i beräkningen. | Bestämmer vilka beräknade medlemsgrupper som får visas. |

Om vi tar bort WHERE skulle Anna också få två lån räknade, eftersom även hennes återlämnade lån skulle ingå. Det är därför båda villkoren krävs för den specifika analysfrågan.

---

## 10. SQL-frågans logiska ordning

SQL-koden skrivs med SELECT först, men det betyder inte att SELECT logiskt sker först.

```text
Skrivordning                     Förenklad logisk ordning
─────────────────                ────────────────────────────
SELECT                           1. FROM / JOIN / ON
FROM                             2. WHERE
JOIN ... ON                      3. GROUP BY
WHERE                            4. HAVING
GROUP BY                         5. SELECT
HAVING                           6. DISTINCT (om det används)
ORDER BY                         7. ORDER BY
                                 8. TOP / begränsning
```

Detta är en pedagogisk ordning för att förstå fråga och resultat. SQL Servers frågeoptimerare kan välja en annan fysisk exekveringsplan så länge resultatets semantik bevaras.

Ett alias som definieras i SELECT kan användas i ORDER BY, exempelvis AntalLan. I WHERE kan ett sådant alias normalt inte användas direkt eftersom WHERE logiskt ligger före SELECT. I HAVING skriver vi i detta exempel COUNT(*) igen.

---

## 11. Uttryck och funktioner som skapar resultatkolumner

### 11.1 CONCAT – sätt ihop text

```sql
SELECT CONCAT(FirstName, N' ', LastName) AS FullstandigtNamn
FROM dbo.Members;
```

| FullstandigtNamn |
|---|
| Anna Andersson |
| Bengt Bergström |
| Cecilia Karlsson |
| David Danielsson |
| Eva Eriksson |

Namnkolumnerna har inte ändrats. CONCAT skapar ett nytt uttryck i resultatet. SQL Servers CONCAT behandlar NULL-argument som tomma strängar.

### 11.2 DATEDIFF – passerade tidsgränser

```sql
SELECT
    DATEDIFF(day, '2026-12-01T23:55:00',
                  '2026-12-02T00:05:00') AS Daggranser;
```

| Daggranser |
|---:|
| 1 |

Det har bara gått tio minuter, men en dygnsgräns har passerats. DATEDIFF med day räknar passerade dagsgränser, inte hela 24-timmarsperioder.

### 11.3 GETDATE – serverns aktuella datum och tid

```sql
SELECT
    LoanId,
    LoanDate,
    DATEDIFF(day, LoanDate, GETDATE()) AS DaggranserSedanLan
FROM dbo.Loans
WHERE ReturnDate IS NULL;
```

GETDATE returnerar serverns aktuella datum och tid. Eftersom resultatet beror på körningstidpunkten kommer antal dagar att förändras över tid.

Vill vi beräkna tid för ett redan återlämnat lån använder vi ReturnDate som slutdatum i DATEDIFF i stället.

**Komplettering:** För analyser som ska gå att upprepa vid olika tillfällen kan ett uttryckligt referensdatum vara bättre än GETDATE.

---

## 12. Kopplingen till AdventureWorks och Pandas

I din försäljningsanalys kan du använda samma grundbyggstenar för att summera orderrader.

```sql
SELECT
    SalesOrderID,
    SUM(LineTotal) AS TotaltRadbelopp,
    COUNT(*) AS AntalOrderrader
FROM Sales.SalesOrderDetail
GROUP BY SalesOrderID
ORDER BY TotaltRadbelopp DESC;
```

Kör frågan med rätt AdventureWorks-databas vald.

Före GROUP BY beskriver varje rad en orderrad. Efter GROUP BY beskriver varje rad en order och dess summerade radbelopp.

Beloppet är summan av LineTotal, inte automatiskt orderns totala debitering inklusive andra belopp som skatt och frakt.

| SQL | Närliggande Pandas-operation |
|---|---|
| SELECT kolumner | df[["kolumn1", "kolumn2"]] |
| WHERE | Boolean filtering |
| ORDER BY | sort_values |
| GROUP BY och SUM | groupby + sum |
| COUNT(*) | groupby + size |
| COUNT(kolumn) | groupby + count |
| JOIN | merge |

Detta är inte exakt samma syntax eller NULL-semantik, men tankesättet för urval och gruppering är liknande.

**Nästa lektion:** [08 – Ändra data med kontroll](08_update_and_delete.md).
