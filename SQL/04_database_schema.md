# Lektion 04 – Läs och förstå ett databasschema

> **Kurs:** SQL och relationsdatabaser · Lektion 1.4  
> **Underlag:** Hans kursvideo, kursportalens förtydliganden och den bifogade schemabilden.  
> **Föreslagen placering i GitHub:** `data_science/sql/04_database_schema.md`

**Kursvideo:** [Läs och förstå ett databasschema – Hans (ca 85 min)](https://www.youtube.com/watch?v=dky7IOg4vR8)  
**Föregående lektion:** [03 – Normalisering i praktiken](03_normalization.md)

## 1. Vad är ett databasschema?

Ett **databasschema (database schema)** beskriver databasens struktur: tabeller, kolumner, datatyper, nycklar, relationer och regler.

Du kan tänka på schemat som ritningen över databasen. Det beskriver vad som kan lagras, inte vilka faktiska uppgifter som redan har lagrats.

| Databasschema | Lagrade data |
|---|---|
| Definierar kolumnen Namn. | Innehåller exempelvis namnet Alex. |
| Anger att MedlemID ska vara heltal. | Innehåller exempelvis medlemsnummer 31. |
| Definierar vilka tabeller som hör ihop. | Innehåller konkreta lån och vilka medlemmar de tillhör. |
| Anger om ett värde är obligatoriskt. | Visar vilka värden som finns respektive saknas i varje rad. |

**Komplettering:** Ordet schema har också en mer specifik betydelse i SQL Server. Ett SQL Server-schema, exempelvis `dbo`, `Sales` eller `Production`, är en namngiven grupp av databasobjekt. `Sales.SalesOrderHeader` består av schemanamnet `Sales` och tabellnamnet `SalesOrderHeader`. När kursen talar om ett databasschema som ritning avser den hela strukturens beskrivning.

---

## 2. Från idé till databasmodell

Hans visar först en **konceptuell modell** och sedan en mer detaljerad tabellmodell.

```text
Verksamhetens behov
        ↓
Konceptuell modell – vilka entiteter finns och hur hör de ihop?
        ↓
Logisk modell – vilka tabeller, attribut och nycklar behövs?
        ↓
Fysisk implementation – datatyper, constraints och SQL Server
        ↓
Databas med lagrade data
```

| Nivå | Exempel |
|---|---|
| Konceptuell modell | Ett bibliotek har medlemmar som gör utlåningar. |
| Logisk modell | Medlemmar och Utlåningar blir tabeller med medlemmens ID som främmande nyckel i Utlåningar. |
| Fysisk implementation | MedlemID definieras som `int` och utlåningens MedlemID får en FOREIGN KEY-regel och NOT NULL. |

Alla modeller behöver inte först ritas på papper i flera steg. Syftet är att tänka igenom verksamhetsreglerna innan databasen skapas.

### 2.1 ER-diagram (Entity Relationship Diagram, ERD)

Ett **ER-diagram** visar entitetstyper och relationer.

I den klassiska Chen-notationen, som Hans använder som konceptuell modell, ritas ofta:

- entiteter som rektanglar,
- attribut som ellipser,
- relationer som romber,
- identifierande nyckelattribut med understrykning.

I en tabellorienterad modell använder man ofta **kråkfotsnotation (crow's foot notation)** och tabellrutor där kolumnerna listas.

```text
Konceptuell idé:

 (MedlemID)                 (LånID)
      │                         │
 [ MEDLEM ] ── < GÖR > ── [ UTLÅNING ]
      │                         │
   (Namn)                  (Lånedatum)
```

Notationen kan variera mellan verktyg. En romb eller en viss typ av streck har inte nödvändigtvis samma betydelse i alla diagram, så läs också diagrammets teckenförklaring.

---

## 3. Läs bibliotekets databasschema

Nedan har kursens bifogade bild återgetts som redigerbara Markdown-tabeller med samma kolumnnamn, datatyper och regler.

### 3.1 Medlemmar

| Kolumn | Datatyp | Regel |
|---|---|---|
| MedlemID | int | PK, NOT NULL |
| Namn | nvarchar(100) | NOT NULL |
| Epost | nvarchar(200) | NULL tillåtet |

En lagrad rad i Medlemmar representerar en medlem.

### 3.2 Utlåningar

| Kolumn | Datatyp | Regel |
|---|---|---|
| LånID | int | PK, NOT NULL |
| MedlemID | int | FK, NOT NULL |
| Lånedatum | date | NOT NULL |
| Återlämningsdatum | date | NULL tillåtet |

En lagrad rad i Utlåningar representerar ett utlåningstillfälle.

```text
MEDLEMMAR (1)
┌───────────────────────────────┐
│ MedlemID         int      PK  │
│ Namn             nvarchar     │
│ Epost            nvarchar     │
└───────────┬───────────────────┘
            │
            │ 1:N
            │
┌───────────▼───────────────────┐
│ LånID            int      PK  │
│ MedlemID         int      FK  │
│ Lånedatum        date         │
│ Återlämningsdatum date        │
└───────────────────────────────┘
UTLÅNINGAR (N)
```

**Förklaring:** Raden i diagrammet där det står MedlemID, int, PK beskriver en kolumn och dess regler. Den är inte en registrerad person.

Schemat avslöjar därför inte hur många medlemmar eller utlåningar som faktiskt finns. Databasen kan till och med vara tom när schemat är färdigt.

I denna förenklade bild saknas BokID. I lektion 06 utökas modellen med böcker, författare och fler tabeller.

### 3.3 Läs strukturen i rätt ordning

När du möter ett nytt databasschema, exempelvis AdventureWorks:

1. Identifiera tabellernas namn.
2. Förstå vad en lagrad rad i varje tabell representerar.
3. Hitta primärnyckeln (PK).
4. Följ främmande nycklar (FK) till de tabeller och kolumner de faktiskt refererar till.
5. Undersök vilka kopplingar som är obligatoriska eller valfria.
6. Läs kolumnernas datatyper, NULL-regler och övriga constraints.

Börja med tabellernas detaljnivå innan du börjar läsa alla kolumnnamn.

---

## 4. Följ en relation mellan två tabeller

Vi använder illustrativa data som följer kursens schema. Till skillnad från schemabilden innehåller tabellerna nedan faktiska exempelrader.

**Medlemmar**

| MedlemID (PK) | Namn | Epost |
|---:|---|---|
| 21 | Alex | alex@example.com |
| 22 | Sam | NULL |
| 31 | Alex | annan.alex@example.com |
| 42 | Kim | NULL |

**Utlåningar**

| LånID (PK) | MedlemID (FK) | Lånedatum | Återlämningsdatum |
|---:|---:|---|---|
| 1 | 21 | 2026-11-30 | 2026-12-02 |
| 2 | 22 | 2026-11-30 | NULL |
| 3 | 31 | 2026-12-03 | NULL |
| 4 | 21 | 2026-12-03 | 2026-12-17 |

```text
Utlåningar                              Medlemmar
LånID  MedlemID (FK)                    MedlemID (PK)  Namn
  3       31       ────────────────────→       31      Alex
```

MedlemID 31 i Utlåningar hänvisar inte till samma lånerad i Medlemmar, utan till den medlemsrad som har primärnyckeln 31.

MedlemID 21 återkommer två gånger i Utlåningar. Medlem 42 finns utan lån. Varje lånerad måste dock tillhöra exakt en medlem.

### 4.1 Kråkfotsnotation

De tre grenarna vid en relationsände betyder många. Vanliga sätt att visa minsta och största antal:

| Symbol i text | Antal | Betydelse |
|---|---|---|
| o&#124; | 0..1 | Noll eller en |
| &#124;&#124; | 1..1 | Exakt en |
| o{ | 0..N | Noll eller flera |
| &#124;{ | 1..N | En eller flera |

```mermaid
erDiagram
    MEDLEMMAR ||--o{ UTLANINGAR : "gor"
    MEDLEMMAR {
        int MedlemID PK
        nvarchar Namn
        nvarchar Epost
    }
    UTLANINGAR {
        int LanID PK
        int MedlemID FK
        date Lanedatum
        date Aterlamningsdatum
    }
```

Läs ändarna åt båda håll:

- En medlem kan ha noll till många utlåningar.
- En utlåning måste höra till exakt en medlem.

Diagrammets många-sida visar vilket antal som tillåts. Den visar inte hur många rader som finns just nu.

---

## 5. NOT NULL, NULL och constraints

**NULL** är SQL:s markering för ett saknat eller okänt värde. Betydelsen beror på kolumnens syfte.

**NOT NULL** är en constraint som förbjuder NULL i en kolumn. Det betyder inte nödvändigtvis att användaren själv måste skriva in värdet; det kan exempelvis genereras av databasen eller komma från ett standardvärde.

| Kolumn | NULL tillåtet? | Varför? |
|---|---|---|
| MedlemID, Medlemmar | Nej | Identifierar medlemmen. |
| Namn | Nej | En medlem måste ha ett registrerat namn enligt modellen. |
| Epost | Ja | E-post är frivilligt i exemplet. |
| MedlemID, Utlåningar | Nej | Varje utlåning måste tillhöra en medlem. |
| Lånedatum | Nej | Lånet måste ha ett registrerat startdatum. |
| Återlämningsdatum | Ja | Lånet kan ännu inte vara återlämnat. |

### 5.1 NULL är inte samma sak som 0 eller tom text

| Värde | Innebörd i ett möjligt sammanhang |
|---|---|
| NULL | Okänt eller saknat |
| 0 | Ett känt numeriskt värde, noll |
| N'' | En tom Unicode-textsträng |
| N'NULL' | Texten med bokstäverna N, U, L, L |

En tom text uppfyller i sig NOT NULL. Om namnet dessutom måste innehålla användbar text behövs ytterligare regler.

### 5.2 NULL i en SQL-fråga

**Komplettering:** När du senare vill hitta ej återlämnade lån använder du `IS NULL`, inte `= NULL`.

```sql
SELECT [LånID], MedlemID, [Lånedatum]
FROM [Utlåningar]
WHERE [Återlämningsdatum] IS NULL;
```

Frågan returnerar exempelraderna 2 och 3. `IS NOT NULL` hittar i stället registreringar med ett angivet återlämningsdatum.

I SQL är NULL inte ett vanligt värde som kan jämföras med likhet på samma sätt som ett datum eller tal.

### 5.3 Vanliga constraints och egenskaper

| Regel/egenskap | Funktion |
|---|---|
| PRIMARY KEY | Identifierar en rad unikt och tillåter inte NULL i nyckeln. |
| FOREIGN KEY | Kontrollerar att en referens till en annan nyckel är giltig. |
| NOT NULL | Förhindrar saknade värden markerade som NULL. |
| UNIQUE | Kräver unika värden eller kombinationer enligt regeln. |
| CHECK | Kontrollerar ett angivet villkor. |
| DEFAULT | Tillhandahåller ett värde när inget värde anges på tillämpligt sätt. |
| IDENTITY | Genererar numeriska ID-värden; är inte i sig en unikhetsconstraint. |

En datatyp kan säga att något ska vara ett datum. En constraint kan därutöver säga att återlämningsdatum i en utlåning inte får ligga före lånedatum. Reglerna gör olika saker.

---

## 6. Datatyper (Data Types)

En **datatyp** anger vilken sorts värden en kolumn kan lagra och påverkar vilka operationer som kan göras på värdet.

Rätt datatyp väljs efter uppgiftens betydelse, förväntade intervall, precision och användning.

### 6.1 Heltal (Integer)

| SQL Server-typ | Intervall | Exempel |
|---|---|---|
| tinyint | 0 till 255 | Ett litet, känt icke-negativt intervall |
| smallint | −32 768 till 32 767 | Mindre heltal |
| int | −2 147 483 648 till 2 147 483 647 | ID, antal, utgivningsår |
| bigint | −2⁶³ till 2⁶³−1 | Stora heltal, mycket stora identifierare |

Du behöver inte memorera intervallen. Välj en typ som både rymmer verksamhetens behov och ger en rimlig användning av resurser.

### 6.2 Logiska värden (bit)

SQL Servers `bit` används ofta för statusvärden med två alternativ.

| Kolumn | Värde | Betydelse |
|---|---:|---|
| IsActive | 1 | Aktiv |
| IsActive | 0 | Inte aktiv |
| IsActive | NULL | Okänd status, om NULL tillåts |

En status som har fler än två meningsfulla lägen kan behöva en annan modell än ett enda bitfält.

### 6.3 Exakta och approximativa decimaltal

| Typ | Typ av tal | Lämpligt när |
|---|---|---|
| decimal(p,s) / numeric(p,s) | Exakt decimalrepresentation inom vald precision | Priser, belopp, exakta mätvärden med begränsad skala |
| float | Approximativt flyttal | Vetenskapliga beräkningar där approximation är acceptabel |
| real | Approximativt flyttal med lägre precision än vanlig float(53) | Exempelvis vissa mätdata |
| money / smallmoney | Exakta, fasta monetära typer i SQL Server med fyra decimaler | Befintliga monetära modeller där egenskaperna passar |

**Viktigt:** `decimal` är inte en flyttalstyp, och det finns inget generellt krav att undvika decimal. Den är ofta ett bra val för valuta och belopp där avrundningskontroll är viktig.

---

## 7. Texttyper och kollation

| Typ | Längd | Exempel |
|---|---|---|
| char(n) | Fast lagringslängd | Fast kod med förutsägbar längd |
| varchar(n) | Varierande längd inom gräns | Text under relevant teckenkodning/kollation, varierande längd |
| nchar(n) | Fast Unicode-lagringslängd | Fast textkod med Unicode-stöd |
| nvarchar(n) | Varierande Unicode-lagringslängd | Namn, adresser och annan text från olika språk |

```text
char(6)       "ABC   "   ← fast längd, utfyllnad
varchar(6)    "ABC"      ← varierande längd
nvarchar(6)   "Åsa"      ← Unicode, varierande längd
```

Exemplen illustrerar principen. SQL Servers regler för lagring, jämförelse och mellanslag är mer detaljerade.

### 7.1 Kollation (Collation)

En **kollation** anger regler för bland annat textjämförelser, sortering och teckenkodning för tillämpliga typer.

- En kollation kan exempelvis vara känslig eller okänslig för stora och små bokstäver.
- Den kan påverka hur accenttecken jämförs.
- För `char` och `varchar` påverkar den vilka tecken som kan representeras samt möjligheten att använda exempelvis UTF-8.

Det är därför fel att säga att `varchar` aldrig kan lagra å, ä och ö. Det beror på vilken kodning och kollation som används.

### 7.2 Hur ska jag tänka om nvarchar(100)?

`nvarchar(100)` rymmer upp till 100 UTF-16-kodenheter (bytepar). För vanliga svenska bokstäver motsvarar detta normalt 100 tecken, men vissa emoji och andra tecken behöver två kodenheter.

`varchar(n)` avser en gräns i byte, vilket kan ge färre än n tecken under exempelvis UTF-8.

Välj en längd utifrån realistiska krav. Använd inte godtyckligt mycket utrymme för alla kolumner, men begränsa inte verkliga namn orimligt mycket.

`nvarchar(max)` och `varchar(max)` kan lagra stora textvärden, men **max betyder inte obegränsat**.

### 7.3 Telefonnummer och postnummer

| Uppgift | Möjlig typ | Varför |
|---|---|---|
| Telefonnummer | varchar(30) eller nvarchar(30) | Ska inte användas för beräkning; kan ha +, mellanslag och ledande nollor. |
| Postnummer | varchar(15) eller nvarchar(15) | Format varierar mellan länder; ledande nollor kan vara betydelsefulla. |
| Medlems-ID | int eller text beroende på modell | Kan vara numeriskt eller innehålla bokstäver. |

```text
Text:   "01234" → 01234
Heltal:  01234  → 1234
```

En uppgift som består av siffror behöver inte vara en numerisk mätvariabel.

---

## 8. Precision och skala – decimal(p,s)

I `decimal(8,2)` betyder:

- **Precision (p):** totalt antal siffror.
- **Skala (s):** antal siffror efter decimaltecknet.

```text
decimal(8,2)

  1  2  3  4  5  6  .  7  8
  └──────────────┘     └───┘
   6 heltalssiffror      2 decimaler

Totalt: 8 siffror
```

Decimaltecknet och ett eventuellt minustecken räknas inte som siffror i precisionen.

| Typ | Siffror före decimaltecken | Siffror efter | Största positiva värde |
|---|---:|---:|---:|
| decimal(5,2) | 3 | 2 | 999.99 |
| decimal(8,2) | 6 | 2 | 999999.99 |
| decimal(10,4) | 6 | 4 | 999999.9999 |

Vid konvertering till en typ med färre decimaler kan SQL Server avrunda värdet. Om heltalsdelen inte får plats kan ett överflöd (overflow) uppstå.

**Exempel:** För ett produktpris som ska innehålla två decimaler kan `decimal(8,2)` vara rimligt, förutsatt att prisets maximala storlek ryms.

Float och real använder approximativ representation. Decimal är därför ofta mer lämplig när exakta decimalvärden behövs.

---

## 9. Datum och tid

| Typ | Lagrar | Exempel |
|---|---|---|
| date | Datum, utan klockslag | 2026-12-03 |
| time | Klockslag | 14:30:00 |
| datetime2 | Datum och tid med valbar precision | 2026-12-03 14:30:00 |
| datetimeoffset | Datum, tid och tidsförskjutning | 2026-12-03 14:30:00 +01:00 |

I vårt bibliotek är LoanDate och ReturnDate datum utan klockslag. Då är `date` ett rimligt val.

Om en analys kräver exakta inloggningstidpunkter kan `datetime2` eller en genomtänkt modell för tidszoner vara bättre.

**Komplettering:** SQL Servers `timestamp` är en synonym till `rowversion`, inte ett vanligt datumfält.

---

## 10. IDENTITY och primärnycklar

Datatypen `int` innebär att ett ID kan lagras som heltal. Den innebär inte automatiskt att SQL Server skapar ID-värdet.

```sql
MedlemID int IDENTITY(1,1) PRIMARY KEY
```

| Del | Uppgift |
|---|---|
| MedlemID | Kolumnens namn |
| int | Heltalsdatatyp |
| IDENTITY(1,1) | Startvärde 1, steg 1 |
| PRIMARY KEY | Unik identifiering av raderna |

```text
Första genererade ID: 1
Nästa genererade ID:  2
Nästa genererade ID:  3
```

ID-värden kan få luckor. Högsta ID är därför inte ett tillförlitligt mått på antalet rader.

En främmande nyckel som refererar till MedlemID ska ha en kompatibel datatyp. Den ska inte automatiskt genereras med samma IDENTITY-inställning, eftersom dess uppgift är att hänvisa till en befintlig medlem.

---

## 11. Datamodellering, namngivning och AdventureWorks

I videon förespråkar Hans engelska tabell- och kolumnnamn samt en konsekvent användning av PascalCase.

| Skrivsätt | Exempel |
|---|---|
| PascalCase | CustomerId, FirstName, LoanDate |
| snake_case | customer_id, first_name, loan_date |
| Engelska tabellnamn | Customers, Addresses, Members |

Det finns ingen SQL-regel som kräver ett visst språk eller denna exakta namnkonvention. Konsekvens och tydlighet är det viktiga. I kursens senare modell behåller vi de engelska namn som används i underlaget, även MemberTypesId.

I AdventureWorks förekommer exempelvis:

| Objekt | Typisk detaljnivå |
|---|---|
| Sales.SalesOrderHeader | En order |
| Sales.SalesOrderDetail | En orderrad |
| Production.Product | En produkt |
| Production.ProductCategory | En produktkategori |

När du hämtar försäljning per produktkategori behöver du följa databasens faktiska nycklar och relationer. Anta inte att tabeller hör ihop enbart för att de har liknande kolumnnamn.

Om du först förstår modellen blir det också lättare att avgöra om en JOIN kan göra att en order förekommer på flera rader.

**Nästa lektion:** [05 – Kom igång med SQL Server](05_getting_started_with_sql_server.md).
