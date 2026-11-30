from datetime import datetime

import pandas as pd
from sqlalchemy import text

from db import BASE, crea_engine

RAW = BASE / "data" / "raw"
PROCESSED = BASE / "data" / "processed"
SQL = BASE / "sql"

FORMATI_DATA = ["%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y", "%Y/%m/%d"]


def pulisci_numero(valore):
    if pd.isna(valore):
        return None
    testo = str(valore).replace("€", "").replace(" ", "").strip()
    if testo == "":
        return None
    if "," in testo:
        testo = testo.replace(".", "").replace(",", ".")
    elif "." in testo and len(testo.split(".")[-1]) == 3:
        testo = testo.replace(".", "")
    try:
        return float(testo)
    except ValueError:
        return None


def pulisci_data(valore):
    if pd.isna(valore):
        return None
    testo = str(valore).strip()
    for formato in FORMATI_DATA:
        try:
            return datetime.strptime(testo, formato).date()
        except ValueError:
            continue
    return None


def estrai():
    dipendenti = pd.read_csv(RAW / "dipendenti_raw.csv", dtype=str)
    dipartimenti = pd.read_csv(RAW / "dipartimenti_raw.csv", dtype=str)
    return dipendenti, dipartimenti


def trasforma_dipartimenti(df):
    df = df.copy()
    df["nome_reparto"] = df["nome_reparto"].str.strip().str.title()
    df["sede"] = df["sede"].str.strip().str.title()
    df["budget"] = df["budget"].apply(pulisci_numero)
    df = df.drop_duplicates(subset="nome_reparto")
    return df


def trasforma_dipendenti(df, reparti_validi):
    df = df.copy()
    df.columns = [c.strip().lower() for c in df.columns]

    df["nome"] = df["nome"].str.strip().str.title()
    df["cognome"] = df["cognome"].str.strip().str.title()
    df["email"] = df["email"].str.strip().str.lower()
    df["reparto"] = df["reparto"].str.strip().str.title()
    df["stipendio"] = df["stipendio"].apply(pulisci_numero)
    df["data_assunzione"] = df["data_assunzione"].apply(pulisci_data)

    dati_mancanti = df["email"].isna() | df["nome"].isna() | df["cognome"].isna()
    reparto_sconosciuto = ~df["reparto"].isin(reparti_validi)

    scarti = df[dati_mancanti | reparto_sconosciuto].copy()
    scarti["motivo"] = ["Dati obbligatori mancanti" if m else "Reparto non riconosciuto"
                        for m in dati_mancanti[scarti.index]]

    validi = df[~(dati_mancanti | reparto_sconosciuto)].copy()
    prima = len(validi)
    validi = validi.drop_duplicates(subset="email", keep="first")
    doppioni = prima - len(validi)

    validi.loc[validi["stipendio"] <= 0, "stipendio"] = None
    mediane = validi.groupby("reparto")["stipendio"].transform("median")
    validi["stipendio"] = validi["stipendio"].fillna(mediane)

    return validi, scarti, doppioni


def carica(engine, reparti, dipendenti):
    with engine.begin() as conn:
        conn.exec_driver_sql((SQL / "01_schema.sql").read_text(encoding="utf-8"))

        esistenti = pd.read_sql("select nome_reparto from dipartimento", conn)
        nuovi_reparti = reparti[~reparti["nome_reparto"].isin(esistenti["nome_reparto"])]
        nuovi_reparti.to_sql("dipartimento", conn, if_exists="append", index=False)

        mappa = pd.read_sql("select id_dipartimento, nome_reparto from dipartimento", conn)
        mappa = mappa.rename(columns={"nome_reparto": "reparto"})
        dip = dipendenti.merge(mappa, on="reparto", how="left")
        dip = dip[["nome", "cognome", "email", "data_assunzione", "stipendio", "id_dipartimento"]]

        presenti = pd.read_sql("select email from dipendente", conn)
        nuovi_dip = dip[~dip["email"].isin(presenti["email"])]
        nuovi_dip.to_sql("dipendente", conn, if_exists="append", index=False)

        conn.exec_driver_sql((SQL / "02_views.sql").read_text(encoding="utf-8"))

    return len(nuovi_reparti), len(nuovi_dip)


def verifica(engine, validi):
    print("\n=== CONTROLLI DI QUALITA' ===")
    controlli = (SQL / "04_controlli_qualita.sql").read_text(encoding="utf-8")
    with engine.connect() as conn:
        for istruzione in controlli.split(";"):
            if istruzione.strip() == "":
                continue
            controllo, anomalie = conn.exec_driver_sql(istruzione).fetchone()
            esito = "OK" if anomalie == 0 else "DA VERIFICARE"
            print(f"{controllo}: {anomalie} [{esito}]")

        emails = list(validi["email"])
        nel_db, somma_db = conn.execute(
            text("select count(*), coalesce(sum(stipendio), 0) from dipendente where email = any(:emails)"),
            {"emails": emails}
        ).fetchone()

    print("\n=== RICONCILIAZIONE CSV - DATABASE ===")
    print("Dipendenti validi nel CSV:", len(validi))
    print("Dipendenti presenti nel database:", nel_db)
    print("Somma stipendi CSV:", round(validi["stipendio"].sum(), 2))
    print("Somma stipendi database:", round(somma_db, 2))
    if nel_db == len(validi) and round(somma_db, 2) == round(validi["stipendio"].sum(), 2):
        print("Esito: i dati coincidono")
    else:
        print("Esito: differenze tra CSV e database")


def main():
    dipendenti_raw, dipartimenti_raw = estrai()
    print("Righe dipendenti lette:", len(dipendenti_raw))
    print("Righe dipartimenti lette:", len(dipartimenti_raw))

    reparti = trasforma_dipartimenti(dipartimenti_raw)
    validi, scarti, doppioni = trasforma_dipendenti(dipendenti_raw, set(reparti["nome_reparto"]))
    print("Righe duplicate eliminate:", doppioni)
    print("Righe scartate:", len(scarti))
    print("Righe valide:", len(validi))

    PROCESSED.mkdir(parents=True, exist_ok=True)
    validi.to_csv(PROCESSED / "dipendenti_puliti.csv", index=False)
    scarti.to_csv(PROCESSED / "dipendenti_scartati.csv", index=False)

    engine = crea_engine()
    nuovi_reparti, nuovi_dipendenti = carica(engine, reparti, validi)
    print("Reparti inseriti:", nuovi_reparti)
    print("Dipendenti inseriti:", nuovi_dipendenti)
    print("Viste analitiche aggiornate")

    verifica(engine, validi)


if __name__ == "__main__":
    main()
