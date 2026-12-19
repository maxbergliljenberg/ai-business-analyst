# AI Business Analyst

AI-driven webbapplikation för företagsekonomisk analys
och beslutsstöd.

Utvecklad av Max Berg Liljenberg.

## Bakgrund och syfte

Projektet undersöker hur generativ AI kan användas
för att göra företagsdata tillgänglig för användare
utan krav på SQL-kunskaper.

Genom naturligt språk kan användaren analysera
försäljning, lönsamhet, produkter, kunder och
geografiska marknader.

## Funktionalitet

- Interaktiv AI-chatt på svenska och engelska
- Automatisk generering och validering av SQL
- Företagsekonomisk analys
- Automatiserad datavisualisering
- Konversationshistorik och följdfrågor
- Hantering av otydliga frågor och saknade data
- Utvärderingssida med 50 testfrågor
- Användningsbegränsningar för API-anrop

## Teknisk arkitektur

Användarfråga
→ LLM och SQL-generering
→ SQL-validering
→ Skrivskyddad SQLite-databas
→ Resultatbearbetning
→ AI-tolkning och visualisering

## Teknik

| Teknik | Användningsområde |
|---|---|
| Python | Applikationslogik |
| SQL | Databearbetning och analys |
| SQLite | Relationsdatabas |
| Groq API | Anslutning till språkmodellen |
| GPT-OSS 120B | Text-to-SQL och analys |
| Pandas | Databearbetning |
| Plotly | Interaktiv datavisualisering |
| Streamlit | Webbgränssnitt |
| SQLGlot | SQL-validering |
| Pytest | Automatiserade tester |

## Datakälla

Microsoft AdventureWorks Data Warehouse.

- 60 398 orderrader
- 27 659 unika order
- 18 484 kunder
- 9 relationsdatabastabeller
- Försäljningsperiod: 2010-12-29 till 2014-01-28

AdventureWorks är en historisk exempeldatauppsättning.

### Källa och licens

- Ursprunglig datakälla: Microsoft AdventureWorksDW
- Repository: https://github.com/microsoft/sql-server-samples
- Licens: MIT
- Copyright: Microsoft Corporation
- Licensinformation: [Microsofts licens](docs/adventureworks_license.txt)

Databasen har bearbetats och anpassats till SQLite
för användning i detta projekt.

## AI-utvärdering

Den första utvärderingen omfattade 50 testfrågor
med SQL-baserade referensresultat.

| Mätvärde | Prompt V1 |
|---|---:|
| Testfrågor | 50 |
| Godkända | 48 |
| Felaktiga svar | 1 |
| Tekniska fel | 1 |
| Total framgångsgrad | 96 % |

En senare regressionskörning av prompt V2 resulterade
i 17 godkända frågor och 33 API-relaterade fel på
grund av användningsgränser.

En fullständig utvärdering av V2 återstår därför.

## Säkerhet

- Skrivskyddad databasanslutning
- Validering av AI-genererad SQL
- Begränsad frågekörningstid
- Begränsning av resultatstorlek
- API-nycklar lagras utanför versionshanteringen
- Användningsgränser per session och serverprocess

## Automatiserade tester

13 automatiserade tester har genomförts med
godkänt resultat.

## Begränsningar

- Analysen är begränsad till tillgängliga data.
- Språkmodellen kan generera felaktiga SQL-frågor.
- AI-genererade tolkningar kan innehålla fel.
- AdventureWorks representerar historisk exempeldata.
- API-tjänsten har användningsbegränsningar.
- Monetära belopp hanteras enligt projektets
  dokumenterade valutaantaganden.

## Lokal installation

Installera projektets beroenden:

```bash
pip install -r requirements.txt
```

Skapa en lokal `.env`-fil med följande variabel:

```env
GROQ_API_KEY=din_api_nyckel
```

Säkerställ att projektets SQLite-databas finns
i avsedd datamapp.

Starta applikationen:

```bash
python -m streamlit run app.py
```

Kör automatiserade tester:

```bash
python -m pytest -q
```

## Utvecklare

Max Berg Liljenberg

Företagsekonomi med inriktning Business Intelligence,
Högskolan Kristianstad.