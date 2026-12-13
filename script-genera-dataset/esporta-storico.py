"""Riunisce le due serie dello storico in un CSV, una misura per riga."""

import csv
import gzip
import json
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory

RADICE = Path(__file__).resolve().parents[1]
ARCHIVI = RADICE / "script-genera-dataset/output"
CAMPI = {
    "misure_inverter": "id_inverter inizio fine id_impianto potenza_ac_w energia_ac_totale_wh energia_ac_intervallo_wh",
    "misure_pod": "pod inizio fine id_cer id_cabina_primaria prelievo_kwh immissione_kwh prelievo_totale_kwh immissione_totale_kwh",
}


def main():
    destinazione = RADICE / "data/storico-misure.csv"
    conteggi = Counter()
    # Le serie condividono un'intestazione. Le colonne estranee alla misura restano vuote.
    colonne = list(dict.fromkeys(" ".join(CAMPI.values()).split()))
    with TemporaryDirectory(dir=destinazione.parent) as directory:
        percorso = Path(directory) / destinazione.name
        with percorso.open("w", newline="", encoding="utf-8") as file:
            csv_out = csv.DictWriter(file, ["serie", *colonne], lineterminator="\n")
            csv_out.writeheader()
            with gzip.open(ARCHIVI / "storico.sql.gz", "rt", encoding="utf-8") as archivio:
                for linea in archivio:
                    # Il blocco è "COPY seed_<serie> (colonne) FROM STDIN": la serie è il token dopo COPY.
                    if linea.startswith("COPY seed_"):
                        serie = linea.split()[1].removeprefix("seed_")
                        campi = CAMPI[serie].split()
                        # Ogni blocco COPY contiene già misure in formato CSV.
                        for valori in csv.reader(iter(archivio.readline, "\\.\n")):
                            riga = dict(zip(campi, valori, strict=True))
                            csv_out.writerow({"serie": serie, **riga})
                            conteggi[serie] += 1
        attesi = json.loads((ARCHIVI / "manifesto.json").read_text())["righe"]
        if conteggi != attesi:
            raise ValueError("Il numero di misure esportate differisce dal manifesto")
        percorso.replace(destinazione)
    print(f"Esportate {sum(conteggi.values())} misure in {destinazione.name}")


if __name__ == "__main__":
    main()
