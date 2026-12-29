# Lektion 05 – Kom igång med SQL Server

> **Kurs:** SQL och relationsdatabaser · Lektion 1.5  
> **Underlag:** Kursportalen och den bifogade transkriptionen av Windows/SSMS-filmen. Docker-översikten beskrivs utifrån kursportalens vägledning; en separat transkription av den filmen saknades i underlaget.  
> **Föreslagen placering i GitHub:** `data_science/sql/05_getting_started_with_sql_server.md`

**Kursvideor:**
- [Översikt – Docker och VS Code](https://www.youtube.com/watch?v=YNWJbe3X3JA)
- [SQL Server direkt i Windows och SSMS](https://www.youtube.com/watch?v=T-tE-OJ4P4g)

**Föregående lektion:** [04 – Läs och förstå ett databasschema](04_database_schema.md)

Windowsinstallation med SQL Server 2025 och SSMS är kursens huvudspår. Anteckningarna är anpassade för min befintliga Windows- och SSMS-miljö; jag behöver inte installera en extra Docker-miljö för att följa de övriga SQL-lektionerna.

## 1. Skilj på server, klient och databas

| Komponent | Vad är det? | Exempel |
|---|---|---|
| Databasserver | Databasmotorn som hanterar data och utför SQL-kommandon. | Microsoft SQL Server 2025 |
| Klientverktyg | Program där vi ansluter, skriver SQL och läser resultat. | SSMS eller VS Code med MSSQL-tillägget |
| Databas | De organiserade uppgifterna och deras struktur som hanteras av servern. | AdventureWorks2025, Library_db |

```text
                KLIENTVERKTYG
          ┌──────────┴───────────┐
         SSMS                  VS Code
                              + MSSQL
          └──────────┬───────────┘
             SQL-fråga / resultat
                     │
            SQL SERVER (servermotor)
          ┌──────────┼───────────┐
       master   AdventureWorks2025   Library_db
```

Både SSMS och VS Code kan ansluta till samma SQL Server. Vi behöver inte installera en ny databasserver bara för att byta frågeverktyg.

### 1.1 Var lagras datan?

- SQL Server hanterar databasens data, exempelvis i databas- och loggfiler.
- En sparad `.sql`-fil innehåller SQL-koden, inte en kopia av alla databastabeller.
- Om en fråga har lyckats och dataändringen har slutförts ligger ändringen kvar när frågefönstret stängs.
- Att stänga SSMS stoppar inte automatiskt SQL Server-tjänsten.

**Förklaring:** SQL-filer i GitHub dokumenterar och gör SQL-kod återanvändbar. En databasbackup är en annan typ av fil och behövs om man exempelvis ska återställa hela databasen.

---

## 2. Installationsalternativen

Kursen visar två installationer men kräver bara att vi använder **en** fungerande servermiljö.

| Huvudspår | Alternativ |
|---|---|
| Windows med SQL Server direkt installerad som tjänst | SQL Server i en Docker-container |
| SSMS som huvudsakligt klientverktyg | VS Code med Microsofts SQL Server-tillägg |
| Servern startas/stoppas som Windows-tjänst | Containern startas/stoppas genom Docker |
| Lämpligt för kursens rekommenderade Windowsmiljö | Kan användas när containerbaserad miljö är lämplig |

### 2.1 Kontrollera datorn

I Windows:

```text
Inställningar → System → Om
                    ├─ Processor
                    └─ Systemtyp
```

Enligt kursportalens vägledning används SQL Server 2025 på x64 (Intel/AMD) och Windows 11 stöds av kursens SSMS 22-version.

En ARM-baserad Windowsdator kan använda ett klientverktyg men behöver en annan lösning för själva SQL Server-motorn. Installationskrav och stöd kan ändras över tid; vid en ny installation ska aktuell Microsoft-dokumentation kontrolleras.

Officiella länkar från kursmaterialet:
- [SQL Server – nedladdningar](https://www.microsoft.com/en-us/sql-server/sql-server-downloads)
- [SSMS – systemkrav](https://learn.microsoft.com/en-us/ssms/system-requirements)
- [SSMS – installation](https://learn.microsoft.com/en-us/ssms/install/install)

---

## 3. Windows – installera SQL Server och SSMS

### 3.1 Installera servermotorn

Kursfilmen använder SQL Server 2025 Standard Developer och väljer Basic-installation.

**Developer Edition** är avsedd för utveckling och test, inte för produktion.

Praktiskt för en ny installation:

1. Hämta SQL Server Developer från Microsoft.
2. Välj installationssättet Basic om standardinställningarna passar kursmiljön.
3. Följ installationsguiden.
4. Anteckna den server eller instans som installerats.
5. Installera sedan SSMS enligt Microsofts installationsguide.

Har du redan SQL Server och SSMS installerat behöver du inte göra om dessa steg. Kontrollera i stället anslutningen i avsnitt 5.

### 3.2 Servernamn och instans

En **instans (instance)** är en separat körande SQL Server-miljö. På samma dator kan det finnas flera instanser som hanterar olika databaser.

| Exempel på servernamn | Vad kan det betyda? |
|---|---|
| localhost | En lokal dator och normalt dess standardinstans |
| . | Lokal dator, standardinstans |
| DATORNAMN | En dator med det namnet |
| DATORNAMN\INSTANSNAMN | En namngiven SQL Server-instans |

Välj servernamnet som gäller den egna installationen. Lärarens servernamn är inte automatiskt rätt på din dator.

### 3.3 SQL Server Configuration Manager

Servermotorn körs som en Windows-tjänst.

```text
SQL Server Configuration Manager
    └── SQL Server Services
         ├── SQL Server (MSSQLSERVER)  Running
         └── SQL Server (annan instans) Stopped
```

Detta är en illustrativ vy, inte en avläsning av min dator.

Om SQL Server-instansen är stoppad kan SSMS normalt inte ansluta till den. Vid behov kan man starta rätt lokal tjänst i Configuration Manager.

Att stänga SSMS stoppar bara klientprogrammet. Servermotorn kan fortsätta att köras i bakgrunden och behöver inte stängas efter varje kort SQL-session. Om man manuellt stoppar tjänsten måste den startas igen innan nästa anslutning. Stoppa inte en server som andra användare eller system behöver.

---

## 4. Ansluta i SQL Server Management Studio (SSMS)

### 4.1 Connect to Server

Öppna SSMS och ange rätt SQL Server-instans.

| Inställning | Betydelse |
|---|---|
| Server name | Server eller instans du ansluter till |
| Authentication | Hur du autentiserar dig |
| Windows Authentication | Använder Windowskontots identitet och dess SQL Server-behörigheter |
| SQL Server Authentication | Använder ett konfigurerat SQL Server-login och lösenord |

I kursens Windowsfilm används Windows Authentication.

**Förklaring om certifikat:** Filmens lokala installation använder även Trust server certificate för att ansluta till sin utvecklingsserver. Inställningen ska inte användas som ett generellt sätt att bortse från certifikatfel på okända eller externa servrar. Föredra i sådana miljöer ett korrekt betrott servercertifikat.

Autentisering och validering av servercertifikat är olika saker. Man kan använda Windows Authentication och ändå få ett certifikatrelaterat anslutningsfel.

### 4.2 Object Explorer

När anslutningen fungerar visas servern och dess objekt i Object Explorer.

```text
Server / instans
└── Databases
    ├── System Databases
    │   ├── master
    │   ├── model
    │   ├── msdb
    │   └── tempdb
    └── AdventureWorks2025
        └── Tables
            ├── Sales.SalesOrderHeader
            ├── Sales.SalesOrderDetail
            └── Production.Product
```

Detta är ett exempel på hur trädet kan se ut i en miljö där AdventureWorks2025 redan finns.

Object Explorer visar strukturen. Det betyder inte automatiskt att frågefönstret använder samma databas som du har markerat i trädet.

### 4.3 Systemdatabaserna

| Databas | Övergripande funktion |
|---|---|
| master | Viktig information om SQL Server-instansen. |
| model | Mall som används vid skapande av nya databaser. |
| msdb | Information relaterad till bland annat jobb, schemaläggning och backuphistorik. |
| tempdb | Temporära objekt och intern arbetsyta. |

Skapa egna kurstabeller i en separat övningsdatabas, inte i systemdatabaserna.

---

## 5. New Query, Execute och kontroll av anslutningen

I SSMS väljer vi **New Query** för att öppna ett frågefönster.

```sql
SELECT 1 AS Kontroll, DB_NAME() AS AktuellDatabas;
```

Kör frågan med Execute. Ett exempel på resultat:

| Kontroll | AktuellDatabas |
|---:|---|
| 1 | master |

### 5.1 Läs varje del av koden

| Kod | Betydelse |
|---|---|
| SELECT | Returnerar uppgifter. |
| 1 | Ett konstant heltalsvärde. |
| AS Kontroll | Ger den första resultatkolumnen ett läsbart namn. |
| DB_NAME() | Returnerar aktuell databas för frågesessionen. |
| AS AktuellDatabas | Namnger den andra kolumnen. |
| ; | Avslutar SQL-satsen. |

Frågan behöver ingen FROM eftersom den inte hämtar rader från en tabell. Den ändrar inte data.

Kontroll = 1 betyder att den enkla SQL-frågan kunde utföras. AktuellDatabas visar var följande databasberoende frågor normalt tolkas.

**Komplettering:** Vid felsökning av flera instanser kan man också visa servernamn och version:

```sql
SELECT
    SERVERPROPERTY('ServerName') AS Servernamn,
    DB_NAME() AS AktuellDatabas,
    @@VERSION AS Serverversion;
```

Det är ett diagnostiskt datauttag, inte en ändring av servern.

---

## 6. Välj rätt databas

```text
Frågefönster 1 → master
Frågefönster 2 → AdventureWorks2025
Frågefönster 3 → Library_db
```

Flera frågefönster kan vara anslutna till samma server men ha olika databassammanhang.

I SSMS finns en databaslista ovanför frågan. Du kan också växla med T-SQL.

```sql
USE AdventureWorks2025;

SELECT DB_NAME() AS AktuellDatabas;
```

Om databasen finns och du har åtkomst bör resultatet visa AdventureWorks2025.

**Viktigt:** `USE` skapar inte en databas. Det byter databassammanhang i den aktuella anslutningen. Om databasen inte finns får du ett felmeddelande.

När du öppnar nästa frågefönster behöver du åter kontrollera databassammanhanget.

### 6.1 Tabell, schema och databas: exempel från AdventureWorks

```sql
USE AdventureWorks2025;

SELECT TOP (5)
    SalesOrderID,
    OrderDate
FROM Sales.SalesOrderHeader;
```

| Del | Betydelse |
|---|---|
| AdventureWorks2025 | Databas |
| Sales | SQL Server-schema |
| SalesOrderHeader | Tabell |
| SalesOrderID och OrderDate | Valda kolumner |

Frågan visar upp till fem rader. Utan ORDER BY garanteras inte vilka fem eller i vilken ordning de returneras.

Om tabellen inte hittas: kontrollera databasnamnet, schemat, tabellnamnet och dina behörigheter.

---

## 7. Frågefönster och SQL-filer

### 7.1 Markerad kod kontra hela filen

Om du skriver flera satser i samma frågefönster:

```sql
SELECT DB_NAME() AS AktuellDatabas;

SELECT 1 AS Kontroll;
```

- Om ingen kod är markerad körs normalt hela frågetexten.
- Om andra satsen är markerad körs normalt bara den satsen.

Det blir extra viktigt när ett skript innehåller satser som skapar tabeller eller lägger till data. Du vill inte råka köra tidigare ändringar flera gånger.

SSMS visar datauttag under Results och exempelvis utförandemeddelanden eller fel under Messages.

### 7.2 Spara SQL-kod

Föreslagen lokal GitHub-struktur för egna exempel:

```text
data_science/
└── sql/
    ├── 01_databases_in_business_and_analysis.md
    ├── 02_keys_and_relationships.md
    ├── 03_normalization.md
    ├── 04_database_schema.md
    ├── 05_getting_started_with_sql_server.md
    └── examples/
        └── check_connection.sql
```

Detta är endast en rekommenderad mappstruktur. Ingen ny databas eller lokal installation skapas av anteckningarna.

Spara gärna kontrollfrågan som en `.sql`-fil. Håll lösenord och hemliga anslutningsuppgifter utanför GitHub, särskilt i ett publikt repo.

---

## 8. Alternativ: Docker och VS Code

En **container** är en avgränsad körmiljö för programvara. En SQL Server-container innehåller en körande databasmotor; Docker hanterar dess livscykel.

```text
VS Code + MSSQL
       │ anslutning till värd, port och login
       ▼
Docker
└── SQL Server-container
    └── Databaser
```

En SQL Server-container är inte samma databasmotor som alternativet Azure SQL Database container som kan visas i verktyg. Följ kursens SQL Server-spår.

Enligt kursportalen är principen:

1. Installera Docker Desktop och Microsofts SQL Server-tillägg för VS Code.
2. Skapa eller välj en SQL Server-container med kursens version.
3. Kontrollera att Docker och den aktuella containern körs.
4. Anslut med rätt serveradress, port och autentisering.
5. Kör samma kontrollfråga som i SSMS.

När man stoppar en container pausas dess körning. Att **radera** containern är en annan åtgärd och kan göra att data i dess skrivbara lager försvinner. Viktiga data behöver ligga på avsedd persistent lagring eller säkerhetskopieras. Radering är inte ett lämpligt rutinmässigt felsökningssteg.

I VS Code kan kursens MSSQL Execute Query-funktion användas för att köra frågor. Samma T-SQL kan ofta köras i SSMS mot samma SQL Server-version.

### 8.1 Mac och ARM

Kursportalens installationsvägledning skiljer på klientverktyget och servermotorn:

| Miljö | Alternativ enligt kursmaterialet |
|---|---|
| Intel-Mac | SQL Server i Docker enligt Microsofts och Dockers guider |
| Apple Silicon | SQL Server x64-container genom emulering kan vara möjlig men stöds inte av Microsoft enligt kursunderlaget; alternativt anslut till en kompatibel fjärrserver |
| Windows på ARM | SSMS eller VS Code som klient mot SQL Server på en kompatibel dator |

- [Dockers guide för Mac](https://docs.docker.com/desktop/setup/install/mac-install/)
- [SQL Server i Docker – Microsoft](https://learn.microsoft.com/en-us/sql/linux/install-upgrade/quickstart-install-docker?view=sql-server-ver17)
- [SQL Server 2025 – kända problem](https://learn.microsoft.com/en-us/sql/sql-server/sql-server-2025-known-issues?view=sql-server-ver17)
- [SSMS – FAQ](https://learn.microsoft.com/en-us/ssms/faq)
- [Anslutning i VS Code – Microsoft](https://learn.microsoft.com/en-us/sql/tools/visual-studio-code-extensions/mssql/mssql-database-connections?view=sql-server-ver17)

Det är kursens dokumenterade stöd och rekommendationer, inte en ny verifiering av den senaste versionskompatibiliteten. Kontrollera aktuell dokumentation om du behöver göra en ny installation på en annan dator.

---

## 9. Felsökning i rätt ordning

| Problem | Kontrollera först |
|---|---|
| SSMS får inte kontakt med servern. | Rätt instansnamn och om den lokala servermotorn körs. |
| Du kunde ansluta igår men inte idag. | Om servermotorn stoppades manuellt. Starta rätt lokal tjänst vid behov. |
| Inloggningen nekas. | Autentiseringssätt, användare och serverbehörighet. |
| Certifikatfel. | Läs feltexten och kontrollera att servern och dess certifikat är betrodda. |
| Docker-anslutning misslyckas. | Docker, aktuell container, port och autentisering. |
| Frågan hittar inte tabellen. | DB_NAME(), schema, tabellnamn och behörigheter. |
| En skapad tabell syns inte i Object Explorer. | Kontrollera att CREATE lyckades och att du tittar i rätt databas. Uppdatera sedan trädvyn. |
| Resultatet visar samma värden trots att data har ändrats. | Kör frågan igen för att hämta ett nytt resultat. |

Spara felmeddelandet om du behöver hjälp. Dela inte lösenord eller andra hemliga anslutningsuppgifter.

Undvik att börja med att öppna portar, radera containrar eller installera om hela miljön. Först behöver man identifiera vilken del av kedjan som inte fungerar:

```text
Klient → autentisering → anslutning → server → databas → tabell → SQL-fråga
```

**Nästa lektion:** [06 – Från modell till tabeller och data](06_from_model_to_tables_and_data.md).
