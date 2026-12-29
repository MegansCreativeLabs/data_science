# Lektion 09 – Kombinera tabeller och räkna rätt

**Kursvideo:** [Kombinera tabeller och räkna rätt – JOIN](https://www.youtube.com/watch?v=oSfrsp9IVMA)  
**Föregående lektion:** [08 – Ändra data med kontroll](08_update_and_delete.md)

## 1. JOIN – sammanför data från olika tabeller

När vi normaliserar en databas delas uppgifter upp i tabeller. JOIN låter oss sedan läsa informationen tillsammans utan att ändra grundtabellerna.

En analytiker kan till exempel behöva kundens namn, orderdatum och produktpris. Uppgifterna kan ligga i flera olika tabeller.

**Customers** – en rad per kund.

| CustomerId (PK) | CustomerName |
|---:|---|
| 1 | Sara |
| 2 | Amir |
| 3 | Lina |

**Orders** – en rad per order.

| OrderId (PK) | CustomerId (FK) | Status |
|---:|---:|---|
| 101 | 1 | Betald |
| 102 | 1 | Obetald |
| 103 | 2 | Obetald |
| 104 | NULL | Betald |

Detta är kursbildernas exempel. Order 104 är ett gästköp, så CustomerId får vara NULL. Det är inte en referens till en kund som inte finns.

```mermaid
flowchart LR
    S["Sara – CustomerId 1"] --> O1["Order 101 – CustomerId 1"]
    S --> O2["Order 102 – CustomerId 1"]
    A["Amir – CustomerId 2"] --> O3["Order 103 – CustomerId 2"]
    L["Lina – CustomerId 3"]
    G["Order 104 – CustomerId NULL"]
    classDef match fill:#f9e4b7,stroke:#a77b32,color:#35280b
    class S,O1,O2 match
```

Sara har två order. Amir har en order. Lina har ingen. Gästordern har ingen kund att matcha.

## 2. INNER JOIN – endast matchningar

```sql
SELECT c.CustomerId, c.CustomerName, o.OrderId, o.Status
FROM Customers AS c
INNER JOIN Orders AS o
    ON c.CustomerId = o.CustomerId
ORDER BY c.CustomerId, o.OrderId;
```

| Del | Betydelse |
|---|---|
| FROM Customers AS c | Utgår från kundtabellen med alias c |
| INNER JOIN Orders AS o | Kopplar in ordertabellen med alias o |
| ON c.CustomerId = o.CustomerId | Matchar kundnummer |
| SELECT | Väljer vilka kolumner som visas |
| ORDER BY | Sorterar resultatet |

### Resultat

| CustomerId | CustomerName | OrderId | Status |
|---:|---|---:|---|
| 1 | Sara | 101 | Betald |
| 1 | Sara | 102 | Obetald |
| 2 | Amir | 103 | Obetald |

Tre resultatrader men två olika kunder. Lina och gästordern kommer inte med.

Det är matchande **kombinationer av rader** som visas. Sara har inte kopierats i kundtabellen. Hennes uppgifter förekommer två gånger i resultatet eftersom två order matchar.

## 3. LEFT JOIN – behåll alla rader från vänster

```sql
SELECT c.CustomerId, c.CustomerName, o.OrderId, o.Status
FROM Customers AS c
LEFT JOIN Orders AS o
    ON c.CustomerId = o.CustomerId
ORDER BY c.CustomerId, o.OrderId;
```

| CustomerId | CustomerName | OrderId | Status |
|---:|---|---:|---|
| 1 | Sara | 101 | Betald |
| 1 | Sara | 102 | Obetald |
| 2 | Amir | 103 | Obetald |
| 3 | Lina | NULL | NULL |

LEFT betyder tabellen till vänster om JOIN i SQL-frågan. Alla kunder behålls, även de som saknar en order.

Linas NULL-värden i orderkolumnerna skapas i frågeresultatet eftersom ingen order matchade. Det finns ingen orderrad med dessa tomma uppgifter i Orders.

Gästordern 104 ingår inte eftersom den saknar matchning på den bevarade kundsidan.

## 4. RIGHT JOIN – behåll alla rader från höger

```sql
SELECT c.CustomerId, c.CustomerName, o.OrderId, o.Status
FROM Customers AS c
RIGHT JOIN Orders AS o
    ON c.CustomerId = o.CustomerId
ORDER BY o.OrderId;
```

| CustomerId | CustomerName | OrderId | Status |
|---:|---|---:|---|
| 1 | Sara | 101 | Betald |
| 1 | Sara | 102 | Obetald |
| 2 | Amir | 103 | Obetald |
| NULL | NULL | 104 | Betald |

Nu får gästordern vara med, men Lina försvinner.

Samma resultat kan uppnås med LEFT JOIN genom att byta ordning på tabellerna:

```sql
SELECT c.CustomerId, c.CustomerName, o.OrderId, o.Status
FROM Orders AS o
LEFT JOIN Customers AS c
    ON o.CustomerId = c.CustomerId
ORDER BY o.OrderId;
```

## 5. FULL OUTER JOIN – behåll båda sidorna

```sql
SELECT c.CustomerId, c.CustomerName, o.OrderId, o.Status
FROM Customers AS c
FULL OUTER JOIN Orders AS o
    ON c.CustomerId = o.CustomerId;
```

| CustomerId | CustomerName | OrderId | Status |
|---:|---|---:|---|
| 1 | Sara | 101 | Betald |
| 1 | Sara | 102 | Obetald |
| 2 | Amir | 103 | Obetald |
| 3 | Lina | NULL | NULL |
| NULL | NULL | 104 | Betald |

En möjlig radordning visas. Utan ORDER BY garanteras inte sorteringen.

| JOIN-typ | Matchade rader | Kund utan order (Lina) | Order utan kund (104) | Antal resultatrader |
|---|---|---|---|---:|
| INNER JOIN | Ja | Nej | Nej | 3 |
| LEFT JOIN | Ja | Ja | Nej | 4 |
| RIGHT JOIN | Ja | Nej | Ja | 4 |
| FULL OUTER JOIN | Ja | Ja | Ja | 5 |

JOIN kan beskrivas med vilka rader som bevaras, men enbart mängddiagram visar inte alltid varför en kund kan ge flera resultatrader. Därför är det viktigt att följa de konkreta ID-värdena.

## 6. CROSS JOIN – alla möjliga kombinationer

En CROSS JOIN kombinerar varje rad från den ena tabellen med varje rad från den andra, utan ON-villkor.

```sql
SELECT c.CustomerName, o.OrderId
FROM Customers AS c
CROSS JOIN Orders AS o;
```

Tre kunder gånger fyra order ger tolv resultatrader. Detta betyder inte att varje kund har gjort fyra köp. CROSS JOIN kan avsiktligt användas för att skapa alla kombinationer, till exempel produkter × kalendermånader. En oavsiktlig sådan kombination kan ge mycket stora resultat.

## 7. Räkna order per kund, även när antalet är noll

Frågan är: Hur många order har varje registrerad kund?

```sql
SELECT c.CustomerId,
       c.CustomerName,
       COUNT(o.OrderId) AS AntalOrder
FROM Customers AS c
LEFT JOIN Orders AS o
    ON c.CustomerId = o.CustomerId
GROUP BY c.CustomerId, c.CustomerName
ORDER BY c.CustomerId;
```

| CustomerId | CustomerName | AntalOrder |
|---:|---|---:|
| 1 | Sara | 2 |
| 2 | Amir | 1 |
| 3 | Lina | 0 |

LEFT JOIN behåller Lina. GROUP BY skapar en grupp för varje kund. COUNT(o.OrderId) räknar verkliga matchande order eftersom OrderId aldrig är NULL i lagrade order.

### COUNT(*) jämfört med COUNT(kolumn)

```sql
SELECT c.CustomerName,
       COUNT(*) AS Resultatrader,
       COUNT(o.OrderId) AS AntalOrder
FROM Customers AS c
LEFT JOIN Orders AS o
    ON c.CustomerId = o.CustomerId
GROUP BY c.CustomerId, c.CustomerName;
```

| CustomerName | Resultatrader | AntalOrder |
|---|---:|---:|
| Sara | 2 | 2 |
| Amir | 1 | 1 |
| Lina | 1 | 0 |

COUNT(*) räknar även Linas utfyllda resultatrad. COUNT(o.OrderId) räknar endast värden som inte är NULL.

Det går att få ett syntaktiskt korrekt SQL-resultat som ändå är fel för verksamhetens fråga. Här skulle COUNT(*) felaktigt ge Lina en order om kolumnen tolkades som antal köp.

## 8. ON och WHERE – placeringen påverkar resultatet

Vi vill visa alla kunder tillsammans med deras betalda order.

### Villkoret i ON

```sql
SELECT c.CustomerName, o.OrderId, o.Status
FROM Customers AS c
LEFT JOIN Orders AS o
    ON c.CustomerId = o.CustomerId
   AND o.Status = N'Betald'
ORDER BY c.CustomerId, o.OrderId;
```

| CustomerName | OrderId | Status |
|---|---:|---|
| Sara | 101 | Betald |
| Amir | NULL | NULL |
| Lina | NULL | NULL |

ON avgör vilka order som får matcha. Amir har en order, men ingen betald order. Eftersom LEFT JOIN bevarar alla kunder får han ändå en rad med NULL på ordersidan.

### Villkoret i WHERE

```sql
SELECT c.CustomerName, o.OrderId, o.Status
FROM Customers AS c
LEFT JOIN Orders AS o
    ON c.CustomerId = o.CustomerId
WHERE o.Status = N'Betald'
ORDER BY c.CustomerId, o.OrderId;
```

| CustomerName | OrderId | Status |
|---|---:|---|
| Sara | 101 | Betald |

Här matchar först Saras och Amirs order. Därefter tar WHERE bort allt som inte uppfyller statusvillkoret. Linas utfyllda NULL-rad uppfyller inte likhetsvillkoret och försvinner också.

```text
ON med statusvillkor:
    3 kunder → matcha endast betalda order → behåll 3 kunder

WHERE med statusvillkor:
    3 kunder → LEFT JOIN ger 4 rader → filtrera → 1 rad
```

En WHERE efter LEFT JOIN är inte alltid fel. Vilket villkor som används och vad frågan ska besvara avgör placeringen.

## 9. Hitta kunder som saknar en matchning

```sql
SELECT c.CustomerId, c.CustomerName
FROM Customers AS c
LEFT JOIN Orders AS o
    ON c.CustomerId = o.CustomerId
WHERE o.OrderId IS NULL;
```

| CustomerId | CustomerName |
|---:|---|
| 3 | Lina |

Eftersom OrderId är en obligatorisk primärnyckel vet vi att NULL här innebär att ingen order matchade. Att kontrollera en vanlig nullable orderkolumn hade kunnat ge ett annat resultat.

Om vi endast matchar betalda order:

```sql
SELECT c.CustomerId, c.CustomerName
FROM Customers AS c
LEFT JOIN Orders AS o
    ON c.CustomerId = o.CustomerId
   AND o.Status = N'Betald'
WHERE o.OrderId IS NULL;
```

| CustomerId | CustomerName |
|---:|---|
| 2 | Amir |
| 3 | Lina |

Nu betyder resultatet att kunden saknar en **betald** order, inte nödvändigtvis att kunden aldrig beställt.

Ett annat sätt att uttrycka avsaknad av matchning är NOT EXISTS:

```sql
SELECT c.CustomerId, c.CustomerName
FROM Customers AS c
WHERE NOT EXISTS (
    SELECT 1
    FROM Orders AS o
    WHERE o.CustomerId = c.CustomerId
);
```

Detta returnerar Lina och förändrar inte antalet rader per kund.

## 10. Fler tabeller – risk för dubbelräkning

I AdventureWorks finns en rad per order i Sales.SalesOrderHeader och en rad per produktposition i Sales.SalesOrderDetail.

Påhittat exempel:

**OrderHeader**

| SalesOrderID | CustomerID | SubTotal |
|---:|---:|---:|
| 1001 | 1 | 600 |
| 1002 | 1 | 200 |

**OrderDetail**

| SalesOrderID | SalesOrderDetailID | LineTotal |
|---:|---:|---:|
| 1001 | 11 | 100 |
| 1001 | 12 | 200 |
| 1001 | 13 | 300 |
| 1002 | 14 | 200 |

Efter JOIN:

| SalesOrderID | SalesOrderDetailID | SubTotal | LineTotal |
|---:|---:|---:|---:|
| 1001 | 11 | 600 | 100 |
| 1001 | 12 | 600 | 200 |
| 1001 | 13 | 600 | 300 |
| 1002 | 14 | 200 | 200 |

| Beräkning | Resultat | Vad mäts? |
|---|---:|---|
| COUNT(*) | 4 | Orderrader efter JOIN |
| COUNT(DISTINCT SalesOrderID) | 2 | Unika order |
| SUM(LineTotal) | 800 | Summan av orderraderna |
| SUM(SubTotal) efter JOIN | 2 000 | Felaktig totalsumma: order 1001 räknas tre gånger |
| SUM(SubTotal) från OrderHeader | 800 | Summan på ordernivå |

Vi måste välja den kolumn vars nivå stämmer med beräkningen. SUM(DISTINCT SubTotal) är inte en generell lösning eftersom två olika order kan ha samma belopp.

```sql
SELECT COUNT(DISTINCT h.SalesOrderID) AS AntalOrder,
       SUM(d.LineTotal) AS Forsaljning
FROM Sales.SalesOrderHeader AS h
INNER JOIN Sales.SalesOrderDetail AS d
    ON h.SalesOrderID = d.SalesOrderID;
```

Detta är en verklig AdventureWorks-fråga. De numeriska resultaten ovan är däremot endast för det påhittade lilla exemplet. Om fler tabeller med flera matchningar per orderrad läggs till behöver även summan av LineTotal kontrolleras.

## 11. CASE och COALESCE i JOIN-resultatet

CASE skapar resultatvärden utifrån villkor. COALESCE väljer första icke-NULL-värdet.

```sql
SELECT c.CustomerName,
       COUNT(o.OrderId) AS AntalOrder,
       SUM(CASE
           WHEN o.OrderId IS NOT NULL AND o.Status = N'Betald'
           THEN 1 ELSE 0
       END) AS BetaldaOrder
FROM Customers AS c
LEFT JOIN Orders AS o
    ON c.CustomerId = o.CustomerId
GROUP BY c.CustomerId, c.CustomerName
ORDER BY c.CustomerId;
```

| CustomerName | AntalOrder | BetaldaOrder |
|---|---:|---:|
| Sara | 2 | 1 |
| Amir | 1 | 0 |
| Lina | 0 | 0 |

Kontrollen av OrderId gör tydligt att en verklig order ska finnas innan den räknas.

```sql
SELECT c.CustomerName, o.OrderId,
       CASE
           WHEN o.OrderId IS NULL THEN N'Ingen order'
           ELSE COALESCE(o.Status, N'Saknar status')
       END AS VisadStatus
FROM Customers AS c
LEFT JOIN Orders AS o
    ON c.CustomerId = o.CustomerId;
```

En saknad order och en befintlig order med saknad status är två olika situationer. CASE gör att de kan särskiljas. COALESCE ändrar inte innehållet i grundtabellen.

[Fortsätt till lektion 10 – Forma resultat med funktioner](10_sql_functions.md)
