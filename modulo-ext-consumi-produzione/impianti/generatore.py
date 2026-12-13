"""Simula potenza e contatore di energia degli inverter dei quattro impianti."""

from pathlib import Path

from comune import (
    attendi_fino_a, campioni, carica_dati, leggi_json, potenza_impianto,
    prepara_stato, prossimo_intervallo, salva_misure, timestamp,
)


def main():
    config, impianti, _ = carica_dati()
    modello = leggi_json(Path(__file__).with_name("modello.json"))
    cartella, stato = prepara_stato("impianti", config)
    while True:
        inizio, fine = prossimo_intervallo(stato, config)
        attendi_fino_a(fine)
        messaggi = []
        for impianto in impianti:
            codice = impianto["id_impianto"]
            numero = config["inverter_per_impianto"][codice]
            potenza_w = potenza_impianto(fine, impianto, config) / numero
            # W × ore = Wh. Dividiamo la produzione fra inverter uguali.
            energia_wh = sum(
                potenza_impianto(istante, impianto, config) * ore
                for istante, ore in campioni(inizio, fine)
            ) / numero
            for indice in range(1, numero + 1):
                inverter = f"{codice}-INV{indice:02d}"
                totale = stato["contatori"].get(inverter, 0.0) + energia_wh
                stato["contatori"][inverter] = totale
                # Una copia per ogni lettura lascia il modello vuoto.
                messaggio = modello.copy()
                messaggio.update({
                    "id_impianto": codice,
                    "id_inverter": inverter,
                    "inizio_intervallo": timestamp(inizio),
                    "timestamp": timestamp(fine),
                    "potenza_ac_w": round(potenza_w, 2),
                    "energia_ac_intervallo_wh": round(energia_wh, 3),
                    "energia_ac_totale_wh": round(totale, 3),
                })
                messaggi.append(messaggio)
        salva_misure(cartella, stato, fine, messaggi)


if __name__ == "__main__":
    main()
