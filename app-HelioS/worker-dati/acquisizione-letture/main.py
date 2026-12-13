"""Avvia le due fasi del worker dati."""

import logging
import os

from consumer import acquisisci_letture
from prepara_topic import prepara_topic


def main():
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    prepara_topic(os.environ["KAFKA_BOOTSTRAP_SERVERS"])
    logging.info("Topic inverter e POD pronti")
    acquisisci_letture()


if __name__ == "__main__":
    main()
