"""Crea l'archivio SQL delle anagrafiche sintetiche, senza container o database.

Legge i soci e i quattro impianti dall'Excel. Deriva cabine, configurazioni, inverter e POD
con le stesse regole dei generatori, mantenendo i collegamenti socio/POD/impianto/configurazione.

L'archivio carica in un'unica transazione, nell'ordine delle chiavi esterne, le tabelle
anagrafica.cabine_primarie, configurazioni, impianti, inverter, pod e pod_soci.
Ogni tabella passa da una tabella temporanea con colonne esplicite e le righe mancanti
vengono inserite con ON CONFLICT DO NOTHING.
Attenzione: pod_soci referenzia anagrafica.soci, quindi i soci devono essere già importati.
"""

import argparse
import csv
import gzip
import hashlib
import json
import sys
import tempfile
from collections import Counter
from pathlib import Path

RADICE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RADICE / "modulo-ext-consumi-produzione"))
from comune import carica_dati
from pod.generatore import crea_pod


def unici(righe, chiave):
    # Una riga ripetuta è ammessa solo se identica: altrimenti l'Excel è incoerente.
    per_chiave = {}
    for riga in righe:
        precedente = per_chiave.setdefault(riga[chiave], riga)
        if precedente != riga:
            raise ValueError(f"Righe diverse con lo stesso {chiave}: {riga[chiave]}")
    return list(per_chiave.values())


def data_iso(valore):
    return valore.strftime("%Y-%m-%d")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path(__file__).parent / "output")
    args = parser.parse_args()
    destinazione = args.output / "anagrafiche.sql.gz"
    if destinazione.exists():
        parser.error("L'archivio esiste già: scegliere una cartella di output nuova")
    dataset = RADICE / "data/Buby_Green_Dataset_Completo.xlsx"
    config, impianti, soci = carica_dati(dataset)
    if config["prosumer_kwp"]:
        parser.error("Lo scenario attuale non comprende prosumer")
    impianti = unici(impianti, "id_impianto")
    impronta = hashlib.sha256(dataset.read_bytes()).hexdigest()
    manifesto = args.output / "manifesto.json"
    if manifesto.exists():
        storico = json.loads(manifesto.read_text())
        if storico["configurazione"] != config or storico["dataset_sha256"] != impronta:
            parser.error("Excel o configurazione diversi da quelli usati per le misure")

    punti = crea_pod(impianti, soci, config)
    soci_per_id = {riga["id_socio"]: riga for riga in soci}

    cabine, configurazioni, impianti_sql, inverter = [], [], [], []
    for impianto in impianti:
        codice = impianto["id_impianto"]
        numero = config["inverter_per_impianto"][codice]
        cabine.append([f"CP-SIM-{codice}", "CER-SIM-BUBY"])
        configurazioni.append([f"CFG-SIM-{codice}", f"CP-SIM-{codice}"])
        impianti_sql.append([codice, f"CFG-SIM-{codice}", impianto["nome_impianto"],
                             impianto["provincia"], impianto["potenza_kwp"],
                             impianto["performance_ratio"], data_iso(impianto["data_attivazione"])])
        for indice in range(1, numero + 1):
            inverter.append([f"{codice}-INV{indice:02d}", codice,
                             impianto["potenza_kwp"] / numero, 100])

    pod = [[punto["pod"], punto["ruolo"], punto["id_configurazione"],
            punto["id_impianto"] if punto["ruolo"] == "producer" else "",
            punto["potenza_fv_kwp"]] for punto in punti]
    pod_soci = [[punto["pod"], punto["id_socio"],
                 data_iso(soci_per_id[punto["id_socio"]]["data_adesione"]), ""]
                for punto in punti if punto["id_socio"]]

    # Ordine delle tabelle: ogni tabella referenzia solo quelle già caricate prima.
    tabelle = (
        ("cabine_primarie", (("id_cabina_primaria", "text"), ("id_cer", "text")), cabine),
        ("configurazioni", (("id_configurazione", "text"), ("id_cabina_primaria", "text")),
         configurazioni),
        ("impianti", (("id_impianto", "text"), ("id_configurazione", "text"), ("nome", "text"),
                      ("provincia", "text"), ("potenza_kwp", "numeric"),
                      ("performance_ratio", "numeric"), ("data_attivazione", "date")),
         impianti_sql),
        ("inverter", (("id_inverter", "text"), ("id_impianto", "text"),
                      ("potenza_dc_kwp", "numeric"), ("potenza_ac_nominale_kw", "numeric")),
         inverter),
        ("pod", (("pod", "text"), ("ruolo", "text"), ("id_configurazione", "text"),
                 ("id_impianto", "text"), ("potenza_fv_kwp", "numeric")), pod),
        ("pod_soci", (("pod", "text"), ("id_socio", "text"), ("valido_dal", "date"),
                      ("valido_al", "date")), pod_soci),
    )

    args.output.mkdir(parents=True, exist_ok=True)
    conteggi = Counter()
    # Prima completiamo il file temporaneo; solo dopo rendiamo visibile l'archivio.
    with tempfile.TemporaryDirectory(prefix=".anagrafiche-", dir=args.output) as temporanea:
        archivio = Path(temporanea) / "anagrafiche.sql.gz"
        with gzip.open(archivio, "wt", encoding="utf-8", newline="") as file:
            file.write("\\set ON_ERROR_STOP on\nBEGIN;\n")
            for nome, colonne, righe in tabelle:
                elenco = ", ".join(campo for campo, _ in colonne)
                definizione = ", ".join(f"{campo} {tipo}" for campo, tipo in colonne)
                file.write(f"CREATE TEMP TABLE seed_{nome} ({definizione}) ON COMMIT DROP;\n")
                file.write(f"COPY seed_{nome} ({elenco}) FROM STDIN WITH (FORMAT csv);\n")
                # Il campo vuoto diventa NULL con FORMAT csv.
                csv.writer(file, lineterminator="\n").writerows(righe)
                file.write("\\.\n")
                # Reimportare lo stesso archivio non crea doppioni né cambia dati esistenti.
                file.write(f"INSERT INTO anagrafica.{nome} ({elenco}) SELECT {elenco} "
                           f"FROM seed_{nome} ON CONFLICT DO NOTHING;\n")
                conteggi[nome] = len(righe)
            file.write("COMMIT;\n")
        archivio.rename(destinazione)
    print(f"Creato {destinazione}")
    print(json.dumps(conteggi, indent=2))


if __name__ == "__main__":
    main()
