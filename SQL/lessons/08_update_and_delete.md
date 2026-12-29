# Lektion 08 – Ändra data med kontroll

> **Kurs:** SQL och relationsdatabaser  
> **Underlag:** Emils kursvideo, kursportalens förtydliganden och de bifogade bilderna om UPDATE och soft delete. Varje scenario använder kursens illustrativa utgångsdata, så resultaten behöver inte motsvara en tidigare körd ändring.  
> **Föreslagen placering i GitHub:** `data_science/sql/08_update_and_delete.md`

**Kursvideo:** [Ändra data med kontroll – UPDATE och DELETE (ca 26 min)](https://www.youtube.com/watch?v=vigDBCcdl8Q)  
**Föregående lektion:** [07 – Läs och sammanfatta data](07_select_and_aggregation.md)

## 1. U och D i CRUD

Vi har tidigare tittat på INSERT för att skapa poster och SELECT för att läsa data. Nu tittar vi på operationerna som förändrar befintliga uppgifter.

| Kommando | Uppgift | Påverkar lagrade data? |
|---|---|---|
| SELECT | Läsa data | Nej, vanlig SELECT |
| INSERT | Skapa nya rader | Ja |
| UPDATE | Ändra värden i befintliga rader | Ja |
| DELETE | Ta bort hela rader | Ja |

När vi arbetar som analytiker använder vi främst SELECT. Om vi arbetar med datarensning eller en tillämpning där uppgifter ska uppdateras behöver vi förstå vilka rader en ändring påverkar.

**Viktigt:** Exemplen är avsedda för en separat övningsdatabas, inte produktionsdatabaser eller din ursprungliga AdventureWorks2025. De är inte kommandon som ska köras i följd på verkliga data.

---

## 2. UPDATE – ändra värdet i en befintlig rad

Kursbildens Members före uppdateringen:

| MemberId (PK) | FirstName | MemberTypesId (FK) |
|---:|---|---:|
| 1 | Anna | **1** |
| 2 | Bengt | 2 |
| 3 | Cecilia | 3 |
| 4 | David | 1 |
| 5 | Eva | 2 |

Medlemstyp 1 är Standard och 2 är Premium.

Anna ska byta medlemstyp från Standard till Premium. Hennes MemberId ska inte ändras.

```sql
UPDATE dbo.Members
SET MemberTypesId = 2
WHERE MemberId = 1;
```

| Kod | Betydelse |
|---|---|
| UPDATE dbo.Members | Vilken tabell ska ändras? |
| SET MemberTypesId = 2 | Vilken kolumn får vilket nytt värde? |
| WHERE MemberId = 1 | Vilka rader ska få ändringen? |

```text
Före:
MemberId 1   Anna   MemberTypesId 1
                                   │
                                   ▼ SET MemberTypesId = 2
Efter:
MemberId 1   Anna   MemberTypesId 2
```

Efter uppdateringen:

| MemberId | FirstName | MemberTypesId |
|---:|---|---:|
| 1 | Anna | **2** |
| 2 | Bengt | 2 |
| 3 | Cecilia | 3 |
| 4 | David | 1 |
| 5 | Eva | 2 |

Vi har fortfarande fem medlemmar. En befintlig cell i en befintlig medlemsrad ändrades.

### 2.1 Primärnyckeln och främmande nyckeln har olika funktioner

Här används primärnyckeln MemberId för att identifiera raden.

MemberTypesId är en främmande nyckel som byter referens från medlemstyp 1 till medlemstyp 2.

Om medlemstyp 2 inte fanns i MemberTypes skulle den aktiva FK-regeln kunna stoppa uppdateringen.

```text
Före   Members.Anna.MemberTypesId = 1 → MemberTypes.Standard
Efter  Members.Anna.MemberTypesId = 2 → MemberTypes.Premium
```

Vi har inte uppdaterat själva medlemstypstabellen. Vi har ändrat vilken befintlig typ Annas medlemsrad refererar till.

---

## 3. Kontrollera rader före och efter en ändring

Emil använder en enkel arbetsmetod:

```text
SELECT med rätt WHERE
        ↓
Granska vilka rader som matchar
        ↓
UPDATE / DELETE med samma WHERE
        ↓
Kontrollera resultatet med SELECT igen
```

### 3.1 SELECT före ändringen

```sql
SELECT MemberId, FirstName, MemberTypesId
FROM dbo.Members
WHERE MemberId = 1;
```

| MemberId | FirstName | MemberTypesId |
|---:|---|---:|
| 1 | Anna | 1 |

Kontrollen visar att MemberId 1 i denna exempeldatabas faktiskt är Anna och att hon för närvarande har Standard.

### 3.2 Uppdateringen

```sql
UPDATE dbo.Members
SET MemberTypesId = 2
WHERE MemberId = 1;
```

Om rätt rad finns, den nya typen finns och inga andra regler blockerar ändringen påverkas en målrad.

### 3.3 SELECT efter ändringen

```sql
SELECT MemberId, FirstName, MemberTypesId
FROM dbo.Members
WHERE MemberId = 1;
```

| MemberId | FirstName | MemberTypesId |
|---:|---|---:|
| 1 | Anna | 2 |

En tidigare SELECT-filtrering begränsar inte kommande UPDATE automatiskt. WHERE måste finnas i själva ändringskommandot.

**Komplettering:** I ett system med samtidiga användare kan data ändras mellan en SELECT och en efterföljande UPDATE. Vid känsliga ändringar kan transaktioner, lämpliga låsstrategier eller ett villkor på det förväntade ursprungsvärdet behövas.

---

## 4. WHERE avgör ändringens omfattning

| WHERE-villkor | Möjligt antal matchningar |
|---|---|
| MemberId = 1 | Högst en, eftersom MemberId är unik PK |
| MemberTypesId = 2 | Noll, en eller flera |
| FirstName = N'Anna' | Noll, en eller flera |
| Inget WHERE | Alla rader väljs för en enkel UPDATE eller DELETE |

Ett namn kan vara ett bra sökvillkor, men namn är inte automatiskt unika identifierare.

### 4.1 Vad skulle hända utan WHERE?

Följande är ett **icke-körbart varningsexempel**:

```sql
-- FARLIGT OM DET INTE ÄR AVSIKTLIGT:
-- UPDATE dbo.Members
-- SET MemberTypesId = 2;
```

Medlemslistan skulle i vårt exempel försöka bli:

| MemberId | FirstName | Typ före | Typ efter |
|---:|---|---:|---:|
| 1 | Anna | 1 | 2 |
| 2 | Bengt | 2 | 2 |
| 3 | Cecilia | 3 | 2 |
| 4 | David | 1 | 2 |
| 5 | Eva | 2 | 2 |

Den ursprungliga informationen om vilka medlemmar som var Standard eller Student går inte att härleda enbart från den nya tabellen. UPDATE är därför också potentiellt destruktivt.

### 4.2 Begränsa bytet till rätt ursprungsvärde

**Komplettering:** Om Anna måste vara Standard när bytet sker kan vi uttrycka båda kraven.

```sql
UPDATE dbo.Members
SET MemberTypesId = 2
WHERE MemberId = 1
  AND MemberTypesId = 1;
```

Om raden saknas eller om hennes medlemstyp redan förändrats påverkas noll rader. Vid en applikationsändring kan detta vara en signal att granska situationen i stället för att skriva över uppgifter.

### 4.3 Registrera en återlämning

Lån 2 i kursbilden har ReturnDate = NULL.

```sql
SELECT LoanId, ReturnDate
FROM dbo.Loans
WHERE LoanId = 2;

UPDATE dbo.Loans
SET ReturnDate = CAST(GETDATE() AS date)
WHERE LoanId = 2
  AND ReturnDate IS NULL;
```

GETDATE() ger serverns aktuella tid. CAST till date gör datumtypen explicit.

AND ReturnDate IS NULL begränsar ändringen till ett lån som ännu inte har ett registrerat återlämningsdatum. Detta är en extra skyddsregel jämfört med filmens enklare exempel.

---

## 5. UPDATE av flera kolumner

I videon illustreras en ändring av en boks titel och utgivningsår i samma sats.

```sql
UPDATE dbo.Books
SET Title = N'Pippi Långstrump – specialutgåva',
    PublicationYear = 1946
WHERE BookId = 1;
```

Exempelvärdena är en demonstration av SQL-kommandot, inte en verifiering av den verkliga bokens utgivningsår.

```text
SET Title = ...
    PublicationYear = ...
        ↓
Två kolumner i samma bokrad
```

Tilldelningarna separeras med kommatecken. WHERE står efter SET-listan och används för båda ändringarna.

Ett meddelande om en påverkad rad betyder att en rad har träffats av kommandot. Det säger inte hur många kolumner som tilldelats värden eller att varje tilldelat värde skiljer sig från det gamla.

---

## 6. DELETE – ta bort en rad

DELETE tar bort hela den eller de rader som matchar WHERE, om databasens regler tillåter ändringen.

**Analys-/verksamhetsscenario:** Norska skogen har BookId 6 i kursens boklista. Anta att den ska tas bort.

```sql
-- Förhandskontroll i övningsdatabasen:
SELECT BookId, Title
FROM dbo.Books
WHERE BookId = 6;
```

| BookId | Title |
|---:|---|
| 6 | Norska skogen |

Följande är syntaxen som beskrivs i kursen. Den får endast köras som medveten övning, efter kontroll av data och relationer.

```sql
DELETE FROM dbo.Books
WHERE BookId = 6;
```

Om operationen lyckas finns inte längre BookId 6 i Books. Tabellens definition, övriga bokrader och kolumner finns fortfarande kvar.

```text
FÖRE: BookId 1, 2, 3, 4, 5, 6      → 6 rader
DELETE WHERE BookId = 6
EFTER: BookId 1, 2, 3, 4, 5         → 5 rader
```

Om boken är refererad av andra rader kan FOREIGN KEY-regler påverka om raderingen är tillåten.

### 6.1 DELETE utan WHERE och andra raderingskommandon

```sql
-- FARLIGT: följande skulle försöka radera samtliga rader.
-- DELETE FROM dbo.Books;
```

| Kommando | Vad påverkas? |
|---|---|
| DELETE med WHERE | Matchande rader |
| DELETE utan WHERE | Alla rader i tabellen, om övriga regler tillåter det |
| TRUNCATE TABLE | Tömmer en tabell under andra förutsättningar än DELETE |
| DROP TABLE | Tar bort själva tabellobjektet och dess data, om regler och rättigheter tillåter det |

De två sista ingår här som begreppsjämförelse, inte som kommandon att köra i kursdatabasen.

Det finns ingen vanlig Ctrl+Z som återställer en redan bekräftad databasändring. Återställning kan kräva säkerhetskopior, loggar eller annan förändringshistorik.

---

## 7. Transaktioner – ändringar som hör ihop

En **transaktion (transaction)** avgränsar arbete som ska kunna bekräftas eller återställas som en enhet.

| Kommando | Betydelse |
|---|---|
| BEGIN TRANSACTION | Startar en uttrycklig transaktion. |
| COMMIT TRANSACTION | Bekräftar ändringarna och avslutar den enkla transaktionen. |
| ROLLBACK TRANSACTION | Återställer ännu inte bekräftade ändringar och avslutar hela transaktionen när inget sparställenamn anges. |

SQL Server kan också använda autocommit. Då kan en enskild ändringsats normalt bekräftas automatiskt om den lyckas, när ingen annan transaktionskonfiguration gäller.

### 7.1 Testa en ändring och återställ den

Kursens exempel utgår åter från Anna med Standard (typ 1). Ett säkrare övningsmönster är att köra hela blocket i samma session och se att det avslutas med ROLLBACK.

```sql
BEGIN TRANSACTION;

UPDATE dbo.Members
SET MemberTypesId = 2
WHERE MemberId = 1
  AND MemberTypesId = 1;

SELECT MemberId, FirstName, MemberTypesId
FROM dbo.Members
WHERE MemberId = 1;

ROLLBACK TRANSACTION;

SELECT MemberId, FirstName, MemberTypesId
FROM dbo.Members
WHERE MemberId = 1;
```

Förutsatt att rätt utgångsdata finns:

| Tidpunkt | Anna: MemberTypesId |
|---|---:|
| Före transaktionen | 1 |
| Efter UPDATE, före ROLLBACK | 2 |
| Efter ROLLBACK | 1 |

```text
BEGIN TRANSACTION
        ↓
UPDATE → 1 blir 2
        ↓
SELECT → kontrollera värde 2
        ↓
ROLLBACK → värde 1 återställs
```

Om vi i stället avslutar med COMMIT bekräftas ändringen, och en efterföljande vanlig ROLLBACK kan inte ångra den redan avslutade transaktionen.

**Viktigt:** Kör inte denna övning i en session där andra avsiktliga oavslutade transaktioner redan finns. En öppen transaktion kan dessutom hålla lås och påverka andra användare. Avsluta den alltid.

### 7.2 Kontrollera antalet påverkade rader

**Komplettering:** I SQL Server returnerar `@@ROWCOUNT` antalet rader som påverkades av den närmast föregående relevanta satsen. Läs det direkt efter ändringen, eftersom senare satser kan ändra eller återställa värdet.

Ett defensivt exempel som alltid avslutas med återställning om ändringen lyckas eller ett fel fångas:

```sql
BEGIN TRY
    BEGIN TRANSACTION;

    UPDATE dbo.Members
    SET MemberTypesId = 2
    WHERE MemberId = 1
      AND MemberTypesId = 1;

    DECLARE @AndradeRader int = @@ROWCOUNT;

    IF @AndradeRader <> 1
        THROW 50001, N'Förväntade exakt en påverkad rad.', 1;

    SELECT MemberId, FirstName, MemberTypesId
    FROM dbo.Members
    WHERE MemberId = 1;

    ROLLBACK TRANSACTION; -- Övning: bekräfta inte ändringen.
END TRY
BEGIN CATCH
    IF XACT_STATE() <> 0
        ROLLBACK TRANSACTION;
    THROW;
END CATCH;
```

TRY/CATCH och THROW är ett extra exempel för framtida säkrare skript, inte något du behöver memorera i denna introduktion. Skriptet förutsätter att ingen annan transaktion redan är öppen i sessionen.

### 7.3 ACID – transaktionernas grundidéer

**Komplettering:**

| Egenskap | Betydelse i korthet |
|---|---|
| Atomicity (atomicitet) | En logiskt sammanhörande transaktion ska genomföras som en helhet eller återställas. |
| Consistency (konsistens) | En lyckad transaktion ska respektera tillämpliga databasregler. |
| Isolation (isolering) | Samtidiga transaktioners interaktioner hanteras enligt vald isoleringsnivå. |
| Durability (varaktighet) | Bekräftade ändringar ska normalt vara beständiga enligt databasens konfiguration även efter fel. |

---

## 8. Främmande nycklar och ON DELETE CASCADE

I bibliotekets modell tillkommer beroenden när en bok ska raderas.

```text
Books (BookId)
    │
    ├── BooksAuthors.BookId (FK)  ON DELETE CASCADE
    │
    └── Loans.BookId (FK)         NO ACTION
```

### 8.1 Ingen lånehistorik – kaskaden kan tillåta radering

Om bok 6 endast har författarkopplingar kan en lyckad radering av bok 6 också ta bort de kopplingsrader som refererar till den.

**Före**

| BookId | AuthorId |
|---:|---:|
| 5 | 4 |
| 6 | 5 |

**Efter en tillåten radering av bok 6**

| BookId | AuthorId |
|---:|---:|
| 5 | 4 |

Authors.AuthorId 5 finns kvar; kaskaden går från Books till BooksAuthors, inte till Authors.

### 8.2 Lånehistorik finns – raderingen kan stoppas

Om Loans innehåller en rad med BookId 6 och dess FK saknar motsvarande kaskadregel, skulle en radering kunna lämna en ogiltig hänvisning. SQL Server stoppar normalt hela den otillåtna raderingssatsen, inklusive dess tillhörande kaskadåtgärder.

Kontrollera de faktiska beroendena med läsande frågor innan du planerar en borttagning:

```sql
SELECT *
FROM dbo.BooksAuthors
WHERE BookId = 6;

SELECT *
FROM dbo.Loans
WHERE BookId = 6;
```

Om historiken ska bevaras ska man inte bara ta bort lån för att få en DELETE att fungera. Verksamhetens krav avgör hur böcker som inte längre används ska hanteras.

---

## 9. Soft delete – markera i stället för att radera

En **soft delete** innebär att en rad behålls i tabellen och får en markering som exempelvis innebär att den inte längre ska visas i vanliga listor.

### 9.1 Lägg till IsDeleted

I ett övningsscenario där kolumnen ännu inte finns:

```sql
ALTER TABLE dbo.Books
ADD IsDeleted bit NOT NULL DEFAULT (0);
```

| Del | Betydelse |
|---|---|
| ALTER TABLE | Ändrar tabellens struktur. |
| ADD IsDeleted | Lägger till en kolumn. |
| bit | Statusvärde 0 eller 1. |
| NOT NULL | IsDeleted måste ha ett värde. |
| DEFAULT (0) | Standardvärde används när inget värde anges på tillämpligt sätt. |

Eftersom kolumnen i detta exempel är NOT NULL och har standardvärdet 0 får även befintliga rader värdet 0.

**Förtydligande från videon:** Om man lägger till en nullable kolumn med DEFAULT utan att begära att befintliga rader fylls kan de redan befintliga raderna ha NULL. Det var därför Emil behövde göra en ytterligare UPDATE i sin demonstration. Kursportalen använder den tydligare definitionen bit NOT NULL DEFAULT 0.

### 9.2 Före ändringen

Här återges kursbildens sex bokposter.

| BookId | Title | IsDeleted |
|---:|---|---:|
| 1 | Pippi Långstrump | 0 |
| 2 | Millennium | 0 |
| 3 | Harry Potter och de vises sten | 0 |
| 4 | 1984 | 0 |
| 5 | Djurfarmen | 0 |
| 6 | Norska skogen | **0** |

### 9.3 Markera boken

Förutsatt att BookId 6 fortfarande finns i detta scenario:

```sql
UPDATE dbo.Books
SET IsDeleted = 1
WHERE BookId = 6
  AND IsDeleted = 0;
```

| BookId | Title | IsDeleted |
|---:|---|---:|
| 1 | Pippi Långstrump | 0 |
| 2 | Millennium | 0 |
| 3 | Harry Potter och de vises sten | 0 |
| 4 | 1984 | 0 |
| 5 | Djurfarmen | 0 |
| 6 | Norska skogen | **1** |

```text
Fysiska bokrader: 6 → 6
Markerade borttagningar: 0 → 1
```

Ingen rad raderas. DELETE-kaskaden aktiveras inte av en sådan vanlig uppdatering av IsDeleted.

### 9.4 Visa bara aktiva bokposter

```sql
SELECT BookId, Title, IsDeleted
FROM dbo.Books
WHERE IsDeleted = 0
ORDER BY BookId;
```

| BookId | Title | IsDeleted |
|---:|---|---:|
| 1 | Pippi Långstrump | 0 |
| 2 | Millennium | 0 |
| 3 | Harry Potter och de vises sten | 0 |
| 4 | 1984 | 0 |
| 5 | Djurfarmen | 0 |

Bokraden för Norska skogen finns kvar men kommer inte med i detta urval.

Om man gör SELECT utan WHERE visas även den markerade bokposten. Kolumnnamnet IsDeleted har ingen automatisk filtreringseffekt.

### 9.5 Återaktivera en markerad post

```sql
UPDATE dbo.Books
SET IsDeleted = 0
WHERE BookId = 6
  AND IsDeleted = 1;
```

Boken kan nu återkomma i listor som filtrerar på IsDeleted = 0. Detta återställer bara markeringen, inte tidigare ändrade kolumnvärden.

---

## 10. Soft delete och dataanalys

| Hard delete | Soft delete |
|---|---|
| Tar bort själva raden. | Behåller raden med statusmarkering. |
| Kan påverka beroende rader via FK-regler. | Utlöser inte DELETE-kaskad vid en vanlig statusändring. |
| Tidigare värden kan kräva separat återställning. | Nuvarande värden finns kvar men tidigare överskrivna värden återskapas inte. |
| Lagrad historik kan gå förlorad. | Historik kan bevaras i den mån den fortfarande lagras. |
| Storleken kan minska genom borttagna data. | Tabeller kan växa med både aktiva och inaktiva rader. |

En soft delete-status är inte i sig en fullständig revisionslogg. Om man behöver veta *när* och *varför* något ändrades, eller vad tidigare värden var, behöver datamodellen ytterligare funktioner.

För analytikern är det viktigt att förstå vilket urval som efterfrågas:

- Antal bokposter som faktiskt finns i tabellen: COUNT(*) utan statusfilter.
- Antal tillgängliga bokposter enligt soft delete-modellen: COUNT(*) med IsDeleted = 0.
- Historiska lån: kan behöva inkludera bokposter som inte längre är tillgängliga i dagens boklista.

En modell måste motiveras av verksamhetens behov och eventuella regler om bevarande eller radering, inte av antagandet att soft delete alltid är bäst.

---

## 11. Vanliga misstag

| Missuppfattning | Korrekt förståelse |
|---|---|
| SELECT före en UPDATE begränsar automatiskt ändringen. | WHERE måste finnas i själva UPDATE-kommandot. |
| UPDATE skapar en ny rad. | Den ändrar befintliga rader. |
| Ett påverkansmeddelande beskriver antalet ändrade kolumner. | Det beskriver berörda rader, inte antal kolumner. |
| En uppdatering är alltid enkel att göra ogjord. | Gamla värden kan gå förlorade om de skrivs över. |
| ROLLBACK är en ångraknapp för tidigare COMMIT. | Den återställer ändringar i en ännu öppen transaktion. |
| DELETE tar bort kolumnerna och tabellens definition. | DELETE tar bort data, inte själva tabellstrukturen. |
| ON DELETE CASCADE raderar automatiskt även andra entiteter åt alla håll. | Kaskaden följer de definierade beroenderiktningarna och övriga constraints gäller fortfarande. |
| IsDeleted = 1 gör att SQL Server automatiskt döljer raden. | Frågan eller applikationen måste själv följa statusregeln. |

**Nästa lektion:** [09 – Kombinera tabeller och räkna rätt](09_joins_and_counting.md).
