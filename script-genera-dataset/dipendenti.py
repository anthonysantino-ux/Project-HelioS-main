"""Crea l'anagrafica dimostrativa dei dipendenti di Buby con codici fiscali fittizi ma validi."""

import csv
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory

DATI = Path(__file__).resolve().parents[1] / "data"
COLONNE = ("id_dipendente", "nome", "cognome", "sesso", "data_nascita", "comune_nascita",
           "codice_fiscale", "indirizzo", "cap", "comune", "provincia", "email", "telefono",
           "ruolo", "data_assunzione", "attivo")

# Cap, sigla e codice catastale dei capoluoghi usati come residenza e luogo di nascita
COMUNI = {
    "Torino": {"provincia": "TO", "cap": "10121", "codice_catastale": "L219"},
    "Asti": {"provincia": "AT", "cap": "14100", "codice_catastale": "A479"},
    "Cuneo": {"provincia": "CN", "cap": "12100", "codice_catastale": "D205"},
    "Alessandria": {"provincia": "AL", "cap": "15121", "codice_catastale": "A182"},
}

# Mese di nascita: lettera del codice fiscale per gennaio, febbraio, ..., dicembre
LETTERE_MESI = "ABCDEHLMPRST"
# Valori del carattere di controllo nelle posizioni dispari (1ª, 3ª, ...) e pari del codice
VALORI_DISPARI = dict(zip("0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ",
                          (1, 0, 5, 7, 9, 13, 15, 17, 19, 21,
                           1, 0, 5, 7, 9, 13, 15, 17, 19, 21, 2, 4, 18, 20, 11,
                           3, 6, 8, 12, 14, 16, 10, 22, 25, 24, 23)))

# Ruolo, sesso e date sono scritti qui: lo stesso elenco produce sempre lo stesso CSV
# (id, nome, cognome, sesso, nascita, comune di nascita, indirizzo, comune di residenza, ruolo, assunzione)
DIPENDENTI = (
    ("Marco", "Bianchi", "M", date(1978, 3, 14), "Torino", "Via Po 22", "Torino", "impiegato", date(2019, 2, 1)),
    ("Giulia", "Conti", "F", date(1986, 7, 9), "Asti", "Corso Alfieri 41", "Asti", "commerciale", date(2020, 9, 14)),
    ("Luca", "Ferraris", "M", date(1974, 11, 2), "Cuneo", "Via Roma 8", "Cuneo", "finanziario", date(2019, 6, 3)),
    ("Elena", "Marchetti", "F", date(1990, 5, 27), "Alessandria", "Corso Roma 110", "Alessandria", "impiegato", date(2021, 1, 11)),
    ("Paolo", "Rinaldi", "M", date(1982, 1, 19), "Torino", "Via Nizza 58", "Torino", "commerciale", date(2022, 4, 4)),
    ("Chiara", "Barbero", "F", date(1995, 8, 30), "Cuneo", "Corso Nizza 15", "Cuneo", "impiegato", date(2023, 3, 6)),
    ("Davide", "Lombardi", "M", date(1969, 4, 21), "Asti", "Via Cavour 3", "Asti", "finanziario", date(2019, 10, 1)),
    ("Sara", "Gallo", "F", date(1988, 12, 5), "Torino", "Via Garibaldi 17", "Torino", "impiegato", date(2020, 2, 17)),
    ("Andrea", "Rossetti", "M", date(1976, 9, 12), "Alessandria", "Via Dante 9", "Alessandria", "commerciale", date(2019, 7, 15)),
    ("Federica", "Negro", "F", date(1993, 2, 23), "Cuneo", "Via Pascal 36", "Cuneo", "finanziario", date(2024, 1, 8)),
    ("Matteo", "Ricci", "M", date(1999, 6, 10), "Torino", "Corso Vittorio Emanuele II 90", "Torino", "impiegato", date(2022, 9, 19)),
    ("Valentina", "Mariani", "F", date(1971, 10, 16), "Alessandria", "Via Milano 44", "Alessandria", "impiegato", date(2019, 3, 25)),
)


def estrai_consonanti_e_vocali(parola):
    """Separa le consonanti dalle vocali, nell'ordine in cui compaiono nella parola."""
    maiuscola = parola.upper()
    consonanti = "".join(c for c in maiuscola if c.isalpha() and c not in "AEIOU")
    vocali = "".join(c for c in maiuscola if c in "AEIOU")
    return consonanti, vocali


def codice_cognome(cognome):
    """Prende le consonanti del cognome, poi le vocali; riempie con X se mancano lettere."""
    consonanti, vocali = estrai_consonanti_e_vocali(cognome)
    return (consonanti + vocali + "XXX")[:3]


def codice_nome(nome):
    """Usa 1ª, 3ª e 4ª consonante se ce ne sono più di tre: così il codice resta più distintivo."""
    consonanti, vocali = estrai_consonanti_e_vocali(nome)
    if len(consonanti) > 3:
        return consonanti[0] + consonanti[2] + consonanti[3]
    return (consonanti + vocali + "XXX")[:3]


def codice_data_e_sesso(data_nascita, sesso):
    """Anno a due cifre, lettera del mese e giorno; alle donne il giorno è aumentato di 40."""
    giorno = data_nascita.day + (40 if sesso == "F" else 0)
    return f"{data_nascita.year % 100:02d}{LETTERE_MESI[data_nascita.month - 1]}{giorno:02d}"


def carattere_di_controllo(primi_quindici):
    """Ultimo carattere del codice fiscale: somma pesata dei 15 caratteri precedenti, modulo 26."""
    totale = 0
    for indice, carattere in enumerate(primi_quindici):
        if indice % 2 == 0:
            totale += VALORI_DISPARI[carattere]
        elif carattere.isdigit():
            totale += int(carattere)
        else:
            totale += ord(carattere) - ord("A")
    return chr(ord("A") + totale % 26)


def codice_fiscale(cognome, nome, sesso, data_nascita, codice_catastale):
    """Codice fiscale fittizio ma formalmente valido: non corrisponde a una persona reale."""
    primi_quindici = (codice_cognome(cognome) + codice_nome(nome)
                      + codice_data_e_sesso(data_nascita, sesso) + codice_catastale)
    return primi_quindici + carattere_di_controllo(primi_quindici)


def crea_riga(numero, dipendente):
    """Trasforma una voce dell'elenco in una riga del CSV, con email e telefono coerenti."""
    nome, cognome, sesso, nascita, comune_nascita, indirizzo, comune, ruolo, assunzione = dipendente
    identificativo = f"DIP{numero:03d}"
    residenza = COMUNI[comune]
    return (
        identificativo,
        nome,
        cognome,
        sesso,
        nascita.isoformat(),
        comune_nascita,
        codice_fiscale(cognome, nome, sesso, nascita, COMUNI[comune_nascita]["codice_catastale"]),
        indirizzo,
        residenza["cap"],
        comune,
        residenza["provincia"],
        f"{nome.lower()}.{cognome.lower()}@buby-green.example.invalid",
        f"+39 000 {numero:07d}",
        ruolo,
        assunzione.isoformat(),
        "true",
    )


def main():
    with TemporaryDirectory(dir=DATI) as directory:
        percorso = Path(directory) / "anagrafica-dipendenti.csv"
        with percorso.open("w", encoding="utf-8", newline="") as file:
            csv_out = csv.writer(file)
            csv_out.writerow(COLONNE)
            for numero, dipendente in enumerate(DIPENDENTI, start=1):
                csv_out.writerow(crea_riga(numero, dipendente))
        percorso.replace(DATI / percorso.name)
    print(f"Generata l'anagrafica di {len(DIPENDENTI)} dipendenti")


if __name__ == "__main__":
    main()
