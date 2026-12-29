# Lektion 01 – Databaser i verksamhet och analys

> **Kurs:** SQL och relationsdatabaser · Lektion 1.1  
> **Underlag:** Emils kursvideo och tillhörande kursmaterial. Pedagogiska tillägg markeras som **Förklaring** eller **Komplettering**.  
> **Föreslagen placering i GitHub:** `data_science/sql/01_databases_in_business_and_analysis.md`

**Kursvideo:** [Databaser i verksamhet och analys – Emil (ca 22 min)](https://www.youtube.com/watch?v=TTkIfzGlLwQ)

## Vad ska du lära dig?

Efter lektionen ska du kunna:

- Förstå vad data, information och en databas är.
- Förklara tabell, rad, kolumn och värde med ett konkret exempel.
- Skilja mellan entitet, entitetstyp och attribut.
- Förklara varför organisationer använder databaser och SQL.
- Skilja ett observerat analysresultat från en tolkning som kräver mer underlag.

Du behöver ännu inte kunna skriva SQL eller installera något. Målet är att förstå **vad datan representerar** innan du börjar hämta och analysera den.

---

## 1. Data, kontext och information

### 1.1 Vad är data?

**Data** är registrerade uppgifter eller värden.

| Typ av data | Exempel | Vad kan värdet beskriva? |
|---|---|---|
| Tal | 42 | Ålder, temperatur, antal produkter |
| Text | Alex | Namn på en medlem |
| Datum | 2026-12-03 | Datum för ett lån |
| Tid | 14:30 | Tidpunkt för en händelse |
| Händelse | Inloggad | Någon har loggat in i ett system |

Titta på värdena:

```text
28    35    42    29
```

Utan kontext vet vi inte om de beskriver ålder, poäng, temperatur eller något helt annat.

Om vi får veta att värdena beskriver åldern på fyra kunder blir de användbara. Men vi behöver fortfarande veta vilka kunder som ingår, varför de valdes och när uppgifterna registrerades innan vi kan dra slutsatser om alla våra kunder.

### 1.2 Från data till insikt

Emil sammanfattar sambandet så här:

```text
DATA          + KONTEXT             = INFORMATION
28, 35, 42, 29  Ålder i år för kunder  Kundernas registrerade åldrar

INFORMATION  → ANALYS → INSIKT → BESLUT
```

**Förklaring:** Strukturen i databasen hjälper oss att förstå vad varje värde betyder. Analys kan sedan hjälpa oss att hitta mönster, men ett mönster behöver tolkas i sitt sammanhang.

---

## 2. Vad är en databas?

En **databas (database)** är en organiserad samling data. En verksamhet kan exempelvis spara information om kunder, produkter, försäljning och leveranser.

En **databashanterare (Database Management System, DBMS)** är programvaran som hanterar databasen och exempelvis gör det möjligt att:

- spara och hämta uppgifter,
- uppdatera uppgifter,
- kontrollera regler för värden och relationer,
- hantera flera användare och system,
- styra behörigheter,
- hantera transaktioner och återställning.

### 2.1 Biblioteksmetaforen

Tänk dig ett bibliotek med tusentals böcker. Om alla böcker ligger i en enda hög blir det svårt att hitta en specifik bok. Hyllor, kategorier och kataloger ger struktur.

| Bibliotek | Databasmotsvarighet |
|---|---|
| Bibliotekets organiserade samling | Databas |
| Hyllor med en viss typ av böcker | Tabeller med samma typ av uppgifter |
| Katalog och identifierare | Hjälp för att hitta och identifiera data |
| Bibliotekarie och bibliotekssystem | Programvaran och funktionerna som hanterar data |

Metaforen illustrerar organisationen. **Nycklar** identifierar rader eller skapar tillförlitliga hänvisningar, medan **index** kan hjälpa databashanteraren att hitta uppgifter effektivt. De två begreppen är inte samma sak.

### 2.2 Varför väljer en verksamhet en databas?

| Behov | Vad databashanteraren kan bidra med |
|---|---|
| Effektiv informationshantering | Sökning, filtrering och kombination av data |
| Dataintegritet | Regler mot otillåtna dubletter, saknade värden och ogiltiga hänvisningar |
| Säkerhet | Olika användare kan få olika läs- och ändringsbehörigheter |
| Samtidig åtkomst | Flera användare och applikationer kan arbeta med gemensamma data |
| Tillförlitliga ändringar | Transaktioner kan göra att flera sammanhörande ändringar genomförs tillsammans eller återställs |

**Viktigt:** Databasregler garanterar inte att uppgifterna är sanna. Ett datum kan följa datatypen och ändå vara fel datum.

### 2.3 Databas eller Excel?

| Kalkylark, exempelvis Excel | Relationsdatabas |
|---|---|
| Praktiskt för mindre datamaterial, manuella beräkningar och rapporter. | Praktiskt för strukturerade data som används av flera system. |
| Kan stödja samredigering. | Ger mer specialiserat stöd för samtidiga ändringar och transaktioner. |
| Har möjligheter till dataverifiering. | Kan upprätthålla databasregler och relationer mellan tabeller. |
| Passar bra för snabb utforskning. | Passar bra för återkommande datauttag och strukturerad lagring. |

**Förklaring:** Databaser ersätter inte nödvändigtvis Excel eller Python. Verktygen används ofta tillsammans.

---

## 3. Relationsdatabaser

En **relationsdatabas (relational database)** organiserar data i tabeller som kan kopplas samman.

Exempel på vanliga relationsdatabashanterare:

- Microsoft SQL Server – används i kursen.
- PostgreSQL.
- MySQL.
- SQLite.

### 3.1 Tabell, rad, kolumn och värde

Vi använder lektionens biblioteksexempel. Tabellen nedan är en **pedagogisk rekonstruktion** utifrån kursbeskrivningen; den ursprungliga bildens fullständiga innehåll är inte tillgängligt i underlaget. De övriga ID-värdena är valda för att demonstrera begreppen.

**Utlåningar**

| LånID | BokID | MedlemID | Lånedatum |
|---|---|---|---|
| L001 | B101 | M21 | 2026-11-30 |
| L002 | B102 | M22 | 2026-11-30 |
| L003 | B101 | M31 | 2026-12-03 |
| L004 | B103 | M21 | 2026-12-03 |

- **Tabell (table):** Utlåningar – samlar data om utlåningstillfällen.
- **Rad (row/record):** L003 – en specifik utlåning.
- **Kolumn (column):** Lånedatum – en egenskap som registreras för utlåningarna.
- **Värde (value):** 2026-12-03 – datumet för exempelvis L003.

```text
                          kolumn / attribut
                                 ↓
LånID    BokID    MedlemID    Lånedatum
───────────────────────────────────────
L003     B101     M31         2026-12-03   ← en specifik rad/post
                              └───────┘
                                värde
```

Läs raden från vänster till höger: medlem M31 lånade bokexemplar B101 den 3 december 2026.

### 3.2 Vad representerar en rad?

Detta är en av de viktigaste frågorna i hela SQL-kursen.

En rad i tabellen Utlåningar representerar **ett utlåningstillfälle**, inte en unik bok och inte en unik medlem.

| Fråga | Svar i exempeltabellen |
|---|---:|
| Antal rader | 4 |
| Antal utlåningar | 4 |
| Antal olika bokexemplar | 3 |
| Antal olika medlemmar i tabellen | 3 |
| Antal gånger B101 lånats | 2 |

B101 förekommer två gånger eftersom samma bokexemplar kan lånas flera gånger. Upprepade värden betyder inte automatiskt att datan innehåller felaktiga dubletter.

**Komplettering – detaljnivå (grain):** Analytiker använder ofta begreppet *grain* för att beskriva vad en rad representerar. En tabell kan exempelvis innehålla en rad per kund, en rad per order eller en rad per produkt i en order. När du räknar rader måste du veta vilken av dessa enheter du räknar.

---

## 4. Entiteter och attribut

När vi planerar en databas behöver vi först bestämma **vad** vi vill lagra information om och **vilka egenskaper** vi vill spara.

I biblioteket behöver vi exempelvis information om medlemmar, bokexemplar och utlåningar.

### 4.1 Entitet (Entity)

En **entitet** är något som vi vill hålla reda på i databasen. Det kan vara en person, ett föremål, en plats eller en händelse.

Vi skiljer mellan två begrepp:

- **Entitetstyp (entity type):** En kategori av liknande entiteter, exempelvis Medlem.
- **Entitetsförekomst (entity instance):** En specifik entitet inom kategorin, exempelvis medlem M31.

Tänk på entitetstypen som en mall för vilken sorts information vi ska lagra. Entitetsförekomsten är däremot en enskild medlem, ett enskilt bokexemplar eller ett enskilt utlåningstillfälle.

### 4.2 Attribut (Attribute)

Ett **attribut** är en egenskap som beskriver en entitet.

För en medlem kan vi exempelvis behöva spara medlemsnummer, namn och ort.

Ett **attributvärde (attribute value)** är den faktiska informationen för en viss entitetsförekomst. För medlem M31 har attributet Namn exempelvis värdet Alex.

### 4.3 Från begrepp till tabell

Vi använder samma medlemmar som i nästa avsnitt om relationer mellan tabeller.

**Medlemmar**

| MedlemID | Namn |
|---|---|
| M21 | Alex |
| M22 | Sam |
| M31 | Alex |

```text
MEDLEMMAR                             ← entitetstyp (tabell)

MedlemID           Namn               ← attribut (kolumner)
─────────────────────────
M21                Alex
M22                Sam
M31                Alex               ← entitetsförekomst (rad)
                   └──┘
             attributvärde (cellens innehåll)
```

Så här hänger begreppen inom databasmodellering ihop med de begrepp vi redan känner igen från en tabell:

| Begrepp | Representation i en enkel tabellmodell | Biblioteksexempel |
|---|---|---|
| Entitetstyp | Tabell | Medlemmar |
| Entitetsförekomst | Rad | Medlem M31 |
| Attribut | Kolumn | Namn |
| Attributvärde | Värde i en cell | Alex |

**Förklaring:** M21 och M31 har samma namn, men representerar två olika entitetsförekomster. Medlemsnumret identifierar vilken medlem vi menar.

### 4.4 Från verkligheten till en databas

När biblioteket ska planera sin databas börjar vi med tre entitetstyper: Medlem, Bokexemplar och Utlåning. Under varje entitetstyp listar vi vilka attribut som kan behövas.

```text
MEDLEM          BOKEXEMPLAR          UTLÅNING
  │                 │                    │
  ├─ MedlemID       ├─ BokID             ├─ LånID
  ├─ Namn           ├─ Titel             ├─ MedlemID
  └─ Ort            └─ Författare        ├─ BokID
                                         └─ Lånedatum
```

- Medlem beskriver en person.
- Bokexemplar beskriver ett specifikt exemplar av en bok.
- Utlåning beskriver en händelse där en medlem lånar ett bokexemplar.

I en enkel tabellmodell motsvarar en entitetstyp ofta en tabell. Även händelser och kopplingar kan representeras av egna tabeller.

### 4.5 Varför behöver vi dessa begrepp?

Innan vi börjar skapa tabeller i SQL behöver vi identifiera:

1. **Vad behöver vi lagra information om?** → Entitetstyper.
2. **Vilka egenskaper behöver vi spara?** → Attribut.
3. **Hur hör entitetstyperna ihop?** → Relationer.

Detta är grunden för databasmodellering. I nästa avsnitt tittar vi på hur vi kan koppla samman medlemmar och utlåningar med hjälp av deras ID-värden.

---

## 5. Relationer mellan tabeller – första introduktionen

Anta att vi har två tabeller:

**Medlemmar**

| MedlemID | Namn |
|---|---|
| M21 | Alex |
| M22 | Sam |
| M31 | Alex |

**Utlåningar**

| LånID | MedlemID | BokID |
|---|---|---|
| L001 | M21 | B101 |
| L002 | M22 | B102 |
| L003 | M31 | B101 |
| L004 | M21 | B103 |

Om vi vill ta reda på vem som gjorde L003, läser vi MedlemID i Utlåningar och hittar samma ID i Medlemmar.

```text
UTLÅNINGAR                     MEDLEMMAR
L003  M31  B101  ────────────→  M31  Alex
```

M21 och M31 heter båda Alex, men är olika personer. ID-värdet gör det möjligt att identifiera rätt person.

Det är detta som blir centralt i nästa lektion om **primärnycklar, främmande nycklar och relationer**.

---

## 6. Databaser i verkliga verksamheter

| Verksamhet | Exempel på lagrad data | Möjlig fråga till datan |
|---|---|---|
| HR | Anställda, arbetstid, avdelningar | Hur många anställda finns per avdelning? |
| CRM (kundrelationssystem) | Kunder, kontakter, ärenden | Vilka kunder har öppna ärenden? |
| Ekonomi | Fakturor, betalningar | Vilka fakturor är obetalda? |
| E-handel | Produkter, lager, beställningar | Hur mycket har vi sålt per produkt? |
| Streaming | Visningshistorik, filmer | Vilka filmer ses oftast? |
| Sociala medier | Användare, inlägg, reaktioner | Hur många reaktioner får olika typer av inlägg? |
| Bibliotek | Medlemmar, exemplar, utlåningar | Hur många lån gjordes per månad? |

Samma data kan användas både för det dagliga arbetet och för analys.

**Exempel:** När en beställning registreras används den direkt för leveransen. När vi kombinerar många beställningar över tid kan vi analysera försäljningen.

**Komplettering:** I praktiken kan analysdatan komma från en separat rapportdatabas eller ett datalager, snarare än direkt från verksamhetens produktionsdatabas.

---

## 7. Vad är SQL?

**SQL (Structured Query Language)** är ett språk för att arbeta med data och databasens struktur. När vi använder Microsoft SQL Server arbetar vi med SQL-varianten **T-SQL (Transact-SQL)**.

### 7.1 Håll isär verktygen

| Begrepp | Vad är det? |
|---|---|
| Databas | De organiserade uppgifterna |
| Microsoft SQL Server | Databashanteraren som lagrar och hanterar databaser |
| SQL / T-SQL | Språket vi använder för att kommunicera med databashanteraren |
| SQL Server Management Studio (SSMS) | Ett klientverktyg där vi bland annat kan skriva och köra SQL-frågor |
| Python | Ett programmeringsspråk för exempelvis vidare analys och visualisering |

### 7.2 En första översikt över SQL

Du behöver inte memorera syntaxen ännu.

| SQL-ord | Funktion |
|---|---|
| SELECT | Hämtar valda uppgifter |
| FROM | Anger vilken tabell eller annan datakälla uppgifterna hämtas från |
| WHERE | Filtrerar rader |
| ORDER BY | Sorterar resultatet |
| INSERT | Lägger till rader |
| UPDATE | Ändrar befintliga rader |
| DELETE | Tar bort rader |
| JOIN | Kombinerar rader utifrån ett kopplingsvillkor |
| COUNT | Räknar rader eller icke-NULL-värden, beroende på hur funktionen används |
| GROUP BY | Delar in rader i grupper för exempelvis summering |

### 7.3 Ett smakprov: hur många utlåningar per datum?

Om den illustrerade tabellen hade skapats i SQL Server skulle frågan kunna se ut så här:

```sql
SELECT [Lånedatum], COUNT(*) AS AntalUtlåningar
FROM [Utlåningar]
GROUP BY [Lånedatum]
ORDER BY [Lånedatum];
```

| Lånedatum | AntalUtlåningar |
|---|---:|
| 2026-11-30 | 2 |
| 2026-12-03 | 2 |

**Så läser du koden:**

- `FROM` anger tabellen.
- `GROUP BY` skapar en grupp för varje datum.
- `COUNT(*)` räknar raderna i varje grupp.
- `AS` ger resultatkolumnen ett läsbart namn.
- `ORDER BY` sorterar datumen.

Detta är en pedagogisk förhandsvisning, inte en uppgift du behöver kunna lösa efter dagens lektion. Tabellen måste finnas för att frågan ska kunna köras.

---

## 8. Data behöver sammanhang – analytikerns ansvar

Vi har observerat att B101 lånades två gånger. Vad säger det egentligen?

| Påstående | Räcker vår exempeltabell? |
|---|---|
| B101 förekommer i två utlåningar. | Ja. |
| B101 är det mest utlånade exemplaret i den visade tabellen. | Ja. |
| Boktiteln är bibliotekets mest populära. | Nej, vi saknar bland annat hela bibliotekets utlåningar och uppgifter om boktitlar. |
| Biblioteket behöver köpa fler exemplar. | Nej, vi behöver ett bättre beslutsunderlag. |

För att bedöma efterfrågan skulle vi kunna behöva registreringar över en längre period, alla exemplar av samma titel, reservationer, väntetid och information om tillgänglighet.

**Kom ihåg:** Ett korrekt SQL-resultat besvarar den fråga som faktiskt ställts till de data som ingår. Det bevisar inte automatiskt en bredare slutsats.

---

## 9. Kopplingen till Python och Data Science

Din tidigare dataanalyskurs handlade bland annat om Pandas, deskriptiv statistik, visualisering och statistisk inferens. SQL hjälper dig ofta med steget före detta: att få fram rätt data.

```text
Verksamhetens data
        ↓
Relationsdatabas
        ↓ SQL: hämta, filtrera, koppla och summera
Resultattabell
        ↓ Python / Pandas: utforska och bearbeta
Statistik, visualisering och modellering
        ↓
Tolkning och beslutsunderlag
```

**Komplettering – AdventureWorks:** I försäljningsanalyser behöver du exempelvis veta om en tabell innehåller en rad per order eller en rad per orderrad. Annars kan `COUNT(*)` eller summeringar ge ett korrekt beräknat men felaktigt tolkat resultat.

---

## 10. Vanliga misstag

| Missuppfattning | Korrekt förståelse |
|---|---|
| SQL är databasen. | SQL är språket. |
| SQL Server och SSMS är samma sak. | Servern hanterar databasen; SSMS är ett klientverktyg. |
| En tabell är alltid en lista över personer. | En rad kan beskriva en person, produkt, händelse eller koppling. |
| Ett upprepat ID betyder att en rad är fel. | Samma objekt kan förekomma i flera händelser. |
| En databas garanterar korrekta fakta. | Den kan upprätthålla regler, men uppgifterna måste fortfarande granskas. |
| Ett resultat talar för sig självt. | Analytikern behöver förstå sammanhang, urval och period. |

**Nästa lektion:** [02 – Nycklar och relationer](02_keys_and_relationships.md).
