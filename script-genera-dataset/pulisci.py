"""Rimuove i file generati dal primo avvio e dai backup per ripartire da zero."""

import shutil
from pathlib import Path

RADICE = Path(__file__).resolve().parents[1]


def pulisci(radice: Path = RADICE) -> None:
    """Elimina output, backup e CSV generati mantenendo l'Excel di partenza."""
    rimossi = []

    for cartella in (radice / "script-genera-dataset/output", radice / "backup"):
        if cartella.exists():
            shutil.rmtree(cartella)
            rimossi.append(f"{cartella.relative_to(radice).as_posix()}/")

    dati = radice / "data"
    if dati.is_dir():
        for csv_file in sorted(dati.glob("*.csv")):
            csv_file.unlink()
            rimossi.append(csv_file.relative_to(radice).as_posix())

    if rimossi:
        for percorso in rimossi:
            print(f"Rimosso {percorso}")
    else:
        print("Nessun file generato da rimuovere.")

    if dati.is_dir():
        rimasti = ", ".join(p.name for p in sorted(dati.iterdir())) or "(vuota)"
        print(f"In data/ resta: {rimasti}")


if __name__ == "__main__":
    pulisci()
