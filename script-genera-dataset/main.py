"""Prepara lo storico e i dieci CSV per il primo avvio di Buby."""

import hashlib
import json
import subprocess
import sys
from pathlib import Path

CARTELLA = Path(__file__).resolve().parent
RADICE = CARTELLA.parent
OUTPUT = CARTELLA / "output"


# Cosa produce ogni script, per mostrarlo a terminale mentre gira.
PRODUCE = {
    "misure.py": "le letture storiche di inverter e POD (output/storico.sql.gz), qualche minuto",
    "anagrafiche.py": "anagrafica di impianti, inverter e POD (output/anagrafiche.sql.gz)",
    "soci.py": "data/anagrafica-soci.csv",
    "dipendenti.py": "data/anagrafica-dipendenti.csv",
    "segnalazioni.py": "data/segnalazioni-soci.csv",
    "verbali.py": "data/verbali-assemblee.csv",
    "comunicazioni.py": "data/comunicazione-guasti.csv",
    "esporta-storico.py": "data/storico-misure.csv",
    "rendiconti.py": "data/consumi-soci-mensili.csv e data/rendiconti-buby-mensili.csv",
    "bollette.py": "data/bollette-soci-trimestrali.csv",
    "rimborsi.py": "data/rimborsi-soci-mensili.csv",
}


def esegui(script):
    print(f"\n→ Sto generando {PRODUCE[script]}", flush=True)
    subprocess.run([sys.executable, str(CARTELLA / script)], check=True)


def main():
    if not OUTPUT.exists():
        esegui("misure.py")
    else:
        richiesti = ("manifesto.json", "storico.sql.gz", "stato-impianti.json", "stato-pod.json")
        for nome in richiesti:
            if not (OUTPUT / nome).is_file():
                sys.exit(f"Storico incompleto: manca {OUTPUT / nome}. "
                         "Spostare la cartella output e rilanciare per ricrearlo.")
        manifesto = json.loads((OUTPUT / "manifesto.json").read_text())
        config = RADICE / "modulo-ext-consumi-produzione/config.json"
        dataset = RADICE / "data/Buby_Green_Dataset_Completo.xlsx"
        if (manifesto["configurazione"] != json.loads(config.read_text())
                or manifesto["dataset_sha256"] != hashlib.sha256(dataset.read_bytes()).hexdigest()):
            sys.exit("Lo storico usa un altro Excel o configurazione. "
                     "Spostare la cartella output e rilanciare per ricrearlo.")
        print("→ Riutilizzo lo storico già presente in script-genera-dataset/output/", flush=True)

    if not (OUTPUT / "anagrafiche.sql.gz").is_file():
        esegui("anagrafiche.py")
    for script in ("soci.py", "dipendenti.py", "segnalazioni.py", "verbali.py", "comunicazioni.py",
                   "esporta-storico.py", "rendiconti.py", "bollette.py", "rimborsi.py"):
        esegui(script)
    print("\nStorico generato! Torna alla guida!")


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as errore:
        sys.exit(errore.returncode)
