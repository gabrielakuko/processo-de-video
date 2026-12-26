#!/usr/bin/env python3
"""Primeiros passos do processo de vídeo. Só usa a biblioteca padrão do Python.

  primeira_vez.py conferir               o que está instalado e o que falta
  primeira_vez.py skills [--destino P]   copia as skills (não toca nas que já existem)
  primeira_vez.py teste [PASTA]          cria um vídeo falso, tira as pausas e confere
  primeira_vez.py projeto PASTA          cria a estrutura de um projeto

Nada aqui instala programa, apaga ou sobrescreve arquivo.
"""
import argparse
import importlib.util
import platform
import re
import shutil
import subprocess
import sys
from pathlib import Path

SKILLS = Path(__file__).resolve().parents[2]
SISTEMA = platform.system()

INSTALAR = {
    "Darwin": {
        "ffmpeg": "brew install ffmpeg-full && brew link --force ffmpeg-full",
        "node": "brew install node",
        "yt-dlp": "brew install yt-dlp",
        "HandBrakeCLI": "brew install handbrake",
    },
    "Windows": {
        "ffmpeg": "winget install Gyan.FFmpeg",
        "node": "winget install OpenJS.NodeJS.LTS",
        "yt-dlp": "winget install yt-dlp.yt-dlp",
        "HandBrakeCLI": "veja https://handbrake.fr/downloads2.php",
    },
    "Linux": {
        "ffmpeg": "sudo apt install ffmpeg",
        "node": "veja https://nodejs.org (o apt costuma trazer versão velha)",
        "yt-dlp": "veja https://github.com/yt-dlp/yt-dlp/wiki/Installation",
        "HandBrakeCLI": "sudo apt install handbrake-cli",
    },
}


def rodar(*cmd):
    return subprocess.run([str(c) for c in cmd], stdin=subprocess.DEVNULL,
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                          encoding="utf-8", errors="replace")


def linha(ok, nome, detalhe=""):
    print(f"  {'ok   ' if ok else 'FALTA'}  {nome}" + (f": {detalhe}" if detalhe else ""))


def conferir(_):
    dica = INSTALAR.get(SISTEMA, INSTALAR["Linux"])
    essencial = True

    print("Essencial")
    ok = sys.version_info >= (3, 9)
    essencial &= ok
    linha(ok, "Python 3.9 ou mais novo", platform.python_version())

    ok = bool(shutil.which("ffmpeg") and shutil.which("ffprobe"))
    essencial &= ok
    linha(ok, "ffmpeg e ffprobe", "" if ok else dica["ffmpeg"])
    if ok:
        saida = rodar("ffmpeg", "-hide_banner", "-filters").stdout
        filtros = {p[1] for p in (l.split() for l in saida.splitlines()) if len(p) > 2}
        for filtro, uso in (("ass", "legenda"), ("drawtext", "texto na imagem"),
                            ("vidstabdetect", "tirar tremida")):
            tem = filtro in filtros
            linha(tem, f"ffmpeg com {uso}", "" if tem else "seu ffmpeg veio sem isso. " + dica["ffmpeg"])

    node = shutil.which("node")
    versao = rodar(node, "--version").stdout.strip() if node else ""
    numeros = tuple(int(n) for n in re.findall(r"\d+", versao)[:2])
    ok = numeros >= (22, 19)
    essencial &= ok
    linha(ok, "Node 22.19 ou mais novo", (versao + " " if versao else "") + ("" if ok else dica["node"]))

    faltam = [n for n, m in (("numpy", "numpy"), ("pillow", "PIL"), ("fonttools", "fontTools"))
              if importlib.util.find_spec(m) is None]
    essencial &= not faltam
    linha(not faltam, "pacotes do Python",
          "ligue o ambiente e rode: pip install " + " ".join(faltam) if faltam else "")

    print("\nOpcional, instale quando a etapa pedir")
    for prog, uso in (("yt-dlp", "baixar referência"), ("HandBrakeCLI", "prévia leve")):
        ok = bool(shutil.which(prog))
        linha(ok, f"{prog} ({uso})", "" if ok else dica[prog])

    livre = shutil.disk_usage(Path.home()).free / 1e9
    print(f"\nEspaço livre: {livre:.0f} GB" + ("  <- pouco para vídeo, libere antes" if livre < 20 else ""))
    print("\nPronto para o teste." if essencial else "\nInstale o que falta em Essencial e rode de novo.")
    return 0 if essencial else 1


def skills(a):
    destino = Path(a.destino).expanduser().resolve()
    if destino == SKILLS:
        print("As skills já estão nessa pasta. Rode a partir do repositório clonado.")
        return 1
    destino.mkdir(parents=True, exist_ok=True)
    novas, mantidas = [], []
    for pasta in sorted(p.parent for p in SKILLS.glob("*/SKILL.md")):
        alvo = destino / pasta.name
        if alvo.exists() or alvo.is_symlink():
            mantidas.append(pasta.name)
            continue
        shutil.copytree(pasta, alvo, ignore=shutil.ignore_patterns("__pycache__", ".DS_Store"))
        novas.append(pasta.name)
    print(f"{len(novas)} copiadas para {destino}")
    if mantidas:
        print(f"{len(mantidas)} já existiam e não foram tocadas: {', '.join(mantidas)}")
    print("Abra uma sessão nova do agente para ele enxergar as skills.")
    return 0


def duracao(arquivo):
    r = rodar("ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", arquivo)
    return float(r.stdout.strip())


def teste(a):
    if not (shutil.which("ffmpeg") and shutil.which("ffprobe")):
        print("Falta o ffmpeg. Rode primeiro: primeira_vez.py conferir")
        return 1
    pasta = Path(a.pasta).expanduser()
    antes, depois = pasta / "teste-antes.mp4", pasta / "teste-depois.mp4"
    if antes.exists() or depois.exists():
        print(f"Já existe um teste em {pasta}. Escolha outra pasta.")
        return 1
    pasta.mkdir(parents=True, exist_ok=True)

    # Três "falas" de 1,5 s (um tom) com pausas de 1 s entre elas.
    r = rodar("ffmpeg", "-v", "error", "-f", "lavfi", "-i", "testsrc2=s=540x960:r=30:d=6.5",
              "-f", "lavfi", "-i", "aevalsrc='0.2*sin(2*PI*220*t)*lt(mod(t,2.5),1.5)':s=48000:d=6.5",
              "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", antes)
    if r.returncode:
        print("O ffmpeg não conseguiu criar o vídeo:\n" + r.stderr[-600:])
        return 1

    log = rodar("ffmpeg", "-hide_banner", "-i", antes, "-af", "silencedetect=n=-35dB:d=0.4",
                "-vn", "-f", "null", "-").stderr
    inicios = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", log)]
    fins = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", log)]
    pausas = list(zip(inicios, fins))
    # Respiro das regras gerais: 0,10 s depois da fala e 0,15 s antes da próxima.
    tirar = "+".join(f"between(t,{i + 0.10:.3f},{f - 0.15:.3f})" for i, f in pausas) or "0"
    r = rodar("ffmpeg", "-v", "error", "-i", antes,
              "-vf", f"select='not({tirar})',setpts=N/30/TB",
              "-af", f"asetnsamples=n=240,aselect='not({tirar})',asetpts=N/SR/TB",
              "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", depois)
    if r.returncode:
        print("O corte falhou:\n" + r.stderr[-600:])
        return 1

    d1, d2 = duracao(antes), duracao(depois)
    ok = len(pausas) == 2 and abs(d1 - 6.5) < 0.15 and abs(d2 - 5.0) < 0.15
    print(f"Antes:  {d1:.1f} s  {antes}\nDepois: {d2:.1f} s  {depois}\nPausas encontradas: {len(pausas)}")
    print("Funcionou. Abra os dois e compare: as pausas ficaram curtas." if ok
          else "O resultado saiu diferente do esperado (2 pausas, de 6,5 s para 5,0 s).")
    return 0 if ok else 1


PROJETO = """# {nome}

## Pedido
O que é, para quem, onde vai ser postado, duração e formato.

## Quem aprova
Texto do corte:
Som e trilha:
Versão final:

## Decisões
Data, o que foi decidido e por quem.

## Pendências

## Próximo passo
Pôr uma cópia do vídeo em `brutos/` e pedir a transcrição.
"""


def projeto(a):
    pasta = Path(a.pasta).expanduser()
    for sub in ("brutos", "referencias", "trabalho/v01", "ver", "prontos"):
        (pasta / sub).mkdir(parents=True, exist_ok=True)
    ficha = pasta / "PROJETO.md"
    if ficha.exists():
        print("PROJETO.md já existia e não foi tocado.")
    else:
        ficha.write_text(PROJETO.format(nome=pasta.resolve().name), encoding="utf-8")
    print(f"Projeto pronto em {pasta.resolve()}")
    return 0


def main():
    for saida in (sys.stdout, sys.stderr):
        if hasattr(saida, "reconfigure"):
            saida.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("conferir").set_defaults(f=conferir)
    x = s.add_parser("skills")
    x.add_argument("--destino", default="~/.claude/skills")
    x.set_defaults(f=skills)
    x = s.add_parser("teste")
    x.add_argument("pasta", nargs="?", default="teste-primeira-vez")
    x.set_defaults(f=teste)
    x = s.add_parser("projeto")
    x.add_argument("pasta")
    x.set_defaults(f=projeto)
    a = p.parse_args()
    return a.f(a)


if __name__ == "__main__":
    sys.exit(main())
