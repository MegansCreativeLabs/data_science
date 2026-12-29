# Lektion 02 – Nycklar och relationer

> **Kurs:** SQL och relationsdatabaser · Lektion 1.2  
> **Underlag:** Emils kursvideo och tillhörande kursmaterial. Pedagogiska tillägg markeras som **Förklaring** eller **Komplettering**.  
> **Föreslagen placering i GitHub:** `data_science/sql/02_keys_and_relationships.md`

**Kursvideo:** [Nycklar och relationer – Emil (ca 16 min)](https://www.youtube.com/watch?v=d984XZcSHJA)  
**Föregående lektion:** [01 – Databaser i verksamhet och analys](01_databases_in_business_and_analysis.md)

## Vad ska du lära dig?

- Skilja mellan **primärnyckel (PK)** och **främmande nyckel (FK)**.
- Följa ID-värden mellan tabeller.
- Förstå referensintegritet.
- Skilja mellan relationstyperna 1:N, 1:1 och M:N.
- Förstå hur en kopplingstabell löser en många till många-relation.
- Förstå en sammansatt primärnyckel.

Du behöver inte skriva SQL ännu. Målet är att förstå hur modellen fungerar.

---

## 1. Varför behöver vi nycklar?

I förra lektionen såg vi att olika personer kan ha samma namn och att samma bok kan lånas flera gånger. Om vi vill koppla information mellan tabeller måste vi kunna identifiera exakt vilken förekomst vi menar.

Vi fortsätter med en pedagogisk bibliotekstabell. ID-värdena följer vårt illustrativa exempel från lektion 01; den ursprungliga kursbildens fullständiga innehåll var inte tillgängligt.

**Medlemmar**

| MedlemID | Namn |
|---|---|
| M21 | Alex |
| M22 | Sam |
| M31 | Alex |
| M42 | Kim |

M21 och M31 heter båda Alex. Namnet är därför inte tillräckligt för att avgöra vilken person vi menar.

---

## 2. Primärnyckel – Primary Key (PK)

En **primärnyckel (primary key, PK)** är den kolumn eller kombination av kolumner som väljs för att identifiera varje enskild rad i en tabell.

### Tre egenskaper

| Egenskap | Betydelse |
|---|---|
| Unik | Två olika rader får inte ha samma primärnyckel. |
| Inte NULL | Varje nyckelkolumn måste ha ett värde. |
| Helst stabil | Det är en god designprincip att nyckeln inte behöver ändras när andra uppgifter ändras. |

En tabell kan ha en definierad primärnyckel, men den kan bestå av flera kolumner. Andra kolumner eller kombinationer kan också ha egna unikhetsregler.

**Komplettering:** SQL Server tillåter tekniskt tabeller utan primärnyckel, men att ge vanliga entitetstabeller en lämplig primärnyckel är en viktig designprincip.

### 2.1 Varför väljer vi ofta ett ID?

| MedlemID (PK) | Namn | Tillåten rad? |
|---|---|---|
| M21 | Alex | Ja |
| M31 | Alex | Ja – annat ID |
| M22 | Sam | Ja |
| M21 | Kim | Nej – M21 finns redan |
| NULL | Lee | Nej – PK får inte vara NULL |

Om Alex byter namn är MedlemID fortfarande detsamma. Lånen kan alltså fortsätta peka på rätt person.

Ett automatiskt heltals-ID är ett vanligt val (i SQL Server kan man använda `IDENTITY`), men primärnyckeln behöver inte vara numerisk eller automatiskt genererad.

---

## 3. Främmande nyckel – Foreign Key (FK)

En **främmande nyckel (foreign key, FK)** är en kolumn eller kombination av kolumner som hänvisar till en nyckel med krav på unikhet, vanligtvis primärnyckeln i en annan tabell.

Den gör det möjligt att koppla ihop rätt rader.

**Medlemmar**

| MedlemID **(PK)** | Namn |
|---|---|
| M21 | Alex |
| M22 | Sam |
| M31 | Alex |
| M42 | Kim |

**Utlåningar**

| LånID **(PK)** | MedlemID **(FK)** | BokID | Lånedatum |
|---|---|---|---|
| L001 | M21 | B101 | 2026-11-30 |
| L002 | M22 | B102 | 2026-11-30 |
| L003 | M31 | B101 | 2026-12-03 |
| L004 | M21 | B103 | 2026-12-03 |

### 3.1 Följ ett ID mellan tabellerna

Vi vill veta vem som lånade bokexemplar B101 under utlåningen L003.

```text
UTLÅNINGAR                              MEDLEMMAR

LånID (PK)  MedlemID (FK)  BokID         MedlemID (PK)  Namn
L003        M31           B101          M31            Alex
             │                           ▲
             └───────────────────────────┘
                      M31 = M31
```

Steg för steg:

1. Leta upp raden med LånID L003 i Utlåningar.
2. Läs dess MedlemID: M31.
3. Gå till Medlemmar.
4. Sök efter MedlemID M31.
5. Läs namn och andra attribut från den matchande medlemsraden.

**Förklaring:** LånID identifierar själva lånet. MedlemID identifierar vilken medlem lånet hör till. De två ID-värdena har olika uppgifter.

### 3.2 Varför får en FK upprepas?

M21 förekommer i både L001 och L004, eftersom samma medlem gjort två lån.

```text
Medlemmar                Utlåningar

M21 (PK)  ──────────────→ L001  (M21)
    └───────────────────→ L004  (M21)
```

MedlemID är unik som PK i Medlemmar, men får upprepas som FK i Utlåningar. Utlåningarnas egen PK, LånID, är däremot unik.

### 3.3 PK och FK – jämförelse

| Egenskap | PK | FK |
|---|---|---|
| Huvuduppgift | Identifiera den egna raden | Hänvisa till en annan nyckel |
| Måste vara unik? | Ja, hela nyckelkombinationen | Nej, om inte en separat unikhetsregel kräver det |
| Får innehålla NULL? | Nej | Kan tillåtas när relationen är frivillig |
| Exempel | Medlemmar.MedlemID | Utlåningar.MedlemID |

Samma namn på två kolumner innebär inte automatiskt att det finns en formellt definierad relation.

---

## 4. Referensintegritet (Referential Integrity)

**Referensintegritet** innebär att en definierad främmande nyckel inte ska hänvisa till en rad som saknas, förutsatt att nyckeln är kontrollerad och inte utelämnad enligt tillåtna NULL-regler.

Anta att MedlemID M99 inte finns i Medlemmar.

| Ny utlåning | MedlemID | Resultat om FK-regeln är aktiv |
|---|---|---|
| L005 | M21 | Tillåten, om övriga krav uppfylls |
| L006 | M99 | Avvisas – medlemmen finns inte |
| L007 | NULL | Avvisas om MedlemID är obligatoriskt |

**Varför är det viktigt?** Analyser blir svårare om en utlåning hänvisar till en medlem som inte finns. Databashanteraren kan skydda tabellernas kopplingar genom att kontrollera nyckelregler.

Vad som ska hända när en refererad medlemsrad raderas eller förändras behöver också bestämmas genom databasens regler. Vi går djupare in på detta senare.

---

## 5. Relationstyper (Cardinality)

**Kardinalitet (cardinality)** beskriver hur många rader som får kopplas mellan två entitetstyper.

| Relation | Engelska | Betydelse | Exempel |
|---|---|---|---|
| 1:N | One-to-many | En rad kan höra ihop med flera på andra sidan | Medlem → utlåningar |
| 1:1 | One-to-one | Högst en kopplad rad åt vardera hållet | Medlem ↔ medlemsprofil |
| M:N | Many-to-many | Båda sidor kan ha flera kopplingar | Elev ↔ kurs |

Kardinalitet beskriver **vad modellen tillåter**, inte bara antalet kopplingar som finns i tabellerna just nu.

---

## 6. En till många (One-to-many, 1:N)

Den vanligaste relationstypen i Emils genomgång.

I biblioteket:

- En medlem kan låna noll, en eller flera gånger.
- Varje registrerad utlåning tillhör exakt en medlem.

```text
Medlemmar (1)                      Utlåningar (N)

M21 Alex ───────────────────┬────→ L001 (M21)
                            └────→ L004 (M21)

M22 Sam  ────────────────────────→ L002 (M22)

M31 Alex ────────────────────────→ L003 (M31)

M42 Kim                            inga lån ännu
```

### 6.1 Var placerar man den främmande nyckeln?

På **många-sidan**.

```text
Medlemmar                     Utlåningar
─────────                     ──────────
MedlemID (PK)  1 ──────── N   LånID (PK)
Namn                         MedlemID (FK)
                             BokID
                             Lånedatum
```

| Tabell | Nyckel |
|---|---|
| Medlemmar, en-sidan | MedlemID (PK) |
| Utlåningar, många-sidan | LånID (PK), MedlemID (FK) |

Om flera lån hänvisar till M21 är det helt korrekt.

### 6.2 Andra exempel

- En kund kan lägga många beställningar.
- En avdelning kan ha många anställda.
- En produktkategori kan innehålla många produkter.
- Ett blogginlägg kan få många kommentarer.

### 6.3 Kardinalitet kontra obligatorisk koppling

Kursen skiljer på hur många relationer som tillåts och om en relation måste finnas.

| Notation | Betydelse |
|---|---|
| 0..1 | Noll eller en koppling |
| 1..1 | Exakt en koppling |
| 0..N | Noll eller flera kopplingar |
| 1..N | En eller flera kopplingar |

I biblioteksexemplet kan en medlem ha 0..N utlåningar. Varje utlåning måste samtidigt höra till exakt 1 medlem.

M42 kan därför finnas utan några utlåningar. Medlemmen finns på en-sidan; inga refererande lån behöver finnas ännu.

Ett annat exempel är en rabattkod för en order. Om rabattkoden är valfri kan orderns främmande nyckel för den tillåta NULL.

---

## 7. En till en (One-to-one, 1:1)

En rad i tabell A får höra ihop med högst en rad i tabell B, och omvänt.

Anta att varje medlem kan ha högst en medlemsprofil.

**Medlemmar**

| MedlemID (PK) | Namn |
|---|---|
| M21 | Alex |
| M22 | Sam |
| M31 | Alex |
| M42 | Kim |

**Medlemsprofiler**

| ProfilID (PK) | MedlemID (FK, UNIQUE) | Språk |
|---|---|---|
| P01 | M21 | Svenska |
| P02 | M22 | Engelska |
| P03 | M31 | Svenska |

```text
Medlemmar                 Medlemsprofiler

M21 ────────────────────→ P01 (M21)
M22 ────────────────────→ P02 (M22)
M31 ────────────────────→ P03 (M31)
M42                        ingen profil
```

Främmande nyckeln MedlemID i Medlemsprofiler måste vara unik för att vi ska hindra flera profiler från att hänvisa till samma medlem.

| Försöker lägga till | Resultat |
|---|---|
| P04, M42 | Tillåtet, M42 har ingen profil |
| P05, M21 | Otillåtet, M21 har redan en profil |

En unik FK begränsar relationen till högst en profil per medlem. Den kräver inte att alla medlemmar faktiskt har en profil.

**Komplettering:** Ett alternativ är en gemensam primärnyckel, där MedlemID i profilens tabell är både PK och FK.

### Varför skulle vi dela upp information i två tabeller?

- Separera sällan använda eller valfria attribut.
- Underlätta separata åtkomstregler för känsliga uppgifter.
- Hålla en huvudtabell fokuserad på dess huvudsakliga uppgifter.

En separat tabell garanterar inte säkerhet i sig. Behörighetsregler måste också finnas.

---

## 8. Många till många (Many-to-many, M:N)

En elev kan gå flera kurser. En kurs kan samtidigt ha flera elever.

```text
Elever                  Kurser

E1 Anna  ─────────────── K1 Matematik
    └─────────────────── K2 Programmering
E2 Björn ─────────────── K1 Matematik
E3 Cecilia ───────────── K2 Programmering
```

### 8.1 Varför räcker inte en enda främmande nyckel?

Om vi placerar KursID i Elever kan varje elevrad bara ha ett kurs-ID.

Om vi i stället placerar ElevID i Kurser kan varje kursrad bara ha ett elev-ID.

Vi behöver kunna registrera en rad för **varje koppling** mellan en elev och en kurs.

### 8.2 Lösningen – en kopplingstabell (junction table)

**Elever**

| ElevID (PK) | Namn |
|---|---|
| E1 | Anna |
| E2 | Björn |
| E3 | Cecilia |

**Kurser**

| KursID (PK) | Kursnamn |
|---|---|
| K1 | Matematik |
| K2 | Programmering |

**Kursregistreringar**

| ElevID (FK) | KursID (FK) |
|---|---|
| E1 | K1 |
| E1 | K2 |
| E2 | K1 |
| E3 | K2 |

**Vad representerar en rad?** En registrering av en specifik elev på en specifik kurs.

```mermaid
erDiagram
    ELEVER ||--o{ KURSREGISTRERINGAR : "har"
    KURSER ||--o{ KURSREGISTRERINGAR : "har"
    ELEVER {
        string ElevID PK
        string Namn
    }
    KURSER {
        string KursID PK
        string Kursnamn
    }
    KURSREGISTRERINGAR {
        string ElevID PK, FK
        string KursID PK, FK
    }
```

Om din Markdown-visare inte renderar Mermaid kan du läsa samma modell som text:

```text
Elever (1) ────── (N) Kursregistreringar (N) ────── (1) Kurser

ElevID (PK)           ElevID (PK, FK)                 KursID (PK)
Namn                  KursID (PK, FK)                 Kursnamn
```

M:N-relationen representeras alltså med två separata 1:N-relationer.

### 8.3 Följ informationen genom tre tabeller

Vi vill veta vilka kurser Anna går.

1. I Elever hittar vi Anna, E1.
2. I Kursregistreringar hittar vi två rader där ElevID är E1.
3. De innehåller KursID K1 och K2.
4. I Kurser hittar vi Matematik och Programmering.

```text
ELEVER             KURSREGISTRERINGAR          KURSER

E1 Anna ──────────→ E1  K1 ──────────────────→ K1 Matematik
        └─────────→ E1  K2 ──────────────────→ K2 Programmering

E2 Björn ─────────→ E2  K1 ──────────────────→ K1 Matematik
E3 Cecilia ───────→ E3  K2 ──────────────────→ K2 Programmering
```

**Förklaring:** Kopplingstabellen kan även innehålla attribut som beskriver kopplingen, exempelvis Registreringsdatum. Ett sådant datum beskriver när just den eleven registrerades på just den kursen.

---

## 9. Sammansatt primärnyckel (Composite Primary Key)

Anta att en elev får registreras högst en gång på varje kurs. Kombinationen av ElevID och KursID kan då identifiera registreringen.

```text
Primärnyckel = (ElevID, KursID)
```

| ElevID | KursID | Kombination | Tillåtet? |
|---|---|---|---|
| E1 | K1 | (E1, K1) | Ja |
| E1 | K2 | (E1, K2) | Ja |
| E2 | K1 | (E2, K1) | Ja |
| E3 | K2 | (E3, K2) | Ja |
| E1 | K1 | (E1, K1) | Nej – kombinationen finns redan |

ElevID behöver inte vara unik för sig. KursID behöver inte heller vara unik för sig. Det är **kombinationen** som är unik, och båda nyckelkolumnerna måste ha ett värde.

### 9.1 Alternativ: separat RegistreringsID

| RegistreringsID (PK) | ElevID (FK) | KursID (FK) |
|---|---|---|
| R001 | E1 | K1 |
| R002 | E1 | K2 |
| R003 | E1 | K1 |

RegistreringsID är unikt på varje rad, men samma elev har registrerats två gånger på samma kurs.

Om det ska vara otillåtet räcker inte RegistreringsID. Vi behöver också ett separat unikhetskrav för kombinationen (ElevID, KursID).

**Komplettering:** Om en elev får läsa samma kurs vid olika kurstillfällen kan modellens detaljnivå behöva ändras så att registreringen exempelvis pekar på ett specifikt kurstillfälle i stället för en generell kurs.

---

## 10. Smakprov på SQL – hur syns reglerna i databasen?

**Komplettering:** Du behöver inte skapa tabeller i SQL efter dagens lektion. Följande körbara T-SQL-exempel visar hur den enkla utbildningsmodellen kan definieras senare. Använd en separat övningsdatabas när du så småningom testar det.

```sql
CREATE TABLE Elever (
    ElevID varchar(10) PRIMARY KEY,
    Namn nvarchar(100) NOT NULL
);

CREATE TABLE Kurser (
    KursID varchar(10) PRIMARY KEY,
    Kursnamn nvarchar(100) NOT NULL
);

CREATE TABLE Kursregistreringar (
    ElevID varchar(10) NOT NULL,
    KursID varchar(10) NOT NULL,
    PRIMARY KEY (ElevID, KursID),
    FOREIGN KEY (ElevID) REFERENCES Elever(ElevID),
    FOREIGN KEY (KursID) REFERENCES Kurser(KursID)
);
```

- `PRIMARY KEY` anger vilka värden som identifierar raden.
- `FOREIGN KEY` anger kolumnen eller kolumnerna som hänvisar till en annan nyckel.
- `REFERENCES` anger måltabellen och dess refererade kolumn.
- `NOT NULL` kräver ett värde.

Om vi väljer ett separat RegistreringsID i stället för en sammansatt PK behöver vi bland annat lägga till `UNIQUE (ElevID, KursID)` när dubbla kursregistreringar inte är tillåtna.

---

## 11. Kopplingen till framtida JOINs och analys

När du senare arbetar i AdventureWorks behöver du följa relationer mellan tabeller istället för att gissa vilka kolumner som hör ihop.

Exempel på en förenklad försäljningsmodell:

```text
Kund (1) ─── (N) Beställning (1) ─── (N) Orderrad (N) ─── (1) Produkt
```

En kund kan göra flera beställningar. Varje beställning kan innehålla flera orderrader.

**Viktigt för SQL-analys:** Om du kombinerar beställningar med orderrader kan samma order-ID dyka upp flera gånger i resultatet. Om ordern har tre orderrader får du normalt tre matchande rader. Det betyder inte att det finns tre olika ordrar.

| Begrepp | Analysfråga |
|---|---|
| PK | Vad identifierar en rad i tabellen? |
| FK | Hur hittar vi den rad som informationen tillhör? |
| Kardinalitet | Kan en rad matcha flera rader? |
| Detaljnivå (grain) | Vad representerar varje rad i resultatet? |

En vanlig källa till felaktiga summeringar är att man inte förstår relationens kardinalitet innan man kombinerar tabeller.

---

## 12. Vanliga misstag

| Missuppfattning | Korrekt förståelse |
|---|---|
| Ett namn kan alltid användas som nyckel. | Namn kan upprepas och ändras. |
| PK måste vara ett heltal. | Den kan använda andra datatyper eller flera kolumner. |
| En FK måste vara unik. | FK kan upprepas om inte andra regler begränsar den. |
| Samma kolumnnamn skapar automatiskt en relation. | En formell FK-regel måste definieras för att databasen ska kontrollera hänvisningen. |
| En medlem utan lån bryter mot 1:N. | Inte i modellen där medlemmar får ha 0..N lån. |
| En FK räcker för att skapa en 1:1-relation. | Den refererande nyckeln behöver också vara unik. |
| Kopplingstabellen innehåller en rad per elev. | Den innehåller en rad per registrering. |
| Separat RegistreringsID förhindrar dubbla registreringar. | En egen unikhetsregel behövs för kombinationen om den ska vara unik. |

---

**Nästa ämne enligt videon:** Normalisering.
