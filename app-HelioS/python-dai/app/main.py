"""Avvia il calcolo all'avvio e all'inizio di ogni ora UTC."""

import logging
import time

from .analisi import aggiorna


def main():
    logging.basicConfig(level=logging.INFO)
    while True:
        try:
            logging.info("Previsioni aggiornate: %d", aggiorna())
        except Exception:
            logging.exception("Calcolo interrotto")
        time.sleep(3600 - time.time() % 3600)


if __name__ == "__main__":
    main()
