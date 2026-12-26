#!/usr/bin/env python3
"""Monta a capa de Reel a partir do template, do design do cliente e do texto da peça.

Uso:
  python3 -I gerar-capa.py [--modelo pessoa|tela] --base BASE.json --texto TEXTO.json --recorte RECORTE.png --mes "11 - Novembro" --peca reel-nome --raiz "…/Redes Sociais"

BASE.json (design do cliente, valores tirados do DESIGN.md e dos tokens):
  cliente, logo (caminho), fonte_link, fonte_familia, cor_texto, cor_fundo, cor_destaque, cor_destaque_clara, cor_destaque_escura, cor_sobre_destaque
TEXTO.json (peça): tema, eyebrow, linha_1, linha_2, linha_3_destaque, publico, cta, tamanho_titulo (opcional, padrão 88)

Grava o HTML e os assets em  RAIZ/MES/Bruto e abertos/PECA/  e o PNG em  RAIZ/MES/Finalizado/PECA/PECA-capa.png.
Só rode depois do portão verificar-design.py.
"""
import argparse, json, shutil, struct, subprocess, sys
from pathlib import Path

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
TEMPLATES = {"pessoa": "capa-reel.html", "tela": "capa-reel-tela.html"}
TEMPLATE_DIR = Path(__file__).resolve().parent.parent / "templates"


def png_tamanho(p):
    with open(p, "rb") as f:
        f.seek(16)
        return struct.unpack(">II", f.read(8))


def main():
    ap = argparse.ArgumentParser()
    for k in ("base", "texto", "recorte", "mes", "peca", "raiz"):
        ap.add_argument("--" + k, required=True)
    ap.add_argument("--modelo", choices=list(TEMPLATES), default="pessoa", help="pessoa: recorte da apresentadora. tela: cartão com tela real (--recorte vira a imagem da tela)")
    a = ap.parse_args()
    base = json.load(open(a.base, encoding="utf-8"))
    texto = json.load(open(a.texto, encoding="utf-8"))
    raiz = Path(a.raiz)
    bruto = raiz / a.mes / "Bruto e abertos" / a.peca
    final = raiz / a.mes / "Finalizado" / a.peca
    (bruto / "assets").mkdir(parents=True, exist_ok=True)
    final.mkdir(parents=True, exist_ok=True)
    logo = Path(base["logo"])
    img_nome = "apresentadora-busto-recorte.png" if a.modelo == "pessoa" else "tela-sistema.png"
    shutil.copy(a.recorte, bruto / "assets" / img_nome)
    h_cartao = 0
    if a.modelo == "tela":
        larg, alt = png_tamanho(a.recorte)
        h_cartao = round(600 * alt / larg) + 20  # 600 px úteis + borda de 10 px de cada lado
    shutil.copy(logo, bruto / "assets" / logo.name)

    v = {"TEMA": texto["tema"], "FONTE_LINK": base["fonte_link"], "FONTE_FAMILIA": base["fonte_familia"],
         "COR_TEXTO": base["cor_texto"], "COR_FUNDO": base["cor_fundo"], "COR_DESTAQUE": base["cor_destaque"],
         "COR_DESTAQUE_CLARA": base["cor_destaque_clara"], "COR_DESTAQUE_ESCURA": base["cor_destaque_escura"],
         "COR_SOBRE_DESTAQUE": base["cor_sobre_destaque"], "LOGO_ARQUIVO": logo.name, "CLIENTE": base["cliente"],
         "EYEBROW": texto["eyebrow"], "LINHA_1": texto["linha_1"], "LINHA_2": texto["linha_2"],
         "LINHA_3_DESTAQUE": texto["linha_3_destaque"], "PUBLICO": texto["publico"], "CTA": texto["cta"],
         "TAMANHO_TITULO": str(texto.get("tamanho_titulo", 88)), "TELA_ARQUIVO": img_nome, "ALTURA_CARTAO": str(h_cartao)}
    html = (TEMPLATE_DIR / TEMPLATES[a.modelo]).read_text(encoding="utf-8")
    for k, x in v.items():
        html = html.replace("{{" + k + "}}", x)
    sobra = [t for t in html.split("{{")[1:] if not t.startswith("...}}")]
    if sobra:
        sys.exit("placeholders sem valor: " + ", ".join(s.split("}}")[0] for s in sobra))
    arq = bruto / "capa.html"
    arq.write_text(html, encoding="utf-8")
    png = final / f"{a.peca}-capa.png"
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1",
                    "--window-size=1080,1920", "--virtual-time-budget=8000", f"--screenshot={png}", f"file://{arq}"],
                   capture_output=True)
    if not png.exists() or png_tamanho(png) != (1080, 1920):
        sys.exit("captura falhou ou saiu com tamanho errado")
    print(f"ok: {png}\n    {arq}")


if __name__ == "__main__":
    main()
