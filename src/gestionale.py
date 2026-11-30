import csv

import psycopg2

from db import BASE, connetti

FILE_CSV = BASE / "data" / "processed" / "gestionale_dipendenti.csv"

nome = []
cognome = []
nome_reparto = []
stipendio = []
dentro = True


def carica_csv():
    try:
        with open(FILE_CSV, "r", newline="", encoding="utf-8") as file:
            lettore = csv.DictReader(file)
            for riga in lettore:
                nome.append(riga["nome"])
                cognome.append(riga["cognome"])
                nome_reparto.append(riga["nome_reparto"])
                stipendio.append(float(riga["stipendio"]))
    except FileNotFoundError:
        pass


def salva_csv():
    try:
        FILE_CSV.parent.mkdir(parents=True, exist_ok=True)
        with open(FILE_CSV, "w", newline="", encoding="utf-8") as file:
            scrittore = csv.DictWriter(file, fieldnames=["nome", "cognome", "nome_reparto", "stipendio"])
            scrittore.writeheader()
            for i in range(len(nome)):
                scrittore.writerow({
                    "nome": nome[i],
                    "cognome": cognome[i],
                    "nome_reparto": nome_reparto[i],
                    "stipendio": stipendio[i]
                })
    except OSError as e:
        print("Errore nel salvataggio del file CSV:", e)


def carica_db():
    nome.clear()
    cognome.clear()
    nome_reparto.clear()
    stipendio.clear()
    try:
        conn = connetti()
        cur = conn.cursor()
        cur.execute("""
            select d.nome, d.cognome, coalesce(dip.nome_reparto, 'Nessun reparto'), d.stipendio
            from dipendente d
            left join dipartimento dip on d.id_dipartimento = dip.id_dipartimento
            order by d.id_dipendente
        """)
        for riga in cur.fetchall():
            nome.append(riga[0])
            cognome.append(riga[1])
            nome_reparto.append(riga[2])
            stipendio.append(float(riga[3]) if riga[3] is not None else 0.0)
        cur.close()
        conn.close()
    except psycopg2.Error as e:
        print("Errore nel caricamento dal database:", e)


def inserisci_dipendente(n, c, email, data_ass, reparto, stip):
    try:
        conn = connetti()
        cur = conn.cursor()
        cur.execute(
            "insert into dipendente (nome, cognome, email, data_assunzione, stipendio, id_dipartimento) "
            "values (%s, %s, %s, %s, %s, (select id_dipartimento from dipartimento where nome_reparto = %s))",
            (n, c, email, data_ass, stip, reparto)
        )
        conn.commit()
        cur.close()
        conn.close()
    except psycopg2.Error as e:
        print("Errore nell'inserimento:", e)


def media_per_reparto(reparto):
    try:
        conn = connetti()
        cur = conn.cursor()
        cur.execute("""
            select d.nome, d.cognome, d.stipendio
            from dipendente d
            inner join dipartimento dip on d.id_dipartimento = dip.id_dipartimento
            where dip.nome_reparto = %s
            order by d.cognome
        """, (reparto,))
        righe = cur.fetchall()
        cur.close()
        conn.close()
        if len(righe) == 0:
            print("\n=== Nessun dipendente trovato per questo reparto ===\n")
        else:
            for riga in righe:
                print("Nome:", riga[0], "Cognome:", riga[1], "Stipendio:", riga[2])
            media = sum(float(r[2] or 0) for r in righe) / len(righe)
            print("Reparto:", reparto, "- Stipendio medio:", round(media, 2))
    except psycopg2.Error as e:
        print("Errore nella lettura dal database:", e)


def aggiorna_stipendi_2020(percentuale):
    try:
        conn = connetti()
        cur = conn.cursor()
        cur.execute(
            "update dipendente set stipendio = stipendio * (1 + %s / 100.0) "
            "where extract(year from data_assunzione) = 2020",
            (percentuale,)
        )
        conn.commit()
        cur.close()
        conn.close()
    except psycopg2.Error as e:
        print("Errore nell'aggiornamento:", e)


carica_db()


while dentro:
    scelta = int(input(
        "Che operazione vuoi effettuare? (1-6)\n"
        " 1-Aggiungi dipendenti\n"
        " 2-Ricerca dipendenti\n"
        " 3-Visualizza tutti i dipendenti\n"
        " 4-Media stipendi per reparto\n"
        " 5-Aggiorna stipendi assunti nel 2020\n"
        " 6- Esci"
    ))
    rest = 0;
    match scelta:
        case 1:
            ndip = int(input("Quanti dipendenti vuoi inserire nel gestionale?: "))
            for i in range(ndip):
                print("Dipendente numero", i + 1)
                nome.append(input("Inserisci nome dipendente: "))
                cognome.append(input("Inserisci cognome dipendente: "))
                nome_reparto.append(input("Inserisci nome reparto del dipendente: "))
                stipendio.append(float(input("Inserisci stipendio del dipendente: ")))
                email = input("Inserisci email dipendente: ")
                data_ass = input("Inserisci data assunzione (AAAA-MM-GG): ")
                inserisci_dipendente(nome[-1], cognome[-1], email, data_ass, nome_reparto[-1], stipendio[-1])
            salva_csv()

        case 2:
            print(" ==== RICERCA DIPENDENTI ====")
            ric = input("Inserisci cognome da ricercare: ")
            for i in range(len(cognome)):
                if ric == cognome[i]:
                      rest = rest+1;
                      print(
                            "Dipendente n.", str(i + 1),
                            "Nome:", nome[i],
                            "Cognome:", cognome[i],
                            "Nome reparto:", str(nome_reparto[i]),
                            "Stipendio:", str(stipendio[i])
                                    )
                if rest == 0:
                    print("\n=== Nessun dipendente trovato con questo cognome ===\n")

        case 3:
            print(" ==== VISUALIZZAZIONE DIPENDENTI ====")
            indici_ordinati = sorted(range(len(nome)), key=lambda idx: str(nome_reparto[idx]).lower())
            for pos, i in enumerate(indici_ordinati):
                print(
                    "Dipendente n.", str(pos + 1),
                    "Nome:", nome[i],
                    "Cognome:", cognome[i],
                    "Nome reparto:", str(nome_reparto[i]),
                    "Stipendio:", str(stipendio[i])
                )
        case 4:
            print(" ==== MEDIA STIPENDI PER REPARTO ====")
            rep = input("Inserisci nome reparto: ")
            media_per_reparto(rep)

        case 5:
            print(" ==== AGGIORNAMENTO STIPENDI ASSUNTI NEL 2020 ====")
            perc = float(input("Inserisci la percentuale di aumento (es. 5): "))
            aggiorna_stipendi_2020(perc)
            carica_db()
            salva_csv()

        case 6:
            print("Esco dalla gestione dei dipendenti.")
            dentro = False
        case _:
            print("Scelta non valida, riprovare!")

print("Sono fuori")
