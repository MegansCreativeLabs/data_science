# Lektion 03 – Normalisering i praktiken

> **Kurs:** SQL och relationsdatabaser · Lektion 1.3  
> **Underlag:** Hans kursvideo och tillhörande kursmaterial. Kursportalens förtydliganden och korrigeringar av normalformerna har företräde. Pedagogiska tillägg markeras som **Förklaring** eller **Komplettering**.  
> **Föreslagen placering i GitHub:** `data_science/sql/03_normalization.md`

**Kursvideo:** [Normalisering i praktiken – Hans (ca 36 min)](https://www.youtube.com/watch?v=3_GD2X6UAV0)  
**Föregående lektion:** [02 – Nycklar och relationer](02_keys_and_relationships.md)

## 1. Vad är normalisering?

**Normalisering (normalization)** är ett sätt att strukturera en relationsdatabas för att minska onödig dubbellagring (**redundancy**) och undvika inkonsekvenser och problem när data ändras.

I föregående lektion lärde vi oss **hur** vi kopplar ihop tabeller med primärnycklar och främmande nycklar. Nu undersöker vi **varför** vi ibland behöver dela upp information i flera tabeller.

De tre normalformerna bygger vidare på varandra:

```text
1NF → 2NF → 3NF

Enskilda     Hela           Inget transitivt
värden       nyckeln        beroende
```

| Normalform | Vilket problem undersöker vi? | Fråga att ställa |
|---|---|---|
| **1NF** | Listor eller upprepade grupper i fält och radstruktur. | Innehåller fältet flera separata värden som borde vara egna förekomster? |
| **2NF** | Partiella beroenden av en sammansatt kandidatnyckel. | Bestäms attributet av hela nyckelkombinationen eller bara en del? |
| **3NF** | Transitiva beroenden i vårt kursfall. | Bestäms attributet via ett annat attribut utanför nyckeln? |

Vi börjar med att förstå problemen som normaliseringen försöker lösa och följer sedan samma kursregistreringar genom de tre normalformerna.

---

## 2. Varför vill vi undvika onödig dubbellagring?

Vi fortsätter med exemplet Elever, Kurser och Kursregistreringar från lektion 02. Anta att elever, kurser och lärare först registreras tillsammans i en enda tabell.

**Kursregistreringar – allt i samma tabell**

| ElevID | Elevnamn | KursID | Kursnamn | LärarID | Lärarnamn |
|---|---|---|---|---|---|
| E1 | Anna | K1 | Matematik | L1 | Maria |
| E1 | Anna | K2 | Programmering | L1 | Maria |
| E2 | Björn | K1 | Matematik | L1 | Maria |
| E3 | Cecilia | K2 | Programmering | L1 | Maria |

Varje rad beskriver en kursregistrering. Trots det lagras även information om själva eleven, kursen och läraren i varje registrering.

Anna förekommer på två rader. Matematik och Programmering förekommer på flera rader. Läraren Maria förekommer på alla fyra rader.

Detta skapar tre klassiska typer av problem, så kallade **anomalier (anomalies)**.

### 2.1 Update anomaly – uppdateringsproblem

Anta att Maria byter namn till Maria Lind.

| ElevID | KursID | LärarID | Lärarnamn |
|---|---|---|---|
| E1 | K1 | L1 | Maria Lind |
| E1 | K2 | L1 | Maria Lind |
| E2 | K1 | L1 | **Maria** |
| E3 | K2 | L1 | Maria Lind |

En rad blev inte uppdaterad. Databasen ger nu två olika besked om samma lärare.

```text
L1 → Maria Lind
L1 → Maria        ← inkonsekvent information
```

Problemet är inte bara att uppgiften är upprepad. Det verkliga problemet är att samma faktauppgift måste hållas synkroniserad på flera ställen.

### 2.2 Insertion anomaly – insättningsproblem

Skolan öppnar kursen K3, Statistik, innan någon elev har anmält sig.

| ElevID | Elevnamn | KursID | Kursnamn |
|---|---|---|---|
| ? | ? | K3 | Statistik |

Om varje rad måste identifiera en elevs kursregistrering kan kursen inte registreras självständigt utan exempelvis en påhittad elev eller saknade nyckelvärden.

Vi behöver kunna registrera en kurs även när den ännu har noll deltagare.

### 2.3 Deletion anomaly – borttagningsproblem

Anta att alla elever på K2 avregistreras.

Om vi tar bort de två sista registreringarna för K2 kan även följande uppgifter försvinna:

- Att kurs K2 finns.
- Att kursen heter Programmering.
- Vilken lärare som ansvarar för kursen.

Vi ville ta bort **registreringar**, inte kursen.

**Förklaring:** När flera olika typer av fakta lagras på samma detaljnivå blir operationer som egentligen handlar om en sak också beroende av andra saker.

---

## 3. Funktionella beroenden (Functional Dependencies)

För att förstå 2NF och 3NF behöver vi först förstå vad ett beroende innebär.

Ett **funktionellt beroende** betyder att ett värde eller en kombination av värden bestämmer ett annat värde enligt datamodellens regler.

Det skrivs:

```text
A → B

A bestämmer B.
```

Anta att ElevID identifierar en specifik elev.

```text
ElevID → Elevnamn

E1 → Anna
E2 → Björn
E3 → Cecilia
```

Om du vet ElevID kan du slå upp rätt elevnamn. Två elever kan däremot heta Anna, så Elevnamn behöver inte bestämma ElevID.

```text
E1 → Anna
E4 → Anna

Anna → E1 eller E4   (inte ett entydigt beroende)
```

Ett funktionellt beroende är en regel för vilka fakta som hör ihop i modellen, inte bara ett mönster som råkar finnas i ett litet stickprov.

### 3.1 Tre olika slags beroenden

Vi antar att en elev får registreras högst en gång på varje kurs, och att varje kurs i modellen har exakt en ansvarig lärare.

| Beroende | Betydelse |
|---|---|
| ElevID → Elevnamn | Elevens ID bestämmer namnet. |
| KursID → Kursnamn | Kursens ID bestämmer kursnamnet. |
| KursID → LärarID | Kursens ID bestämmer ansvarig lärare. |
| LärarID → Lärarnamn | Lärarens ID bestämmer lärarens namn. |
| (ElevID, KursID) → Registreringsdatum | Kombinationen identifierar registreringens datum. |

Sista exemplet är ett **fullständigt funktionellt beroende** om registreringsdatumet hör till hela kombinationen och inte kan härledas från enbart ElevID eller enbart KursID.

**Viktigt:** När vi modellerar att ElevID bestämmer Elevnamn betyder det att ett elev-ID hör till ett namn vid ett givet tillfälle. Namnet får fortfarande ändras över tid.

---

## 4. Första normalformen – 1NF (First Normal Form)

### 4.1 Grundregeln

Varje fält ska innehålla ett enskilt värde i sitt avsedda sammanhang, inte en lista med flera separata värden. Varje rad ska också kunna identifieras entydigt med en nyckel.

Tänk att vi först sparar kursregistreringarna så här:

**Elever med kurser i samma fält**

| ElevID (PK) | Elevnamn | Kurser |
|---|---|---|
| E1 | Anna | K1, K2 |
| E2 | Björn | K1 |
| E3 | Cecilia | K2 |

E1 har flera värden i kolumnen Kurser. Det blir svårt att exempelvis:

- söka efter en viss kursregistrering,
- registrera datum för varje kurs,
- förhindra dubbla registreringar,
- definiera en främmande nyckel som kontrollerar varje kurs-ID.

### 4.2 Alternativ som inte löser grundproblemet

| ElevID | Elevnamn | Kurs1 | Kurs2 | Kurs3 |
|---|---|---|---|---|
| E1 | Anna | K1 | K2 | NULL |
| E2 | Björn | K1 | NULL | NULL |
| E3 | Cecilia | K2 | NULL | NULL |

Vi har gjort värdena separata, men skapat en **återkommande grupp** av kolumner. Vad händer om Anna börjar en fjärde kurs?

Vi behöver ännu en kolumn och ändrad kod. Strukturen bygger på ett godtyckligt maxantal.

**Förtydligande:** Att lägga till en kolumn kräver inte generellt att all data i tabellen raderas. SQL Server stöder schemaändringar, men en ny kolumn kan ändå kräva ändringar i applikationer och frågor.

**Förtydligande:** Kursportalen behandlar återkommande grupper och flervärdiga fält inom 1NF och den grundläggande tabellstrukturen. Det är inte den formella definitionen av 2NF, även om videon tar upp återkommande kolumner i sin genomgång av 2NF.

### 4.3 En rad per registrering

Vi låter varje rad beskriva en elevs registrering på en viss kurs.

**Kursregistreringar – 1NF**

| ElevID (PK-del) | KursID (PK-del) | Elevnamn | Kursnamn | LärarID | Lärarnamn | Registreringsdatum |
|---|---|---|---|---|---|---|
| E1 | K1 | Anna | Matematik | L1 | Maria | 2026-11-02 |
| E1 | K2 | Anna | Programmering | L1 | Maria | 2026-11-05 |
| E2 | K1 | Björn | Matematik | L1 | Maria | 2026-11-03 |
| E3 | K2 | Cecilia | Programmering | L1 | Maria | 2026-11-04 |

**Sammansatt primärnyckel:** (ElevID, KursID).

```text
Före: E1 → [K1, K2]

Efter:
 E1 → K1
 E1 → K2
```

Nu kan vi lägga till fler registreringar som nya rader utan att ändra tabellens struktur.

Tabellen uppfyller grundidén i 1NF, men den innehåller fortfarande upprepade elevnamn, kursnamn och lärarnamn. Därför behöver vi nästa normalform.

### 4.4 Måste alla texter delas upp?

Nej. Ett fullständigt namn som Anna Andersson kan vara ett enda textvärde om modellen behöver just det fullständiga namnet.

| Fält | Värde | Kommentar |
|---|---|---|
| Namn | Anna Andersson | Kan vara ett enskilt namn som textvärde. |
| Förnamn | Anna | Separat attribut om vi behöver hantera förnamn. |
| Efternamn | Andersson | Separat attribut om vi behöver sortera eller söka på efternamn. |
| Telefonnummer | 070-XXX XX XX, 073-XXX XX XX | Två separata telefonnummer i samma fält – olämpligt som lista. |

Även adresser kan delas upp i exempelvis gatunamn, gatunummer, postnummer och ort när verksamheten behöver hantera dessa delar var för sig.

Valet av attribut ska utgå från vilka fakta och funktioner som behövs. Ett textfält är inte automatiskt flervärdigt bara för att det består av flera ord.

---

## 5. Andra normalformen – 2NF (Second Normal Form)

### 5.1 Grundregeln

Tabellen ska uppfylla 1NF. I det enkla fallet med en enda sammansatt kandidatnyckel ska varje attribut utanför nyckeln vara funktionellt beroende av **hela** nyckeln, inte bara en del av den.

Detta är särskilt viktigt för tabeller med **sammansatta nycklar (composite keys)**.

### 5.2 Hitta de partiella beroendena

Titta på en rad i vår 1NF-tabell:

| ElevID (PK-del) | KursID (PK-del) | Elevnamn | Kursnamn | Registreringsdatum |
|---|---|---|---|---|
| E1 | K1 | Anna | Matematik | 2026-11-02 |

Vilken del av primärnyckeln behöver vi för att förstå de olika attributen?

```text
ElevID ─────────────────→ Elevnamn
KursID ─────────────────→ Kursnamn
KursID ─────────────────→ LärarID, Lärarnamn

(ElevID, KursID) ────────→ Registreringsdatum
```

Elevnamn hör bara till ElevID. Vi behöver inte känna till kursen för att veta elevens namn.

Kursnamn, LärarID och (i den här modellen) Lärarnamn hör till KursID. Vi behöver inte känna till eleven för att veta kursens namn eller lärare.

Registreringsdatum hör däremot till en specifik elevs registrering på en specifik kurs.

| Attribut | Bestäms av | Partiellt beroende av registreringens nyckel? |
|---|---|---|
| Elevnamn | ElevID | Ja |
| Kursnamn | KursID | Ja |
| LärarID | KursID | Ja |
| Lärarnamn | KursID | Ja |
| Registreringsdatum | (ElevID, KursID) | Nej |

Ett **partiellt beroende (partial dependency)** innebär att ett attribut utanför nyckeln kan bestämmas av bara en del av en sammansatt kandidatnyckel.

### 5.3 Lösningen – flytta fakta till rätt tabell

**Elever**

| ElevID (PK) | Elevnamn |
|---|---|
| E1 | Anna |
| E2 | Björn |
| E3 | Cecilia |

En rad = en elev.

**Kurser**

| KursID (PK) | Kursnamn | LärarID | Lärarnamn |
|---|---|---|---|
| K1 | Matematik | L1 | Maria |
| K2 | Programmering | L1 | Maria |

En rad = en kurs.

**Kursregistreringar**

| ElevID (PK, FK) | KursID (PK, FK) | Registreringsdatum |
|---|---|---|
| E1 | K1 | 2026-11-02 |
| E1 | K2 | 2026-11-05 |
| E2 | K1 | 2026-11-03 |
| E3 | K2 | 2026-11-04 |

En rad = en kursregistrering.

```text
                    KURSREGISTRERINGAR
                   ┌─────────────────────┐
ELEVER             │ ElevID (PK, FK)     │              KURSER
┌───────────────┐  │ KursID (PK, FK)     │  ┌─────────────────┐
│ ElevID (PK)   │◄─┤ Registreringsdatum  ├─►│ KursID (PK)     │
│ Elevnamn      │  └─────────────────────┘  │ Kursnamn        │
└───────────────┘                           │ LärarID         │
                                            │ Lärarnamn       │
                                            └─────────────────┘
```

Elevnamnet sparas nu en gång per elev. Kursnamnet sparas en gång per kurs. Vi kan registrera nya kurser utan att en elev behöver finnas på varje kurs.

Registreringsdatum stannar i Kursregistreringar eftersom det beskriver just relationen mellan en elev och en kurs.

### 5.4 Varför löser inte ett nytt ID problemet automatiskt?

Anta att vi i den stora tabellen lägger till RegistreringsID som primärnyckel.

| RegistreringsID (PK) | ElevID | KursID | Elevnamn | Kursnamn |
|---|---|---|---|---|
| R001 | E1 | K1 | Anna | Matematik |
| R002 | E1 | K2 | Anna | Programmering |

Anna är fortfarande dubbellagrad. Ett unikt rad-ID gör inte att informationen om själva eleven plötsligt hör till registreringen.

**Komplettering – mer exakt definition:** 2NF bedöms utifrån samtliga kandidatnycklar, alltså alla minimala attributkombinationer som enligt modellen entydigt identifierar en rad. Om (ElevID, KursID) fortfarande är en kandidatnyckel förblir de partiella beroendena relevanta, även om RegistreringsID väljs som PK. Om modellen enbart har enkla kandidatnycklar finns inga partiella nyckelberoenden av detta slag, men andra normaliseringsproblem kan fortfarande finnas.

---

## 6. Tredje normalformen – 3NF (Third Normal Form)

### 6.1 Grundregeln

Tabellen ska uppfylla 2NF. I vårt enkla kursfall ska attribut utanför nyckeln inte vara beroende av nyckeln **via ett annat attribut utanför nyckeln**.

Ett sådant beroende kallas ett **transitivt beroende (transitive dependency)**.

### 6.2 Hitta det transitiva beroendet

Vi tittar nu på tabellen Kurser efter 2NF:

| KursID (PK) | Kursnamn | LärarID | Lärarnamn |
|---|---|---|---|
| K1 | Matematik | L1 | Maria |
| K2 | Programmering | L1 | Maria |

KursID bestämmer Kursnamn och LärarID, men Lärarnamn bestäms av LärarID.

```text
KursID ────────────────→ Kursnamn
   │
   ▼
LärarID ───────────────→ Lärarnamn
```

Vi kan alltså följa beroendet:

```text
KursID → LärarID → Lärarnamn
```

Detta är problemet: lärarens namn är en egenskap hos läraren, inte ett självständigt kursattribut. Eftersom L1 ansvarar för både K1 och K2 lagras Maria på två kursrader.

### 6.3 Lösningen

**Kurser – 3NF**

| KursID (PK) | Kursnamn | LärarID (FK) |
|---|---|---|
| K1 | Matematik | L1 |
| K2 | Programmering | L1 |

**Lärare**

| LärarID (PK) | Lärarnamn |
|---|---|
| L1 | Maria |

```text
KURSER                              LÄRARE
┌────────────────────┐              ┌─────────────────────┐
│ KursID (PK)        │              │ LärarID (PK)        │
│ Kursnamn           │              │ Lärarnamn           │
│ LärarID (FK)       ├─────────────►│                     │
└────────────────────┘              └─────────────────────┘
```

LärarID är kvar i Kurser som främmande nyckel. Maria behöver nu bara finnas på en lärarrad.

Om Maria byter namn uppdateras lärarraden. När verksamhetssystemet eller en SQL-fråga hämtar kursernas lärarnamn genom relationen kommer båda kurserna att kopplas till samma aktuella namn.

### 6.4 Alla attribut behöver inte vara unika

3NF kräver inte att varje kolumn ensam ska kunna identifiera en rad.

| KursID (PK) | Kursnamn | LärarID |
|---|---|---|
| K1 | Programmering | L1 |
| K4 | Programmering | L2 |

Det är tillåtet att två olika kurser har samma kursnamn om verksamheten tillåter det. KursID identifierar fortfarande varje kurs.

Det relevanta är vilka funktionella beroenden som gäller, inte om ett attribut kan användas som ett unikt namn på entiteten.

**Komplettering – formell definition:** Den mer generella definitionen av 3NF tar hänsyn till alla kandidatnycklar. För varje icke-trivialt funktionellt beroende X → A ska X vara en supernyckel eller A ingå i någon kandidatnyckel. Kursens enklare regel om transitiva beroenden fungerar för våra exempel, men är inte en fullständig definition för mer avancerade modeller.

---

## 7. Hela modellen efter normalisering

Vi har delat den stora kursregistreringstabellen i fyra tabeller och behållit informationens kopplingar.

```mermaid
erDiagram
    ELEVER ||--o{ KURSREGISTRERINGAR : "har"
    KURSER ||--o{ KURSREGISTRERINGAR : "har"
    LARARE ||--o{ KURSER : "ansvarar for"
    ELEVER {
        string ElevID PK
        string Elevnamn
    }
    KURSREGISTRERINGAR {
        string ElevID PK, FK
        string KursID PK, FK
        date Registreringsdatum
    }
    KURSER {
        string KursID PK
        string Kursnamn
        string LararID FK
    }
    LARARE {
        string LararID PK
        string Lararnamn
    }
```

Om Markdown-visaren inte renderar Mermaid:

```text
ELEVER                           LÄRARE
ElevID (PK)                      LärarID (PK)
Elevnamn                         Lärarnamn
    │ 1                              │ 1
    │                                │
    │ N                              │ N
KURSREGISTRERINGAR    N ─── 1    KURSER
ElevID (PK, FK)                  KursID (PK)
KursID (PK, FK)                  Kursnamn
Registreringsdatum               LärarID (FK)
```

### 7.1 Vad representerar varje rad?

| Tabell | En rad representerar | Primärnyckel |
|---|---|---|
| Elever | En elev | ElevID |
| Kurser | En kurs | KursID |
| Lärare | En lärare | LärarID |
| Kursregistreringar | En elevs registrering på en kurs | (ElevID, KursID) |

### 7.2 Hur får vi tillbaka all information?

Vi följer nycklarna.

```text
Kursregistrering (E1, K2)
           │       │
           │       └──→ Kurser.K2 → Programmering
           │                         │
           │                         └→ LärarID L1
           │                                │
           └→ Elever.E1 → Anna             └→ Lärare.L1 → Maria
```

Den ursprungliga informationen går att återskapa genom att koppla registreringen till rätt elev, kurs och lärare. Det är vad vi senare använder `JOIN` till.

| Elevnamn | Kursnamn | Lärarnamn | Registreringsdatum |
|---|---|---|---|
| Anna | Programmering | Maria | 2026-11-05 |

**Komplettering – förlustfri uppdelning (lossless decomposition):** En korrekt normalisering ska inte förlora den information som behövs för att rekonstruera de ursprungliga sammanhängande fakta. Nycklarna och beroendena är centrala för att uppdelningen ska fungera utan felaktiga extra kombinationer.

### 7.3 Förhandsvisning av JOIN i SQL Server

Om tabellerna har skapats enligt modellen skulle följande T-SQL-fråga kunna visa fullständiga kursregistreringar:

```sql
SELECT
    e.Elevnamn,
    k.Kursnamn,
    l.Lararnamn,
    r.Registreringsdatum
FROM Kursregistreringar AS r
INNER JOIN Elever AS e
    ON r.ElevID = e.ElevID
INNER JOIN Kurser AS k
    ON r.KursID = k.KursID
INNER JOIN Larare AS l
    ON k.LararID = l.LararID;
```

I detta kodexempel används ASCII-namnen `Larare`, `LararID` och `Lararnamn` för lärartabellen och dess kolumner, motsvarande Lärare, LärarID och Lärarnamn i de pedagogiska tabellerna.

Vi börjar i registreringstabellen och följer respektive ID till de andra tabellerna. Vi ska inte memorera syntaxen ännu; avsikten är att se hur nycklar gör den normaliserade datan användbar.

---

## 8. Praktiskt videoexempel – kunder och telefonnummer

Hans visar i videon hur en kundtabell kan behöva hantera flera telefonnummer.

### 8.1 Före uppdelning

**Customers**

| CustomerID (PK) | Name | Phone1 | Phone2 | Phone3 |
|---|---|---|---|---|
| C1 | Alex | TEL-A | TEL-B | TEL-C |
| C2 | Sam | TEL-D | NULL | NULL |

Telefonnumren är illustrativa etiketter, inte verkliga telefonnummer.

Problemet är att det finns ett förutbestämt antal telefonkolumner. En fjärde telefon behöver en ny kolumn. När vi vill söka efter ett nummer måste vi kontrollera flera kolumner.

### 8.2 Efter uppdelning

**Customers**

| CustomerID (PK) | Name |
|---|---|
| C1 | Alex |
| C2 | Sam |

**CustomerPhoneNumbers**

| CustomerID (PK, FK) | PhoneNumber (PK) | PhoneType |
|---|---|---|
| C1 | TEL-A | Mobile |
| C1 | TEL-B | Work |
| C1 | TEL-C | Home |
| C2 | TEL-D | Mobile |

Här antar vi att en kund bara får registrera ett visst telefonnummer en gång och att telefonnumret har en typ för just den kunden.

**Sammansatt primärnyckel:** (CustomerID, PhoneNumber).

- CustomerID kan upprepas eftersom kunden får ha flera nummer.
- PhoneNumber kan i denna modell förekomma för flera kunder, exempelvis ett gemensamt företagsnummer.
- Hela kombinationen får inte upprepas.

```text
CUSTOMERS (1) ──────────────────── (N) CUSTOMERPHONENUMBERS
CustomerID (PK)                       CustomerID (PK, FK)
Name                                  PhoneNumber (PK)
                                      PhoneType
```

Om Alex skaffar ett fjärde nummer lägger vi till en rad, inte en ny kolumn.

Om tabellen i stället hade ett separat PhoneID som PK skulle vi också kunna definiera `UNIQUE (CustomerID, PhoneNumber)` för att upprätthålla samma verksamhetsregel.

**Komplettering:** I verkliga system lagras telefonnummer vanligen som text snarare än som numeriska beräkningsvärden. Det gör att exempelvis ledande nollor och landskoder kan bevaras. En enhetlig representation kan också göra dublettkontroller mer tillförlitliga.

---

## 9. Praktiskt videoexempel – kunder och adresser

### 9.1 När varje kund har en adress

Anta att flera kunder kan bo på samma adress.

**Addresses**

| AddressID (PK) | StreetName | StreetNumber | City |
|---|---|---|---|
| A1 | Exempelgatan | 10 | Exempelstad |
| A2 | Testgatan | 20 | Teststad |

**Customers**

| CustomerID (PK) | Name | AddressID (FK) |
|---|---|---|
| C1 | Alex | A1 |
| C2 | Sam | A1 |
| C3 | Kim | A2 |

En adress kan höra ihop med flera kunder. Om adressinformationen ska representera en gemensam adress som en egen entitet kan vi då registrera den separat.

```text
Addresses (1) ──────────── (N) Customers
AddressID (PK)                 CustomerID (PK)
StreetName                     Name
StreetNumber                   AddressID (FK)
City
```

**Förtydligande:** Adresskolumner i en kundtabell är inte automatiskt ett brott mot 3NF. Det beror på vilka funktionella beroenden och verksamhetsregler som gäller. Om en kund har en adress som registreras som kundens egen uppgift kan den i vissa modeller ligga i kundtabellen utan att bryta mot 3NF.

### 9.2 När en kund får ha flera adresser

Hans visar även hur modellen kan utökas.

**CustomerAddresses**

| CustomerID (PK, FK) | AddressID (PK, FK) |
|---|---|
| C1 | A1 |
| C1 | A2 |
| C2 | A1 |

```text
Customers (1) ─── (N) CustomerAddresses (N) ─── (1) Addresses
```

En kund kan ha flera adresser, och samma adress kan vara associerad med flera kunder. Om en adress får ha flera roller för en och samma kund, exempelvis både fakturerings- och leveransadress, kan modellen också behöva inkludera adressrollen i sin unikhetsregel.

### 9.3 Ett unikt AddressID gör inte adressinformationen automatiskt unik

| AddressID (PK) | StreetName | StreetNumber | City |
|---|---|---|---|
| A1 | Exempelgatan | 10 | Exempelstad |
| A3 | Exempelgatan | 10 | Exempelstad |

Primärnyckeln skiljer raderna åt, men övriga attribut beskriver till synes samma adress.

Om verksamheten vill förhindra samma adressförekomst flera gånger behöver den definiera en lämplig unikhetsregel för de attribut som faktiskt identifierar adressen. Exempelvis kan land, postnummer, gatunamn, nummer och lägenhetsuppgifter behövas. Exakt vilka fält som är tillräckliga beror på modellen.

---

## 10. Normalisering och val av nyckel

Hans jämför e-postadresser med separata kund-ID.

En **naturlig nyckel (natural key)** kommer från verksamhetens egna uppgifter, exempelvis ett artikelnummer eller en e-postadress som enligt verksamhetens regler är unik.

En **surrogatnyckel (surrogate key)** är en särskild identifierare som införs i modellen, exempelvis ett internt CustomerID.

| Val | Fördel | Att tänka på |
|---|---|---|
| E-postadress som kundens nyckel | Kan identifiera kunden om den verkligen är unik och obligatorisk | E-postadressen kan ändras och delas av flera personer beroende på verksamheten |
| Separat CustomerID | Kan vara stabilt även om kundens e-postadress ändras | Identifierar raden, men förhindrar inte automatiskt dubbla kunduppgifter |

Ett vanligt val är att CustomerID är primärnyckeln och att e-postadressen får en separat unikhetsregel om systemet kräver det.

**Förtydligande:** En e-postadress som används som nyckel är inte tekniskt omöjlig att ändra, men referenser måste hanteras korrekt. En stabil surrogatnyckel undviker ofta behovet av att ändra alla kopplingar när e-postadressen byts.

---

## 11. Normalisering, prestanda och datanalys

Normalisering handlar i första hand om datans logiska struktur, integritet och möjligheten att hantera förändringar.

| Normaliserad struktur | Mer sammanställd struktur |
|---|---|
| Fakta lagras oftare på sin naturliga detaljnivå. | Flera fakta kan upprepas i en bred tabell. |
| Uppdateringar kan bli enklare att hålla konsekventa. | Data kan vara färdig att läsa i en rapport. |
| Återkommande information hämtas ofta via JOIN. | Vissa rapportfrågor kan behöva färre JOINs. |

Mer normalisering betyder inte automatiskt snabbare frågor. Prestanda påverkas bland annat av index, frågornas utformning, datamängd, lagring och exekveringsplaner.

**Denormalisering (denormalization)** betyder att man medvetet inför viss redundant eller förberäknad data, exempelvis för att effektivisera rapportering. Det behöver ske kontrollerat så att det fortfarande går att förstå hur data uppdateras och var auktoritativa fakta finns.

### 11.1 Koppling till AdventureWorks

I en försäljningsmodell kan kunddata, beställningar, orderrader och produkter ligga i olika tabeller.

Om en order innehåller flera produkter behöver orderinformationen inte upprepas som separata självständiga fakta för varje orderrad.

```text
Kund (1) ── (N) Beställning (1) ── (N) Orderrad (N) ── (1) Produkt
```

När en analytiker sedan hämtar orderrader och orderinformation med JOIN kan ett order-ID förekomma i flera resultatrader. Det är en följd av resultatets detaljnivå, inte automatiskt ett problem med normalisering.

Vid historisk försäljning är det också viktigt att behålla det pris som faktiskt gällde när ordern registrerades. Ett sparat orderpris kan därför vara ett eget historiskt faktavärde, även om produkttabellen har ett aktuellt pris som ändras över tid.

---

## 12. Vanliga missförstånd

| Missuppfattning | Korrekt förståelse |
|---|---|
| Alla namn måste delas upp för 1NF. | Ett fullständigt namn kan vara ett atomärt värde i modellens sammanhang. |
| 2NF betyder bara att man inte får ha Phone1, Phone2 och Phone3. | 2NF handlar om partiella nyckelberoenden. Återkommande grupper är en tidigare struktureringsfråga. |
| Varje kolumn måste vara unik i 3NF. | 3NF handlar om funktionella beroenden, inte generell unikhet för varje attribut. |
| En ny ID-kolumn löser alla problem. | Surrogatnycklar kan förenkla identifiering, men beroenden och verksamhetsregler återstår. |
| Samma FK på flera rader är onödig dubbellagring. | Upprepade FK-värden kan vara nödvändiga för att representera verkliga relationer. |
| Ju fler tabeller, desto bättre och snabbare databas. | Utgå från fakta, funktionella beroenden och användningsbehov. Prestanda är en separat fråga. |
| Normalisering gör att data alltid är rätt. | Databasens struktur underlättar konsekvens, men uppgifternas kvalitet och verksamhetsregler behöver fortfarande granskas. |
