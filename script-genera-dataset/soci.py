"""Crea recapiti dimostrativi stabili a partire dagli identificativi dei soci."""

import csv
from pathlib import Path
from tempfile import TemporaryDirectory

from openpyxl import load_workbook

DATI = Path(__file__).resolve().parents[1] / "data"
NOMI = ("Giulia", "Luca", "Sara", "Paolo", "Elena", "Marco", "Anna", "Davide",
        "Laura", "Andrea", "Emma", "Simone")
COGNOMI = ("Ferrero", "Costa", "Bruno", "Riva", "Gallo", "Serra", "Ferri", "Fontana",
           "Marino", "Greco", "Rossi", "Moretti")


def main():
    libro = load_workbook(DATI / "Buby_Green_Dataset_Completo.xlsx", read_only=True, data_only=True)
    try:
        righe = libro["soci"].values
        colonne = next(righe)
        soci = [dict(zip(colonne, riga, strict=True)) for riga in righe]
    finally:
        libro.close()
    with TemporaryDirectory(dir=DATI) as directory:
        percorso = Path(directory) / "anagrafica-soci.csv"
        with percorso.open("w", encoding="utf-8", newline="") as file:
            csv_out = csv.writer(file)
            csv_out.writerow(("id_socio", "nome", "cognome", "denominazione", "email", "telefono",
                              "tipologia", "provincia", "data_adesione", "potenza_contrattuale_kw"))
            for socio in soci:
                codice = socio["id_socio"]
                numero = int(codice.removeprefix("SOC"))
                gruppo, posizione = divmod(numero - 1, len(NOMI))
                nome, cognome = NOMI[posizione], COGNOMI[(gruppo + posizione) % len(COGNOMI)]
                denominazione = {"famiglia": f"{nome} {cognome}",
                                 "impresa": f"Laboratorio {cognome} {numero}",
                                 "ente": f"Associazione {cognome} {numero}"}[socio["tipologia"]]
                csv_out.writerow((codice, nome, cognome, denominazione,
                                  f"{codice.lower()}@example.invalid", f"+39 000 {numero:07d}",
                                  socio["tipologia"], socio["provincia"],
                                  socio["data_adesione"].strftime("%Y-%m-%d"),
                                  socio["potenza_contrattuale_kw"]))
        percorso.replace(DATI / percorso.name)
    print(f"Generati i recapiti per {len(soci)} soci")


if __name__ == "__main__":
    main()
