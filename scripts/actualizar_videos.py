"""Pone los últimos videos largos del canal entre los marcadores del README."""

import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

CANAL = "UC_-2ZgDX8-snWgqqtHQo5Ew"
FEED = f"https://www.youtube.com/feeds/videos.xml?channel_id={CANAL}"
NS = {"a": "http://www.w3.org/2005/Atom"}
CUANTOS = 4
README = Path(__file__).resolve().parent.parent / "README.md"


def videos() -> list[str]:
    with urllib.request.urlopen(FEED, timeout=30) as resp:
        raiz = ET.fromstring(resp.read())
    lineas = []
    for e in raiz.findall("a:entry", NS):
        url = e.find("a:link", NS).get("href")
        if "/shorts/" in url:
            continue
        titulo = e.find("a:title", NS).text.strip()
        fecha = e.find("a:published", NS).text[:10]
        lineas.append(f"- [{titulo}]({url}) · {fecha}")
        if len(lineas) == CUANTOS:
            break
    return lineas


def main() -> int:
    lineas = videos()
    if not lineas:
        print("El feed no trajo videos; no se toca el README.")
        return 0
    texto = README.read_text(encoding="utf-8")
    nuevo = re.sub(
        r"(<!-- videos:inicio -->\n).*?(<!-- videos:fin -->)",
        lambda m: m.group(1) + "\n".join(lineas) + "\n" + m.group(2),
        texto,
        flags=re.S,
    )
    if nuevo != texto:
        README.write_text(nuevo, encoding="utf-8")
        print("README actualizado.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
