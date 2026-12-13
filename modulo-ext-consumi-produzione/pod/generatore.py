"""Simula le misure di rete dei POD consumer, producer e prosumer."""

from copy import deepcopy
from pathlib import Path

from comune import (
    COORDINATE, attendi_fino_a, campioni, carica_dati, leggi_json,
    potenza_consumo, potenza_fv, potenza_impianto, prepara_stato,
    prossimo_intervallo, salva_misure, timestamp,
)


def crea_pod(impianti, soci, config):
    pod = []
    for impianto in impianti:
        numero = int(impianto["id_impianto"].removeprefix("IMP"))
        pod.append({
            "pod": f"IT000E{90000000 + numero:08d}",
            "ruolo": "producer", "id_socio": None,
            "id_impianto": impianto["id_impianto"],
            "provincia": impianto["provincia"],
            "potenza_fv_kwp": impianto["potenza_kwp"],
        })
    for socio in soci:
        if socio["stato"] != "attivo":
            continue
        numero = int(socio["id_socio"].removeprefix("SOC"))
        kwp = config["prosumer_kwp"].get(socio["id_socio"], 0)
        pod.append({
            "pod": f"IT000E{numero:08d}",
            "ruolo": "prosumer" if kwp else "consumer",
            "id_socio": socio["id_socio"],
            "id_impianto": socio["id_impianto"],
            "provincia": socio["provincia"], "potenza_fv_kwp": kwp,
        })
    for punto in pod:
        # Il raggruppamento dell'Excel diventa una configurazione di esempio.
        punto["id_cer"] = "CER-SIM-BUBY"
        punto["id_configurazione"] = f"CFG-SIM-{punto['id_impianto']}"
        punto["id_cabina_primaria"] = f"CP-SIM-{punto['id_impianto']}"
    return pod


def misura_scambi(punto, inizio, fine, impianti, soci, config):
    prelievo_kwh = 0.0
    immissione_kwh = 0.0
    for istante, ore in campioni(inizio, fine):
        if punto["ruolo"] == "producer":
            impianto = impianti[punto["id_impianto"]]
            produzione_w = potenza_impianto(istante, impianto, config)
            consumo_w = impianto["potenza_kwp"]  # Ausiliari: 1 W per kWp installato.
        else:
            socio = soci[punto["id_socio"]]
            consumo_w = potenza_consumo(istante, socio)
            produzione_w = potenza_fv(istante, punto["potenza_fv_kwp"], punto["provincia"])
        # Prima si autoconsuma; la differenza passa attraverso il contatore.
        saldo_w = consumo_w - produzione_w
        prelievo_kwh += max(saldo_w, 0) * ore / 1000
        immissione_kwh += max(-saldo_w, 0) * ore / 1000
    return prelievo_kwh, immissione_kwh


def crea_messaggio(modello, punto, inizio, fine, prelievo, immissione, totali):
    messaggio = deepcopy(modello)
    dati = messaggio["UrbanDataset"]
    latitudine, longitudine = COORDINATE[punto["provincia"]]
    dati["context"]["timestamp"] = timestamp(fine)
    dati["context"]["coordinates"].update(latitude=latitudine, longitude=longitudine)
    proprieta = {
        "PODID": punto["pod"],
        "EnergyCommunityID": punto["id_cer"],
        "PrimarySubstationID": punto["id_cabina_primaria"],
        "WithdrawnActiveEnergy": round(prelievo, 6),
        "WithdrawnActiveEnergyReading": round(totali["prelievo"], 6),
        "FeedInActiveEnergy": round(immissione, 6),
        "FeedInActiveEnergyReading": round(totali["immissione"], 6),
    }
    dati["values"]["line"] = [{
        "id": 1,
        "period": {"start_ts": timestamp(inizio), "end_ts": timestamp(fine)},
        # ENEA richiede stringhe in "val", anche quando il dato è numerico.
        "property": [{"name": nome, "val": str(valore)} for nome, valore in proprieta.items()],
    }]
    return messaggio


def main():
    config, impianti, soci = carica_dati()
    punti = crea_pod(impianti, soci, config)
    impianti = {riga["id_impianto"]: riga for riga in impianti}
    soci = {riga["id_socio"]: riga for riga in soci}
    modello = leggi_json(Path(__file__).with_name("modello.json"))
    cartella, stato = prepara_stato("pod", config)

    while True:
        inizio, fine = prossimo_intervallo(stato, config)
        attendi_fino_a(fine)
        messaggi = []
        for punto in punti:
            prelievo, immissione = misura_scambi(punto, inizio, fine, impianti, soci, config)
            totali = stato["contatori"].setdefault(punto["pod"], {"prelievo": 0.0, "immissione": 0.0})
            totali["prelievo"] += prelievo
            totali["immissione"] += immissione
            messaggi.append(crea_messaggio(modello, punto, inizio, fine, prelievo, immissione, totali))
        salva_misure(cartella, stato, fine, messaggi)


if __name__ == "__main__":
    main()
