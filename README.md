# Gestionale Dipendenti - dalla gestione dati all'analisi

Project work dell'Academy Data & AI (settimane 1 e 2). Il progetto parte da un gestionale dipendenti scritto in Python e arriva a una pipeline completa: un CSV con dati sporchi viene pulito con pandas, caricato in un database PostgreSQL, riassunto da alcune VIEW analitiche e trasformato in grafici con matplotlib.

## Cosa fa

- **Gestionale da terminale** (`src/gestionale.py`): inserimento, ricerca e visualizzazione dei dipendenti, media degli stipendi per reparto, aumento degli stipendi di chi è stato assunto nel 2020. I dati vengono letti e scritti sul database PostgreSQL con psycopg2 e salvati anche su CSV.
- **Pipeline ETL** (`src/etl_pipeline.py`): legge i CSV grezzi, li pulisce, li carica nel database, aggiorna le VIEW e verifica la coerenza dei dati caricati.
- **Grafici** (`src/grafici.py`): legge le VIEW con `pandas.read_sql()` e salva tre grafici PNG nella cartella `output/`.

## Struttura del progetto

```
gestionale_dipendenti/
├── data/
│   ├── raw/                 CSV grezzi (dipendenti_raw.csv, dipartimenti_raw.csv)
│   └── processed/           file generati dalla pipeline (non versionati)
├── output/                  grafici PNG
├── sql/
│   ├── 01_schema.sql        creazione delle tabelle
│   ├── 02_views.sql         VIEW analitiche
│   ├── 03_query_analisi.sql JOIN, aggregazioni, subquery, CASE WHEN
│   └── 04_controlli_qualita.sql  query di controllo dopo il caricamento
├── src/
│   ├── db.py                connessione al database
│   ├── etl_pipeline.py      pipeline ETL
│   ├── grafici.py           generazione dei grafici
│   └── gestionale.py        gestionale da terminale
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Database

Due tabelle collegate da chiave esterna:

- `dipartimento` (id_dipartimento, nome_reparto, sede, budget)
- `dipendente` (id_dipendente, nome, cognome, email, data_assunzione, stipendio, id_dipartimento)

Le VIEW analitiche:

- `vw_riepilogo_reparti`: numero dipendenti, stipendio medio, anzianità media, spesa in stipendi e budget per ogni reparto
- `vw_assunzioni_per_anno`: numero di assunzioni per anno
- `vw_fasce_stipendio`: dipendenti per reparto divisi in fasce di stipendio (bassa, media, alta)

## Installazione

1. Creare un database PostgreSQL chiamato `academy` (ad esempio da DBeaver o con `createdb academy`).
2. Creare e attivare l'ambiente virtuale, poi installare le librerie:

```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

3. Copiare `.env.example` in `.env` e inserire i parametri del proprio database. Il file `.env` non viene versionato.

## Utilizzo

Dalla cartella principale del progetto:

```
python src/etl_pipeline.py
python src/grafici.py
python src/gestionale.py
```

La pipeline può essere rilanciata più volte: i reparti e i dipendenti già presenti nel database non vengono inseriti di nuovo.

## Pipeline ETL

1. **Extract**: lettura di `data/raw/dipendenti_raw.csv` e `data/raw/dipartimenti_raw.csv`
2. **Transform**:
   - spazi e maiuscole uniformati su nomi, cognomi, email e reparti
   - stipendi con simbolo € e formato italiano (`2.500,00 €`) convertiti in numeri
   - date in formati diversi convertite in un unico formato
   - righe duplicate (stessa email) eliminate
   - stipendi mancanti sostituiti con la mediana del reparto
   - righe senza dati obbligatori o con reparto non riconosciuto scartate in `data/processed/dipendenti_scartati.csv`
3. **Load**: creazione delle tabelle, inserimento in una sola transazione con `pandas.to_sql()` e SQLAlchemy, aggiornamento delle VIEW
4. **Controlli**: esecuzione di `sql/04_controlli_qualita.sql` e confronto tra numero di righe e somma degli stipendi del CSV pulito con quelli presenti nel database

## Grafici

| Stipendio medio per reparto | Distribuzione per reparto | Assunzioni per anno |
|---|---|---|
| ![stipendio medio](output/stipendio_medio_reparto.png) | ![distribuzione](output/distribuzione_reparto.png) | ![assunzioni](output/assunzioni_per_anno.png) |

## Tecnologie

Python 3, PostgreSQL, pandas, matplotlib, psycopg2, SQLAlchemy, python-dotenv, Git.
