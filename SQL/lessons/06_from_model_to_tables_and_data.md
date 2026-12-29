# Lektion 06 – Från modell till tabeller och data

> **Kurs:** SQL och relationsdatabaser · Lektion 1.6  
> **Underlag:** Emils kursvideo, kursportalens förtydliganden och den bifogade bilden av bibliotekets databasschema. Kodexemplen nedan följer schemat; de illustrativa exempeluppgifterna är utvalda för att visa hur nycklar och regler fungerar.  
> **Föreslagen placering i GitHub:** `data_science/sql/06_from_model_to_tables_and_data.md`

**Kursvideo:** [Från modell till tabeller och data – Emil (ca 62 min)](https://www.youtube.com/watch?v=xMlKdQSuowg)  
**Föregående lektion:** [05 – Kom igång med SQL Server](05_getting_started_with_sql_server.md)

## 1. Från datamodell till en fungerande databas

I de tidigare lektionerna har vi lärt oss att läsa tabeller, förstå nycklar, identifiera relationer och normalisera en modell. Nu omsätter vi den kunskapen i T-SQL.

```text
Datamodell
    ↓
CREATE DATABASE     → en databas där tabeller kan lagras
    ↓
CREATE TABLE        → en tabellstruktur och dess regler
    ↓
INSERT INTO         → faktiska rader i tabellen
    ↓
SELECT              → läsa de sparade raderna
```

En tabell kan finnas, ha kolumner och främmande nycklar och ändå innehålla noll rader.

### 1.1 CRUD

CRUD står för fyra grundoperationer på data.

| Bokstav | Operation | SQL | Vad händer? |
|---|---|---|---|
| C | Create | INSERT | Skapar nya poster |
| R | Read | SELECT | Läser befintliga poster |
| U | Update | UPDATE | Ändrar befintliga poster |
| D | Delete | DELETE | Tar bort poster |

**Viktigt:** Ordet Create i CRUD betyder nya **poster**, inte att skapa själva tabellstrukturen. `CREATE TABLE` är ett kommando för att definiera strukturen som posterna ska lagras i.

I denna lektion fokuserar Emil på att skapa strukturen och lägga in data. SELECT används för att kontrollera resultatet. UPDATE och DELETE fördjupas senare.

**Komplettering:** SQL-kommandon som CREATE TABLE tillhör Data Definition Language (DDL). INSERT, UPDATE och DELETE är kommandon som manipulerar data (DML). SELECT används för datauttag och kallas ibland Data Query Language (DQL).

---

## 2. Bibliotekets datamodell – sju tabeller

Kursbilden visar följande modell. Namnen och datatyperna nedan följer bilden och kursportalens förtydliganden, i stället för att gissa från tidigare förenklade biblioteksexempel.

| Tabell | En rad representerar | Primärnyckel |
|---|---|---|
| MemberTypes | En medlemstyp | MemberTypesId |
| Members | En medlem | MemberId |
| Countries | Ett land | CountryId |
| Authors | En författare | AuthorId |
| Books | En bok enligt kursens förenklade modell | BookId |
| BooksAuthors | En koppling mellan bok och författare | (BookId, AuthorId) |
| Loans | Ett lånetillfälle | LoanId |

### 2.1 Schemat som ER-diagram

```mermaid
erDiagram
    MemberTypes ||--o{ Members : "type"
    Countries ||--o{ Authors : "country"
    Authors ||--o{ BooksAuthors : "author"
    Books ||--o{ BooksAuthors : "book"
    Books ||--o{ Loans : "book"
    Members ||--o{ Loans : "member"
    MemberTypes {
        int MemberTypesId PK
        nvarchar(20) TypeName UK
    }
    Members {
        int MemberId PK
        nvarchar(100) FirstName
        nvarchar(100) LastName
        nvarchar(200) Email UK
        int MemberTypesId FK
    }
    Countries {
        int CountryId PK
        nvarchar(50) CountryName UK
    }
    Authors {
        int AuthorId PK
        nvarchar(100) FirstName
        nvarchar(100) LastName
        int CountryId FK
    }
    Books {
        int BookId PK
        nvarchar(200) Title
        int PublicationYear
    }
    BooksAuthors {
        int BookId PK, FK
        int AuthorId PK, FK
    }
    Loans {
        int LoanId PK
        int BookId FK
        int MemberId FK
        date LoanDate
        date ReturnDate
    }
```

Diagrammets relationer och kolumnnamn återger kursbilden. Längderna framgår också i SQL-koden. Mermaid använder markeringen UK för unik nyckel; kursbilden använder UQ. Email, PublicationYear och ReturnDate får innehålla NULL i kursmodellen. Diagrammets här använda 0..N på många-sidan innebär att den visade SQL-strukturen inte kräver att varje förälder redan har beroende rader.

Textversion när Mermaid inte renderas:

```text
MemberTypes (1) ── (N) Members
Members     (1) ── (N) Loans
Books       (1) ── (N) Loans

Countries   (1) ── (N) Authors
Authors     (1) ── (N) BooksAuthors
Books       (1) ── (N) BooksAuthors
```

Mer konkret:

| Främmande nyckel | Refererar till |
|---|---|
| Members.MemberTypesId | MemberTypes.MemberTypesId |
| Authors.CountryId | Countries.CountryId |
| BooksAuthors.BookId | Books.BookId |
| BooksAuthors.AuthorId | Authors.AuthorId |
| Loans.BookId | Books.BookId |
| Loans.MemberId | Members.MemberId |

### 2.2 En viktig förenkling i kursmodellen

I ett verkligt bibliotek kan samma boktitel finnas i flera fysiska exemplar. Kursens modell har ingen separat tabell BookCopies. Ett BookId motsvarar därför en bokpost enligt modellen, och samma BookId kan förekomma i flera lån.

För ett system där vi behöver kontrollera varje fysiskt exemplar hade en mer detaljerad modell kunnat använda en separat exemplartabell.

Kursmodellen är framför allt till för att lära oss hur relationer, constraints och SQL fungerar.

---

## 3. Skapa och välja databas

Öppna ett frågefönster i SSMS anslutet till kursens SQL Server.

För en helt ny övningsdatabas:

```sql
CREATE DATABASE Library_db;
GO

USE Library_db;
GO

SELECT DB_NAME() AS AktuellDatabas;
```

Förväntat resultat:

| AktuellDatabas |
|---|
| Library_db |

| Kod | Betydelse |
|---|---|
| CREATE DATABASE | Skapar den namngivna databasen. |
| USE Library_db | Väljer databasen för kommande kommandon i sessionen. |
| GO | Batchseparator som SSMS och andra kompatibla verktyg hanterar; inte ett T-SQL-kommando som skickas till servern. |
| DB_NAME() | Gör det möjligt att kontrollera att rätt databas används. |

**Viktigt:** CREATE DATABASE ska inte köras om Library_db redan finns. Välj i stället den befintliga databasen med USE och kontrollera vilka tabeller som redan skapats. Exemplen för att skapa tabeller och sätta in data är avsedda för en ny övningsdatabas.

Skapa aldrig kursens testtabeller av misstag i AdventureWorks2025 eller master.

---

## 4. Varför måste tabeller skapas i rätt ordning?

Om en tabell innehåller en främmande nyckel måste den refererade tabellen finnas innan vi kan definiera den referensen direkt i CREATE TABLE.

```text
MemberTypes → Members ──┐
                         ├──→ Loans
Books ───────────────────┘

Countries → Authors ─────┐
                         ├──→ BooksAuthors
Books ───────────────────┘
```

| Tabell | Beroende av |
|---|---|
| MemberTypes | Ingen annan tabell |
| Countries | Ingen annan tabell |
| Books | Ingen annan tabell |
| Members | MemberTypes |
| Authors | Countries |
| BooksAuthors | Books och Authors |
| Loans | Books och Members |

En möjlig skapandeordning är således:

```text
MemberTypes → Countries → Members → Authors → Books → BooksAuthors → Loans
```

Det finns andra giltiga ordningar. Exempelvis kan Books skapas först eftersom den inte refererar till någon annan tabell.

**Komplettering:** I mer avancerade skript kan man skapa tabellerna först och lägga till främmande nycklar senare med ALTER TABLE. Här definierar vi dem direkt och följer beroendena.

---

## 5. Första tabellen – MemberTypes

Tabellen beskriver vilka medlemstyper som finns.

```sql
CREATE TABLE dbo.MemberTypes (
    MemberTypesId int IDENTITY(1,1) PRIMARY KEY,
    TypeName nvarchar(20) NOT NULL UNIQUE
);
```

### 5.1 Läs koden rad för rad

| SQL | Uppgift |
|---|---|
| CREATE TABLE dbo.MemberTypes | Skapar en tabell i schemat dbo. |
| (...) | Innehåller kolumndefinitioner och regler. |
| MemberTypesId int | En kolumn med heltalsvärden. |
| IDENTITY(1,1) | Genererar ID:n, start 1 och steg 1. |
| PRIMARY KEY | Säkerställer att nyckelvärdet identifierar raden unikt och inte är NULL. |
| TypeName nvarchar(20) | Unicode-text med angiven maxlängd i UTF-16-kodenheter. |
| NOT NULL | Typnamnet får inte saknas som NULL. |
| UNIQUE | Samma typnamn får inte registreras två gånger enligt kollationens jämförelseregler. |

När tabellen har skapats finns dess struktur men ännu inga poster.

```sql
SELECT *
FROM dbo.MemberTypes;
```

| MemberTypesId | TypeName |
|---|---|
| *(inga rader)* | |

**Förklaring:** Tabellen är inte fel eller trasig bara för att SELECT inte returnerar några rader. Kolumnerna har skapats, men vi har inte lagt in data ännu.

### 5.2 Lägg in tre medlemstyper med INSERT

```sql
INSERT INTO dbo.MemberTypes (TypeName)
VALUES
    (N'Standard'),
    (N'Premium'),
    (N'Student');
```

```text
INSERT INTO dbo.MemberTypes (TypeName)
                                   ↑
                           målets kolumn

VALUES (N'Standard'), (N'Premium'), (N'Student')
        └── rad 1 ──┘  └── rad 2 ─┘ └── rad 3 ─┘
```

MemberTypesId anges inte eftersom den genereras av IDENTITY. Varje parentes efter VALUES är en ny rad.

- Textliteraler anges med enkla citattecken.
- Prefixet N markerar en Unicode-sträng i T-SQL.
- Kommatecken mellan parenteserna skiljer posterna åt.

Efter en körning i den nya, tomma tabellen får vi illustrativt följande resultat när vi hämtar raderna:

```sql
SELECT MemberTypesId, TypeName
FROM dbo.MemberTypes
ORDER BY MemberTypesId;
```

| MemberTypesId | TypeName |
|---:|---|
| 1 | Standard |
| 2 | Premium |
| 3 | Student |

**Viktigt:** Resultatet förutsätter en ny IDENTITY-sekvens och att inga tidigare försök påverkat ID-numreringen. En befintlig databas kan ha andra ID-värden.

### 5.3 IDENTITY är inte antalet rader

Om en rad raderas eller en lagring misslyckas kan det finnas luckor i sekvensen.

| MemberTypesId | TypeName |
|---:|---|
| 1 | Standard |
| 3 | Student |
| 5 | Företag |

Högsta ID är 5, men tabellen innehåller bara tre rader. Använd COUNT(*) när du faktiskt vill räkna poster.

IDENTITY och PRIMARY KEY gör olika saker. IDENTITY genererar värden. PRIMARY KEY upprätthåller radidentifieringens unikhet.

---

## 6. Skapa resten av strukturen

Följande sex CREATE TABLE-satser kompletterar MemberTypes. Kör dem bara om motsvarande tabeller saknas i den nya övningsdatabasen.

### 6.1 Countries

```sql
CREATE TABLE dbo.Countries (
    CountryId int IDENTITY(1,1) PRIMARY KEY,
    CountryName nvarchar(50) NOT NULL UNIQUE
);
```

CountryName har en unikhetsregel eftersom ett land enligt den förenklade modellen bara ska registreras en gång under samma namn.

### 6.2 Members

```sql
CREATE TABLE dbo.Members (
    MemberId int IDENTITY(1,1) PRIMARY KEY,
    FirstName nvarchar(100) NOT NULL,
    LastName nvarchar(100) NOT NULL,
    Email nvarchar(200) NULL UNIQUE,
    MemberTypesId int NOT NULL,
    FOREIGN KEY (MemberTypesId)
        REFERENCES dbo.MemberTypes (MemberTypesId)
);
```

Varje rad i Members måste tillhöra en medlemstyp.

```text
MemberTypes.MemberTypesId (PK)
                   ▲
                   │ FOREIGN KEY
                   │
Members.MemberTypesId (FK)
```

- `FOREIGN KEY (MemberTypesId)` definierar den refererande kolumnen i Members.
- `REFERENCES dbo.MemberTypes (MemberTypesId)` anger referensmålet.
- NOT NULL på FK betyder att medlemstypen måste anges.
- Kolumnen är int för att passa den refererade nyckeln.
- FK-kolumnen får inte egen IDENTITY-inställning, eftersom vi måste kunna välja en **befintlig medlemstyp**.

**Förtydligande:** FirstName och LastName har valts för att underlätta sökning och sortering. Ett fullständigt namn är inte automatiskt ett brott mot 1NF.

**Komplettering – SQL Server och NULL + UNIQUE:** Kursmodellen anger Email som både nullable och UNIQUE. I SQL Server tillåter en enkel UNIQUE-constraint på en kolumn normalt endast en NULL-rad. Om flera medlemmar ska kunna sakna e-post och övriga e-postadresser fortfarande måste vara unika kan man i en alternativ design använda ett filtrerat unikt index. Då måste kolumnens vanliga UNIQUE-constraint utelämnas eller hanteras vid en medveten schemaändring.

### 6.3 Authors

```sql
CREATE TABLE dbo.Authors (
    AuthorId int IDENTITY(1,1) PRIMARY KEY,
    FirstName nvarchar(100) NOT NULL,
    LastName nvarchar(100) NOT NULL,
    CountryId int NOT NULL,
    FOREIGN KEY (CountryId)
        REFERENCES dbo.Countries (CountryId)
);
```

Varje författare hänvisar i kursmodellen till exakt ett land. En landrad kan däremot finnas innan vi registrerar en författare från landet.

### 6.4 Books

```sql
CREATE TABLE dbo.Books (
    BookId int IDENTITY(1,1) PRIMARY KEY,
    Title nvarchar(200) NOT NULL,
    PublicationYear int NULL
);
```

En bok behöver en titel, men utgivningsåret kan saknas. I kursbilden och kursunderlaget används nvarchar(200) för titlar trots att ett större textfält nämns i videon.

**Förklaring:** Ett årtal är inte ett fullständigt datum. Därför räcker int när vi bara registrerar året. Datatypen förhindrar dock inte orimliga årtal i sig.

### 6.5 BooksAuthors – kopplingstabell

```sql
CREATE TABLE dbo.BooksAuthors (
    BookId int NOT NULL,
    AuthorId int NOT NULL,
    PRIMARY KEY (BookId, AuthorId),
    FOREIGN KEY (BookId)
        REFERENCES dbo.Books (BookId)
        ON DELETE CASCADE,
    FOREIGN KEY (AuthorId)
        REFERENCES dbo.Authors (AuthorId)
        ON DELETE CASCADE
);
```

```text
Books (1) ────── (N) BooksAuthors (N) ────── (1) Authors
BookId (PK)          BookId (PK, FK)            AuthorId (PK)
Title                AuthorId (PK, FK)          FirstName
                                                LastName
```

Det finns **en** primärnyckel bestående av två kolumner, inte två separata primärnycklar.

Det finns också två främmande nycklar, en till Books och en till Authors.

| BookId | AuthorId | Kombination |
|---:|---:|---|
| 1 | 1 | (1, 1) |
| 2 | 1 | (2, 1) |
| 3 | 2 | (3, 2) |
| 3 | 3 | (3, 3) |

Bok 3 kan ha två olika författare. Författare 1 kan ha två olika böcker. Kombinationen (1, 1) får däremot inte registreras två gånger.

ON DELETE CASCADE beskrivs närmare i avsnitt 9. Här har båda reglerna från filmens senare kod inkluderats.

### 6.6 Loans

```sql
CREATE TABLE dbo.Loans (
    LoanId int IDENTITY(1,1) PRIMARY KEY,
    BookId int NOT NULL,
    MemberId int NOT NULL,
    LoanDate date NOT NULL,
    ReturnDate date NULL,
    FOREIGN KEY (BookId)
        REFERENCES dbo.Books (BookId),
    FOREIGN KEY (MemberId)
        REFERENCES dbo.Members (MemberId)
);
```

| Kolumn | Varför? |
|---|---|
| LoanId | Identifierar just detta lånetillfälle. |
| BookId | Kopplar lånet till en bok. |
| MemberId | Kopplar lånet till medlemmen. |
| LoanDate | Lånets startdatum; obligatoriskt. |
| ReturnDate | Återlämningsdatum; saknas om lånet ännu inte återlämnats. |

Lån behöver ett eget LoanId eftersom samma medlem kan låna samma bok flera gånger vid olika tillfällen. Kombinationen (BookId, MemberId) ska inte i sig förhindra ett nytt lån.

**Komplettering:** En verklig lånemodell kan behöva ytterligare regler, exempelvis ett CHECK-villkor för att återlämningsdatum inte får föregå lånedatum, och en separat modell för fysiska exemplar. Dessa ingår inte i kursens ursprungliga tabellbild.

---

## 7. INSERT – lägg in värden i rätt ordning

Precis som tabellerna har beroenden, har de lagrade raderna beroenden.

Innan vi registrerar en medlem behöver den medlemstyp som personen hör till redan finnas. Innan vi registrerar ett lån behöver både boken och medlemmen redan finnas.

Exemplen nedan förutsätter en ny Library_db och att MemberTypes från avsnitt 5 lagts in en gång. Övriga värden utgör pedagogiska exempel, inte en fullständig kopia av alla rader som visas i videon.

### 7.1 Countries

```sql
INSERT INTO dbo.Countries (CountryName)
VALUES
    (N'Sverige'),
    (N'Storbritannien'),
    (N'Japan');

SELECT CountryId, CountryName
FROM dbo.Countries
ORDER BY CountryId;
```

Illustrativt resultat i den nya databasen:

| CountryId | CountryName |
|---:|---|
| 1 | Sverige |
| 2 | Storbritannien |
| 3 | Japan |

### 7.2 Members

```sql
INSERT INTO dbo.Members (
    FirstName,
    LastName,
    Email,
    MemberTypesId
)
VALUES
    (N'Anna', N'Andersson', N'anna@example.com', 1),
    (N'Bengt', N'Bergström', N'bengt@example.com', 2),
    (N'Cecilia', N'Karlsson', NULL, 3);
```

Här förutsätter vi att medlemstyp 1 är Standard, 2 är Premium och 3 är Student. Kontrollera typerna först om du inte arbetar med de nya exempelraderna.

```text
INSERT INTO Members (
   FirstName, LastName, Email, MemberTypesId
      │         │        │          │
VALUES(N'Anna', N'Andersson', N'anna@example.com', 1)
      │         │        │          │
      ▼         ▼        ▼          ▼
    Anna    Andersson   adress      1
                                   │
                                   └──→ MemberTypesId 1 = Standard
```

Kolumnlistans ordning avgör var varje värde hamnar. Skriv därför gärna ut kolumnnamnen explicit.

```sql
SELECT *
FROM dbo.Members
ORDER BY MemberId;
```

| MemberId | FirstName | LastName | Email | MemberTypesId |
|---:|---|---|---|---:|
| 1 | Anna | Andersson | anna@example.com | 1 |
| 2 | Bengt | Bergström | bengt@example.com | 2 |
| 3 | Cecilia | Karlsson | NULL | 3 |

NULL skrivs utan citattecken när det ska vara ett saknat värde. Heltalsvärden skrivs utan citattecken.

### 7.3 Authors och Books

När Countries har fyllts med exempelrader kan vi registrera författare. Följande namn är fiktiva för att renodla databasexemplet.

```sql
INSERT INTO dbo.Authors (FirstName, LastName, CountryId)
VALUES
    (N'Linnea', N'Lind', 1),
    (N'Morgan', N'North', 2),
    (N'Aki', N'Mori', 3);

INSERT INTO dbo.Books (Title, PublicationYear)
VALUES
    (N'Vägen till havet', 2023),
    (N'Skogens hemlighet', 2024),
    (N'Kartornas värld', NULL);
```

Illustrativa bokrader:

| BookId | Title | PublicationYear |
|---:|---|---:|
| 1 | Vägen till havet | 2023 |
| 2 | Skogens hemlighet | 2024 |
| 3 | Kartornas värld | NULL |

### 7.4 BooksAuthors

När Books och Authors innehåller rätt ID-värden registrerar vi kopplingarna.

```sql
INSERT INTO dbo.BooksAuthors (BookId, AuthorId)
VALUES
    (1, 1),
    (2, 1),
    (3, 2),
    (3, 3);
```

```text
BOOKS              BOOKSAUTHORS           AUTHORS

1 Vägen till havet  ── (1, 1) ────────── 1 Linnea Lind
2 Skogens hemlighet ── (2, 1) ────────── 1 Linnea Lind

3 Kartornas värld   ── (3, 2) ────────── 2 Morgan North
                    └─ (3, 3) ────────── 3 Aki Mori
```

I en ny databas får vi tre böcker, tre författare och fyra kopplingsrader. Fyra kopplingsrader betyder inte att det finns fyra böcker.

### 7.5 Loans

```sql
INSERT INTO dbo.Loans (
    BookId, MemberId, LoanDate, ReturnDate
)
VALUES
    (1, 1, '2026-11-30', '2026-12-10'),
    (3, 2, '2026-12-03', NULL),
    (2, 2, '2026-12-05', NULL),
    (1, 1, '2026-12-15', NULL);
```

| LoanId | BookId | MemberId | LoanDate | ReturnDate |
|---:|---:|---:|---|---|
| 1 | 1 | 1 | 2026-11-30 | 2026-12-10 |
| 2 | 3 | 2 | 2026-12-03 | NULL |
| 3 | 2 | 2 | 2026-12-05 | NULL |
| 4 | 1 | 1 | 2026-12-15 | NULL |

Lån 1 och 4 har samma bok och medlem, men är olika lånetillfällen. LoanId ger varje händelse en egen identitet.

### 7.6 När INSERT misslyckas

| Försök | Regel som kan stoppa det |
|---|---|
| Lägg in samma TypeName som redan finns. | UNIQUE |
| Lägg in en medlem med MemberTypesId 99 som inte finns. | FOREIGN KEY |
| Lägg in ett lån utan MemberId. | NOT NULL och FK-regler |
| Lägg in (BookId 1, AuthorId 1) en gång till. | Sammansatt PRIMARY KEY |
| Lägg in ett värde som överskrider tillåten datatypsgräns. | Datatyp/längdregler |

Att en främmande nyckel är definierad innebär inte att SQL Server automatiskt skapar den saknade refererade medlemstypen.

INSERT lägger till nya rader. Den uppdaterar inte automatiskt tidigare rader. Om du kör samma sats flera gånger kan du få nya poster eller en unikhetskonflikt.

---

## 8. Läs och kontrollera sparade data

```sql
SELECT *
FROM dbo.Loans;
```

Asterisken betyder samtliga kolumner. I inlärningsfasen är detta användbart för att upptäcka hur en tabell är uppbyggd. I återkommande analyser är det ofta bättre att välja endast de kolumner du faktiskt behöver.

### 8.1 Räkna rader

```sql
SELECT COUNT(*) AS AntalMedlemmar
FROM dbo.Members;

SELECT COUNT(*) AS AntalBocker
FROM dbo.Books;

SELECT COUNT(*) AS AntalBokForfattarKopplingar
FROM dbo.BooksAuthors;

SELECT COUNT(*) AS AntalLan
FROM dbo.Loans;
```

Om du kör exakt de illustrativa exempelraderna från denna fil en gång i en tom databas:

| Resultat | Antal |
|---|---:|
| AntalMedlemmar | 3 |
| AntalBocker | 3 |
| AntalBokForfattarKopplingar | 4 |
| AntalLan | 4 |

Detta skiljer sig från Emils fullständiga exempel i videon, som innehåller andra mängder exempeldata. Det är avsiktligt för att varje rad här ska vara lätt att följa.

### 8.2 En första koppling från lån till medlem och bok

**Komplettering:** En JOIN gör att resultatet kan innehålla uppgifter från flera av de tabeller vi har skapat.

```sql
SELECT
    l.LoanId,
    m.FirstName,
    m.LastName,
    b.Title,
    l.LoanDate,
    l.ReturnDate
FROM dbo.Loans AS l
INNER JOIN dbo.Members AS m
    ON l.MemberId = m.MemberId
INNER JOIN dbo.Books AS b
    ON l.BookId = b.BookId
ORDER BY l.LoanId;
```

| LoanId | FirstName | LastName | Title | LoanDate | ReturnDate |
|---:|---|---|---|---|---|
| 1 | Anna | Andersson | Vägen till havet | 2026-11-30 | 2026-12-10 |
| 2 | Bengt | Bergström | Kartornas värld | 2026-12-03 | NULL |
| 3 | Bengt | Bergström | Skogens hemlighet | 2026-12-05 | NULL |
| 4 | Anna | Andersson | Vägen till havet | 2026-12-15 | NULL |

Vi börjar i Loans och följer FK-värdena till Members och Books. Eftersom varje lånerad refererar till exakt en medlem och en bok i modellen ger detta en rad per lånetillfälle, förutsatt att referensreglerna är upprätthållna.

### 8.3 COUNT(*) och COUNT(ReturnDate)

```sql
SELECT
    COUNT(*) AS AntalLan,
    COUNT(ReturnDate) AS AntalMedReturdatum
FROM dbo.Loans;
```

| AntalLan | AntalMedReturdatum |
|---:|---:|
| 4 | 1 |

COUNT(*) räknar rader. COUNT(ReturnDate) räknar enbart rader där den kolumnen inte är NULL.

Detta är en första koppling mellan SQL och datakvalitet. Resultatet visar hur viktigt det är att förstå vad saknade värden betyder.

---

## 9. Raderingsregler – ON DELETE CASCADE

När en främmande nyckel definieras kan vi även ange vad som ska hända om den refererade raden senare tas bort.

```sql
FOREIGN KEY (AuthorId)
    REFERENCES dbo.Authors (AuthorId)
    ON DELETE CASCADE
```

Regeln ändrar inget när tabellen skapas. Den anger vad som ska hända vid en senare lyckad radering av den refererade raden.

Anta att BooksAuthors innehåller:

| BookId | AuthorId |
|---:|---:|
| 1 | 1 |
| 2 | 1 |
| 3 | 2 |
| 3 | 3 |

Om författare 1 tas bort ur Authors, med den här aktiva kaskadregeln, tas kopplingarna till författare 1 bort.

| Före | Efter |
|---|---|
| (1, 1) | Borttagen |
| (2, 1) | Borttagen |
| (3, 2) | Kvar |
| (3, 3) | Kvar |

```text
Authors.AuthorId = 1 (raderas)
         │
         └── ON DELETE CASCADE
                ├── BooksAuthors (1, 1) tas bort
                └── BooksAuthors (2, 1) tas bort

Books.BookId 1 och 2 finns kvar.
```

Kaskaden går från den refererade tabellen till de beroende raderna. Att en kopplingsrad tas bort innebär inte i sig att boken på andra sidan tas bort.

I filmens BooksAuthors-tabell anges även ON DELETE CASCADE för BookId. Då kan en lyckad radering av en bok ta bort kopplingsraderna för den boken.

**Viktigt:** Books kan också vara refererad från Loans, där kursmodellen inte anger kaskadradering. Om en bok har lån kan den senare raderingen därför stoppas av den främmande nyckeln. En kaskadregel gör inte att alla andra constraints automatiskt ignoreras.

### 9.1 NO ACTION kontra CASCADE

| Regel | Vid försök att radera en refererad rad |
|---|---|
| NO ACTION (normalt standardval) | Databasen avvisar raderingen om en kontrollerad FK annars skulle hänvisa fel. |
| CASCADE | Databasen raderar även berörda beroende rader, om operationen tillåts av övriga regler. |

Valet behöver stämma med verksamhetens behov. Om vi vill kunna bevara historiska lån är det ofta olämpligt att radera dem automatiskt när en medlem eller bok tas bort.

---

## 10. Vanliga misstag

| Missuppfattning | Korrekt förståelse |
|---|---|
| CREATE TABLE skapar data. | Det skapar strukturen. INSERT lägger därefter till poster. |
| CREATE i CRUD betyder CREATE TABLE. | CRUD handlar om poster; C motsvaras av INSERT. |
| IDENTITY betyder att hela raden är unik. | IDENTITY genererar ett ID. PK och andra constraints upprätthåller unikhet. |
| NOT NULL betyder att ett textfält alltid har ett riktigt namn. | Tom text kan fortfarande vara tillåten. |
| En FK skapar automatiskt den refererade raden. | Den kontrollerar att den refererade nyckeln är giltig. |
| Två kolumner i en sammansatt PK är två primärnycklar. | Det är en primärnyckel som består av två kolumner. |
| INSERT ersätter befintlig data. | Det lägger till rader. |
| Om jag stänger frågefönstret tas databasen bort. | Databasen hanteras av servern och finns kvar efter slutförda ändringar. |
| ON DELETE CASCADE raderar båda tabellernas entiteter automatiskt. | Den raderar berörda beroende rader enligt den definierade relationen. |

**Nästa ämne enligt videon:** Read-delen av CRUD – SELECT och datauttag.
