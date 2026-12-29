# AdventureWorks – Försäljningsanalys

**Individuell inlämningsuppgift i SQL**  
Data Science 2026–2028

---

## Projektöversikt

Detta projekt är en försäljningsanalys baserad på relationsdatabasen AdventureWorks2025. Projektet kombinerar SQL och Python för att omvandla rådata från en relationsdatabas till strukturerade analysresultat, visualiseringar och affärsinsikter.

Analysen omfattar hela den tillgängliga försäljningsperioden, från maj 2022 till juni 2025, och undersöker försäljningen ur flera olika perspektiv.

Utöver själva försäljningsanalysen ligger ett stort fokus på datakvalitet, resultatkontroller, återanvändbar kod och reproducerbarhet.

## Syfte och frågeställningar

Projektets huvudsakliga syfte är att undersöka hur försäljningen fördelas mellan produkter, tidsperioder och geografiska regioner.

Följande frågeställningar undersöks:

- Vilka huvudproduktkategorier genererar störst respektive minst försäljning?
- Hur utvecklas försäljningen över tid?
- Vilka kalendermånader har högst respektive lägst försäljning?
- Vilka regioner genererar störst försäljning?
- Hur fördelas antalet unika kunder mellan regionerna?
- Har regionen med högst försäljning även flest kunder?
- Hur förändras försäljningen mellan olika tidsperioder?
- Hur kan analysresultaten verifieras genom oberoende beräkningar?

## Databas och datamodell

AdventureWorks2025 är en relationsdatabas där information om produkter, order, kunder och försäljningsregioner är uppdelad i flera relaterade tabeller.

Försäljningsanalysen använder följande sex tabeller:

| Tabell | Funktion |
|---|---|
| Sales.SalesOrderDetail | Orderrader och försäljningsbelopp |
| Sales.SalesOrderHeader | Orderinformation, datum och kund-ID |
| Production.Product | Produktinformation |
| Production.ProductSubcategory | Produktunderkategorier |
| Production.ProductCategory | Huvudproduktkategorier |
| Sales.SalesTerritory | Försäljningsregioner |

Tabellerna kopplas samman genom primärnycklar och främmande nycklar.

Ett färgkodat relationsdiagram i notebooken visualiserar databasstrukturen, relevanta nycklar och relationerna mellan tabellerna.

![Databasstruktur](figures/database_structure.png)

## Definition av försäljning

Försäljningen definieras som summan av kolumnen `LineTotal` i tabellen `Sales.SalesOrderDetail`.

Försäljningsbeloppet tar hänsyn till eventuella produktrabatter men exkluderar skatt och frakt.

Analysen omfattar samtliga registrerade orderrader, oavsett orderstatus.

Försäljning ska därför inte likställas med vinst eller lönsamhet, eftersom projektet inte analyserar kostnader eller vinstmarginaler.

## Genomförda analyser

### 1. Försäljning per produktkategori

Försäljningen aggregeras per huvudproduktkategori för att identifiera vilka produktområden som står för störst andel av den totala försäljningen.

Resultatet presenteras i en formaterad resultattabell och ett horisontellt stapeldiagram.

Analysen visar en tydlig koncentration till produktkategorin Bikes.

![Försäljning per produktkategori](figures/category_sales.png)

### 2. Försäljning per kalendermånad

Försäljningen grupperas efter år och månad för att undersöka utvecklingen över tid.

Ett linjediagram visualiserar förändringar, försäljningstoppar och perioder med lägre försäljning.

Vid tolkningen beaktas att den första och sista kalendermånaden inte omfattar hela månader.

![Försäljning per kalendermånad](figures/monthly_sales.png)

### 3. Försäljning och unika kunder per region

Den regionala analysen undersöker både försäljningsbelopp och antal unika kunder.

Genom att jämföra dessa mått kan skillnader mellan regionernas försäljning och kundbas identifieras.

Resultaten visualiseras i två separata stapeldiagram med gemensam regionordning för att underlätta jämförelser.

![Försäljning per region](figures/regional_sales.png)

![Unika kunder per region](figures/regional_customers.png)

### 4. Dynamisk jämförelse av tidsperioder

En återanvändbar Python-funktion möjliggör analys av försäljningen mellan valfria start- och slutdatum.

SQL-frågorna parametriseras för att separera SQL-koden från de värden som skickas till databasen.

Periodjämförelsen hanterar även situationer där:

- En produktkategori saknas i någon av perioderna.
- En tidsperiod helt saknar registrerad försäljning.
- Försäljningen ökar eller minskar mellan perioderna.

Detta gör analysen flexibel och möjlig att återanvända utan att skriva om SQL-frågorna för varje ny tidsperiod.

## Resultat och affärsinsikter

Resultaten nedan sammanfattar den sparade körningen mot AdventureWorks2025. Den totala registrerade försäljningen under analysperioden uppgår till cirka 109,85 miljoner.

| Nyckeltal | Resultat |
|---|---:|
| Total försäljning | 109 846 381,40 |
| Första orderdatum | 2022-05-30 |
| Sista orderdatum | 2025-06-29 |
| Största produktkategori | Bikes |
| Största försäljningsregion | Southwest |
| Högsta försäljningsmånad | April 2025 |

### Produktkoncentration

Bikes genererar cirka 86 % av den totala försäljningen.

Den höga koncentrationen visar produktkategorins betydelse för verksamheten, men kan även motivera vidare analys av beroendet av ett enskilt produktområde.

### Regionala skillnader

Southwest är den region som genererar störst försäljning och samtidigt har flest unika kunder.

Analysen visar även att ett stort kundantal inte alltid motsvarar ett proportionellt högt försäljningsbelopp.

Skillnaderna kan motivera vidare undersökningar av kundsegment, orderstorlekar och köpbeteenden.

### Försäljningsutveckling

Försäljningen visar en övergripande positiv utveckling under analysperioden.

Jämförelsen mellan kalenderåren 2023 och 2024 visar en ökning inom samtliga huvudproduktkategorier.

| Period | Total försäljning |
|---|---:|
| 2023 | 31 604 921,95 |
| 2024 | 43 671 889,50 |

Det motsvarar en försäljningsökning på cirka 38,2 % mellan åren.

## Datakvalitet och resultatkontroller

En central del av projektet är att säkerställa att analysresultaten är tillförlitliga.

Resultatkontrollerna omfattar:

- Oberoende beräkning av total försäljning.
- Jämförelse av totalsummorna från samtliga tre huvudanalyser.
- Kontroll av skillnaden mellan antal orderrader och unika kunder.
- Oberoende kontroll av kundantal i samtliga tio regioner.
- Kontroll av försäljningens första och sista orderdatum.
- Oberoende kontrollsummor för valda tidsperioder.
- Verifiering av hanteringen av perioder utan försäljning.

Resultatkontrollerna presenteras i separata tabeller där analysresultat, kontrollvärden, differenser och kontrollstatus redovisas.

Samtliga genomförda jämförelser visar överensstämmande resultat utan identifierade avvikelser.

## Indexering och prestanda

Projektet innehåller även ett resonemang kring hur databasindex kan påverka SQL-frågornas prestanda.

Befintliga primärnycklar och deras betydelse för tabellkopplingar diskuteras tillsammans med möjliga fördelar och nackdelar med ytterligare indexering.

Resonemanget omfattar bland annat:

- Effektivare sökningar och tabellkopplingar.
- Filtrering och aggregering av större datamängder.
- Lagringskostnader.
- Påverkan på uppdateringar och insättningar.

Inga nya index har skapats och inga prestandaförbättringar har mätts inom projektet.

## Metod och arbetsflöde

SQL Server Management Studio användes inledningsvis för att undersöka databasstrukturen, utveckla SQL-frågor och kontrollera resultaten.

Därefter integrerades SQL-frågorna i en Jupyter Notebook där Python används för vidare bearbetning, visualisering och automatiserade resultatkontroller.

Arbetsflödet består av följande steg:

1. Utforskning av databasstruktur.
2. Identifiering av relevanta tabeller och nycklar.
3. Utveckling och testning av SQL-frågor.
4. Integration mellan SQL Server och Python.
5. Bearbetning av resultat med Pandas.
6. Visualisering med Matplotlib.
7. Oberoende resultatkontroller.
8. Dokumentation och tolkning av analysresultaten.

SQL används huvudsakligen för filtrering, tabellkopplingar och aggregering, medan Python ansvarar för presentation, jämförelser och visualisering.

## Kodstruktur och återanvändbarhet

Projektet är uppdelat i en huvudsaklig notebook och separata Python-moduler.

Notebooken innehåller analyslogik, SQL-frågor, resultat, metodbeskrivningar och slutsatser.

Presentationskoden har separerats från analyslogiken för att förbättra läsbarheten och minska duplicerad kod.

### visualization.py

Innehåller återanvändbara funktioner för:

- Visualisering av databasstruktur.
- Försäljning per produktkategori.
- Försäljning per kalendermånad.
- Regional försäljning och kundfördelning.

### table_styles.py

Innehåller en gemensam funktion för formatering av resultattabeller.

Funktionen säkerställer ett enhetligt visuellt uttryck med svensk talformatering, tydliga kolumnrubriker och alternerande radfärger.

## Visuell design

Projektet använder en genomgående grafisk identitet med en konsekvent färgpalett.

| Färgtema | Användningsområde |
|---|---|
| Elegant Plum | Produktanalys och resultattabeller |
| Soft Sage | Månadsanalys |
| Dusty Coral | Regional analys |

Diagrammen använder enhetlig typografi, vertikala färgmarkeringar och tydliga värdeetiketter.

Syftet är att göra analysresultaten lättillgängliga och skapa en sammanhängande rapport där visualiseringarna stödjer tolkningen av data.

## Tekniker och verktyg

| Teknik | Användningsområde |
|---|---|
| Python 3.12 | Analys och programmering |
| SQL Server | Databashantering |
| SSMS | Utveckling och testning av SQL-frågor |
| SQLAlchemy | Databasanslutning |
| pyodbc | Kommunikation med SQL Server |
| Pandas | Datahantering och resultatkontroller |
| Matplotlib | Datavisualisering |
| Jinja2 | Tabellformatering |
| Jupyter Notebook | Interaktiv analys och dokumentation |
| Visual Studio Code | Utvecklingsmiljö |
| Git och GitHub | Versionshantering och publicering |

## Projektstruktur

```text
AdventureWorks/
├── figures/
│   ├── database_structure.png
│   ├── category_sales.png
│   ├── monthly_sales.png
│   ├── regional_sales.png
│   └── regional_customers.png
├── notebooks/
│   └── AdventureWorks_Sales_Analysis.ipynb
├── src/
│   ├── table_styles.py
│   └── visualization.py
├── .gitignore
├── README.md
└── requirements.txt
```

## Installation och reproducerbarhet

### Förutsättningar

- Python 3.12
- SQL Server
- AdventureWorks2025
- ODBC Driver 18 for SQL Server
- Visual Studio Code med stöd för Python och Jupyter

### Skapa en virtuell miljö

```bash
python -m venv .venv
```

### Aktivera miljön i Bash på Windows

```bash
source .venv/Scripts/activate
```

### Installera beroenden

```bash
python -m pip install -r requirements.txt
```

Projektets installerade Python-paket och versionsnummer dokumenteras i `requirements.txt` genom `pip freeze`.

Detta underlättar reproducerbarhet och minskar risken för versionsrelaterade skillnader.

### Kör analysen

1. Öppna projektets rotmapp i Visual Studio Code.
2. Öppna `notebooks/AdventureWorks_Sales_Analysis.ipynb`.
3. Välj projektets virtuella Python-miljö som kernel.
4. Anpassa servernamn och anslutningsinställningar i avsnitt 3.2.
5. Kontrollera att AdventureWorks2025 finns tillgänglig på SQL Server.
6. Kör samtliga celler med Run All.

Notebooken verifierar vilken databas som är aktiv innan analyserna genomförs.

Vid körning exporteras diagrammen automatiskt till `figures/` som PNG-bilder med 300 DPI. Bilderna uppdateras vid varje körning.

Databasbackup, virtuella miljöer och lösenord ingår inte i projektet.

## Sammanfattning

Projektet demonstrerar hur SQL och Python kan kombineras för att skapa ett strukturerat och återanvändbart arbetsflöde för försäljningsanalys.

Genom att kombinera databashantering, dataanalys, visualisering och oberoende resultatkontroller skapas ett analysunderlag som kan stödja vidare affärsanalys och beslutsfattande.

Projektet är genomfört som en del av utbildningen Data Science 2026–2028.