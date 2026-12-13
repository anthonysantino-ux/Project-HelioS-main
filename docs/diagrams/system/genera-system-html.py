"""Rigenera system.html dal diagramma SVG e dai README locali. Usa marked per formattare il Markdown."""

from pathlib import Path
import html
import re
import subprocess
from shutil import which
from urllib.parse import parse_qs, urlsplit
from xml.etree import ElementTree

cartella = Path(__file__).resolve().parent
svg = (cartella / "system.svg").read_text()
# I link del diagramma sono l'indice dei documenti da includere, anche offline.
collegamenti = ElementTree.fromstring(svg).findall(".//{http://www.w3.org/2000/svg}a")
moduli = {parse_qs(urlsplit(link.attrib["href"]).query)["modulo"][0] for link in collegamenti}
# npm riusa la sua cache anche quando marked non è installato globalmente.
if which("marked"):
    convertitore = ["marked"]
elif which("npm"):
    convertitore = ["npm", "exec", "--yes", "--prefer-offline", "--package=marked@15.0.12", "--", "marked"]
else:
    raise SystemExit("Per rigenerare system.html installa Node.js con npm oppure la CLI marked.")

documenti = []
for modulo in sorted(moduli):
    directory = modulo if modulo == "modulo-ext-consumi-produzione" else f"app-HelioS/{modulo}"
    percorso = f"../../../{directory}/README.md"
    file = (cartella / percorso).resolve()
    risultato = subprocess.run([*convertitore, "-i", str(file)], text=True, stdout=subprocess.PIPE)
    if risultato.returncode:
        raise SystemExit(f"Conversione di {file} interrotta. Controlla il messaggio del convertitore.")
    documenti.append(f'<template data-modulo="{html.escape(modulo, quote=True)}" data-percorso="{html.escape(percorso, quote=True)}">\n'
                     + risultato.stdout + "</template>")

pagina = (cartella / "system.template.html").read_text()
pagina = pagina.replace("<!-- GRAFICO -->", re.sub(r"^<\?xml[^>]*>\s*", "", svg))
pagina = pagina.replace("<!-- DOCUMENTI -->", "\n".join(documenti))
(cartella / "system.html").write_text(pagina)
