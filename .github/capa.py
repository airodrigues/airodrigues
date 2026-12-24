from datetime import date, datetime
from pathlib import Path
import re
from zoneinfo import ZoneInfo

START = date(2026, 12, 24)
COVERS = (
    "Observatório ao entardecer em pixel art",
    "Tucano na paisagem tropical",
    "Carro vermelho na salina",
    "Carpas entre peônias",
    "Máquina de café em desenho técnico",
)


def update(content, day):
    index = (day - START).days % len(COVERS)
    image = f"capas/C{index + 1}.jpg"
    if not Path(image).is_file():
        raise FileNotFoundError(image)
    first, newline, rest = content.partition("\n")
    if not re.fullmatch(r"!\[[^\]]*\]\(\./(?:capa\.svg|capas/C[1-5]\.jpg)\)\r?", first):
        raise ValueError("Capa inesperada. Confira a primeira linha do README.")
    line = f"![{COVERS[index]}](./{image})"
    return line + ("\r" if first.endswith("\r") else "") + newline + rest


if __name__ == "__main__":
    path = Path("README.md")
    today = datetime.now(ZoneInfo("America/Sao_Paulo")).date()
    path.write_bytes(update(path.read_bytes().decode(), today).encode())
