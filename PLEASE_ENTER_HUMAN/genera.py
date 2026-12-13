"""Rigenera index.html da index.d2 con la CLI d2 nel PATH."""
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

cartella = Path(__file__).resolve().parent
with TemporaryDirectory() as tmp:
    grafico = Path(tmp) / "mappa.svg"
    subprocess.run(["d2", "--pad", "12", str(cartella / "index.d2"), str(grafico)], check=True)
    svg = grafico.read_text(encoding="utf-8")
pagina = (cartella / "index.template.html").read_text(encoding="utf-8")
(cartella / "index.html").write_text(pagina.replace("<!-- MAPPA -->", svg[svg.index("<svg"):]), encoding="utf-8")
