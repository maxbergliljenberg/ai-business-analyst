# Teknisk dokumentation

## 1. Databearbetning

Data från Microsoft AdventureWorks har bearbetats
med Python och Pandas innan den importerats till
en relationsdatabas i SQLite.

Datakvaliteten har kontrollerats genom granskning
av saknade värden, primärnycklar, dubbletter och
relationer mellan tabeller.

Företagsekonomiska nyckeltal har verifierats genom
separata beräkningar i SQL och Pandas.

## 2. Datamodellering

Datamodellen bygger på en faktatabell för
försäljning och åtta dimensionstabeller.

Det möjliggör analys utifrån bland annat produkt,
kund, marknad och tid.

## 3. Text-to-SQL

Språkmodellen får tillgång till databasschemat,
företagsekonomiska definitioner och instruktioner.

Modellen genererar SQL utifrån användarens fråga.
SQL-frågan valideras innan den körs mot databasen.

Språkmodellen har inte direkt tillgång till databasen
och har inte tränats om på AdventureWorks.

## 4. Prompt engineering

Systemprompten innehåller instruktioner för:

- Tillåtna tabeller och kolumner
- Definitioner av företagsekonomiska nyckeltal
- Hantering av otydliga frågor
- Hantering av information som saknas
- Konversationshistorik
- Strukturerade JSON-svar

Prompten versionshanteras för att möjliggöra
jämförelser mellan olika utformningar.

## 5. Säkerhet

Säkerheten bygger på flera skyddslager:

1. Statisk SQL-validering med SQLGlot.
2. Skrivskyddad databasanslutning.
3. SQLite Authorizer för kontroll av operationer.
4. Tidsgränser för SQL-frågor.
5. Begränsning av antalet returnerade rader.
6. Skyddad lagring av API-nycklar.

Genererad SQL betraktas inte som betrodd kod.

## 6. AI-tolkning och visualisering

Efter SQL-körningen bearbetas resultatet med Pandas.

Ett begränsat utdrag av resultatet skickas till
språkmodellen för företagsekonomisk tolkning.

Plotly används för att automatiskt generera
diagram baserat på resultatets struktur.

## 7. AI-utvärdering

AI-genererade resultat jämförs med fördefinierade
SQL-baserade referensresultat.

Numeriska resultat jämförs med en absolut
tolerans på 0,01.

För frågor som inte kan besvaras granskas
modellens returnerade status.

Utvärderingen mäter:

- Korrekthet
- Tekniska fel
- Svarstider
- Tokenanvändning

Utvärderingen omfattar Text-to-SQL och
statusklassificering, inte en fullständig
bedömning av genererade texttolkningar.

Senare körningar med samma testfrågor betraktas
som regressionstester efter modellförbättringar.

## 8. Resurshantering

Applikationen begränsar användningen till:

- 10 frågor per besökarsession
- 3 frågor per minut och serverprocess
- 30 frågor per rullande 24 timmar och serverprocess

Användningshistoriken lagras i serverns arbetsminne
och återställs vid omstart.

API-leverantörens egna begränsningar kan fortfarande
påverka applikationens tillgänglighet.

## 9. Metodval

SQLite valdes för enkel driftsättning utan en
separat databasserver.

Streamlit valdes för att möjliggöra utveckling
av ett interaktivt webbgränssnitt i Python.

Groq valdes för snabb inferens och möjlighet
att använda en kostnadsfri API-nivå.

SQL-baserade referensresultat valdes för att
möjliggöra systematisk och reproducerbar
utvärdering av AI-genererade svar.