import pandas as pd
import matplotlib.pyplot as plt

from db import BASE, crea_engine

OUTPUT = BASE / "output"

COLORE = "#2a6f97"
COLORI_TORTA = ["#2a6f97", "#61a5c2", "#89c2d9", "#e9a23b", "#d9534f", "#6c757d"]


def estrai_viste(engine):
    riepilogo = pd.read_sql("select * from vw_riepilogo_reparti order by stipendio_medio desc", engine)
    assunzioni = pd.read_sql("select * from vw_assunzioni_per_anno", engine)
    return riepilogo, assunzioni


def grafico_stipendio_medio(df):
    fig, ax = plt.subplots(figsize=(9, 5.5))
    barre = ax.bar(df["nome_reparto"], df["stipendio_medio"], color=COLORE)
    ax.bar_label(barre, labels=[f"{v:,.0f}".replace(",", ".") for v in df["stipendio_medio"]], padding=3)
    ax.set_title("Stipendio medio per reparto")
    ax.set_xlabel("Reparto")
    ax.set_ylabel("Stipendio medio (€)")
    ax.set_ylim(0, df["stipendio_medio"].max() * 1.15)
    ax.grid(axis="y", alpha=0.3)
    ax.set_axisbelow(True)
    plt.xticks(rotation=30, ha="right")
    fig.tight_layout()
    fig.savefig(OUTPUT / "stipendio_medio_reparto.png", dpi=150)
    plt.close(fig)


def grafico_distribuzione(df):
    fig, ax = plt.subplots(figsize=(7, 7))
    ax.pie(
        df["numero_dipendenti"],
        labels=df["nome_reparto"],
        autopct="%1.1f%%",
        startangle=90,
        colors=COLORI_TORTA[:len(df)],
        wedgeprops={"edgecolor": "white"}
    )
    ax.set_title("Distribuzione dei dipendenti per reparto")
    fig.tight_layout()
    fig.savefig(OUTPUT / "distribuzione_reparto.png", dpi=150)
    plt.close(fig)


def grafico_assunzioni(df):
    fig, ax = plt.subplots(figsize=(9, 5.5))
    ax.plot(df["anno"], df["numero_assunzioni"], marker="o", color=COLORE, linewidth=2)
    ax.set_title("Assunzioni per anno")
    ax.set_xlabel("Anno")
    ax.set_ylabel("Numero di assunzioni")
    ax.set_xticks(df["anno"])
    ax.set_ylim(0, df["numero_assunzioni"].max() + 2)
    ax.grid(alpha=0.3)
    plt.xticks(rotation=45)
    fig.tight_layout()
    fig.savefig(OUTPUT / "assunzioni_per_anno.png", dpi=150)
    plt.close(fig)


def main():
    OUTPUT.mkdir(exist_ok=True)
    engine = crea_engine()
    riepilogo, assunzioni = estrai_viste(engine)
    grafico_stipendio_medio(riepilogo)
    grafico_distribuzione(riepilogo)
    grafico_assunzioni(assunzioni)
    print("Grafici salvati in", OUTPUT)


if __name__ == "__main__":
    main()
