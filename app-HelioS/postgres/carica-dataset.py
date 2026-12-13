"""Avvia PostgreSQL e carica il dataset generato da script-genera-dataset.

Funziona su Windows, Linux e macOS senza dipendere da bash o gzip di sistema.
Su un volume nuovo le migrazioni creano da sole schemi, tabelle e ruoli.
"""

import gzip
import shutil
import subprocess
import sys
from pathlib import Path

RADICE = Path(__file__).resolve().parents[2]
COMPOSE = ["docker", "compose", "-f", "app-HelioS/compose.yaml"]
PSQL = [
    *COMPOSE,
    "exec",
    "-T",
    "-e",
    "PGOPTIONS=--client-min-messages=warning",
    "postgres",
    "psql",
    "-X",
    "-q",
    "-v",
    "ON_ERROR_STOP=1",
    "-U",
    "admin",
    "-d",
    "helios",
]


def passo(testo: str) -> None:
    """Stampa l'intestazione del passo corrente."""
    print(f"\n→ {testo}", flush=True)


def richiedi_file(percorso_rel: str) -> Path:
    """Restituisce il percorso assoluto verificando che il file esista."""
    percorso = RADICE / percorso_rel
    if not percorso.is_file():
        sys.exit(f"File mancante: {percorso_rel}. Genera prima il dataset.")
    return percorso


def esegui_db(*args: str, stdin=None) -> None:
    """Esegue psql nel container postgres con gli argomenti indicati."""
    subprocess.run([*PSQL, *args], cwd=RADICE, stdin=stdin, check=True)


def carica_csv(sql: str, csv_rel: str) -> None:
    """Carica un file CSV tramite lo script SQL corrispondente in /importa."""
    percorso = richiedi_file(csv_rel)
    print(f"   Sto caricando {csv_rel}", flush=True)
    with percorso.open("rb") as file:
        esegui_db("-1", "-f", f"/importa/{sql}", stdin=file)


def carica_gzip(gz_rel: str, nota: str = "") -> None:
    """Decomprime in streaming un archivio .sql.gz dentro psql."""
    percorso = richiedi_file(gz_rel)
    print(f"   Sto caricando {gz_rel}{nota}", flush=True)
    proc = subprocess.Popen(PSQL, cwd=RADICE, stdin=subprocess.PIPE)
    assert proc.stdin is not None
    try:
        with gzip.open(percorso, "rb") as sorgente:
            shutil.copyfileobj(sorgente, proc.stdin, length=1024 * 1024)
    except BrokenPipeError:
        pass
    finally:
        try:
            proc.stdin.close()
        except OSError:
            pass
    codice = proc.wait()
    if codice != 0:
        raise subprocess.CalledProcessError(codice, PSQL)


def main() -> None:
    """Avvia PostgreSQL e importa anagrafiche, misure storiche, dati economici e attività."""
    passo("Sto avviando PostgreSQL (al primo avvio crea schemi, tabelle e ruoli)")
    subprocess.run([*COMPOSE, "up", "-d", "--wait", "postgres"], cwd=RADICE, check=True)

    passo("Anagrafica: soci, dipendenti, impianti, inverter e POD")
    carica_csv("soci.sql", "data/anagrafica-soci.csv")
    carica_csv("dipendenti.sql", "data/anagrafica-dipendenti.csv")
    carica_gzip("script-genera-dataset/output/anagrafiche.sql.gz")

    passo("Misure storiche di inverter e POD, un anno di letture ogni 15 minuti")
    carica_gzip("script-genera-dataset/output/storico.sql.gz", " (qualche minuto)")

    passo("Dati economici: rendiconti, bollette e rimborsi")
    carica_csv("rendiconti.sql", "data/rendiconti-buby-mensili.csv")
    carica_csv("bollette.sql", "data/bollette-soci-trimestrali.csv")
    carica_csv("rimborsi.sql", "data/rimborsi-soci-mensili.csv")

    passo("Attività: segnalazioni, verbali e comunicazioni")
    carica_csv("segnalazioni.sql", "data/segnalazioni-soci.csv")
    carica_csv("verbali.sql", "data/verbali-assemblee.csv")
    carica_csv("comunicazioni.sql", "data/comunicazione-guasti.csv")

    passo("Sto calcolando gli aggregati per ora, giorno e mese (per i grafici dei portali)")
    esegui_db("-f", "/importa/aggiorna-aggregati.sql")

    print("\nDataset caricato in PostgreSQL.", flush=True)


if __name__ == "__main__":
    try:
        main()
    except FileNotFoundError:
        sys.exit("Comando 'docker' non trovato nel PATH. Avvia Docker Desktop e riprova.")
    except subprocess.CalledProcessError as errore:
        sys.exit(errore.returncode)
