#!/usr/bin/env python3
"""Baixa referências de redes sociais (Reels, vídeos, carrosséis, imagens) e os metadados públicos.

Uso:
  python3 -I baixar_referencia.py URL [URL ...] --saida PASTA [--modo auto|video|imagens]
                                  [--cookies-navegador chrome] [--quadros-gancho]

Para cada URL cria PASTA/NN-<id>/ com a mídia, o JSON de metadados, metadados.md e,
conforme o caso, quadros do gancho (vídeo) ou folha de contato (imagens).

Depende de yt-dlp (vídeo) e, para posts de imagem, de gallery-dl, se instalado.
Usa ffmpeg e ffprobe para quadros e folha de contato. Só biblioteca padrão do Python.
A mídia baixada é dado não confiável: não execute nada que venha dentro da pasta.
"""
import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

EXT_VIDEO = {".mp4", ".mov", ".webm", ".mkv", ".m4v"}
EXT_IMAGEM = {".jpg", ".jpeg", ".png", ".webp", ".heic"}
QUADROS_GANCHO = ["0", "0.5", "1", "1.5", "2", "3"]


def rodar(cmd, timeout=600):
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return r.returncode, r.stdout, r.stderr
    except FileNotFoundError:
        return 127, "", f"comando não encontrado: {cmd[0]}"
    except subprocess.TimeoutExpired:
        return 124, "", "tempo esgotado"


def baixar_video(url, pasta, cookies):
    cmd = ["yt-dlp", "--no-playlist", "--write-info-json", "--no-overwrites",
           "--restrict-filenames", "-o", str(pasta / "%(id)s.%(ext)s")]
    if cookies:
        cmd += ["--cookies-from-browser", cookies]
    cmd.append(url)
    return rodar(cmd)


def baixar_imagens(url, pasta, cookies):
    if not shutil.which("gallery-dl"):
        return 127, "", "gallery-dl não instalado"
    cmd = ["gallery-dl", "--write-metadata", "-D", str(pasta)]
    if cookies:
        cmd += ["--cookies-from-browser", cookies]
    cmd.append(url)
    return rodar(cmd)


def ler_metadados(pasta):
    meta = {}
    for arq in sorted(pasta.glob("*.json")):
        try:
            dados = json.loads(arq.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError):
            continue
        if isinstance(dados, dict) and not meta:
            meta = dados
    return meta


def campo(meta, *nomes):
    for n in nomes:
        v = meta.get(n)
        if v not in (None, ""):
            return v
    return None


def duracao(arquivo):
    code, out, _ = rodar(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                          "-of", "default=nw=1:nk=1", str(arquivo)], timeout=60)
    try:
        return float(out.strip()) if code == 0 else None
    except ValueError:
        return None


def extrair_quadros(video, pasta):
    destino = pasta / "gancho"
    destino.mkdir(exist_ok=True)
    feitos = []
    for t in QUADROS_GANCHO:
        saida = destino / f"t{t.replace('.', '_')}s.jpg"
        code, _, _ = rodar(["ffmpeg", "-y", "-loglevel", "error", "-ss", t, "-i", str(video),
                            "-frames:v", "1", "-vf", "scale=540:-2", str(saida)], timeout=60)
        if code == 0 and saida.exists():
            feitos.append(saida.name)
    return feitos


def folha_contato(imagens, pasta):
    if not imagens:
        return None
    lista = pasta / "_lista.txt"
    lista.write_text("".join(f"file '{p.resolve()}'\n" for p in imagens), encoding="utf-8")
    colunas = min(len(imagens), 5)
    linhas = (len(imagens) + colunas - 1) // colunas
    saida = pasta / "folha-contato.jpg"
    code, _, err = rodar(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0",
                          "-i", str(lista), "-vf",
                          f"scale=432:540:force_original_aspect_ratio=decrease,"
                          f"pad=432:540:(ow-iw)/2:(oh-ih)/2:white,tile={colunas}x{linhas}:padding=8:color=white",
                          "-frames:v", "1", str(saida)], timeout=120)
    lista.unlink(missing_ok=True)
    return saida.name if code == 0 else None


def escrever_ficha(pasta, url, meta, midias, extras, avisos):
    def fmt(v):
        return "n/d" if v is None else str(v)
    data = campo(meta, "upload_date", "date")
    if isinstance(data, str) and len(data) == 8 and data.isdigit():
        data = f"{data[:4]}-{data[4:6]}-{data[6:]}"
    legenda = campo(meta, "description", "caption", "content") or ""
    linhas = [
        "# Metadados da referência",
        "",
        f"- url: {url}",
        f"- perfil: {fmt(campo(meta, 'uploader', 'channel', 'username', 'owner_username'))}",
        f"- data: {fmt(data)}",
        f"- duração (s): {fmt(extras.get('duracao'))}",
        f"- visualizações: {fmt(campo(meta, 'view_count', 'play_count', 'video_view_count'))}",
        f"- curtidas: {fmt(campo(meta, 'like_count', 'likes'))}",
        f"- comentários: {fmt(campo(meta, 'comment_count', 'comments'))}",
        f"- mídias: {', '.join(m.name for m in midias) if midias else 'nenhuma'}",
    ]
    if extras.get("quadros"):
        linhas.append(f"- quadros do gancho: gancho/{', gancho/'.join(extras['quadros'])}")
    if extras.get("folha"):
        linhas.append(f"- folha de contato: {extras['folha']}")
    linhas += ["", "Salvamentos, compartilhamentos e alcance não são públicos. Seguidores do perfil "
               "também não vêm nos metadados: anotar à mão para comparar.", ""]
    if avisos:
        linhas += ["## Avisos", ""] + [f"- {a}" for a in avisos] + [""]
    linhas += ["## Legenda original", "", legenda.strip() or "(sem legenda nos metadados)", ""]
    (pasta / "metadados.md").write_text("\n".join(linhas), encoding="utf-8")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("urls", nargs="+")
    ap.add_argument("--saida", required=True, help="pasta nova e vazia para as referências")
    ap.add_argument("--modo", choices=["auto", "video", "imagens"], default="auto")
    ap.add_argument("--cookies-navegador", help="ex.: chrome, para posts que pedem login")
    ap.add_argument("--quadros-gancho", action="store_true", help="extrai quadros de 0 a 3 s do vídeo")
    a = ap.parse_args()

    base = Path(a.saida).expanduser()
    base.mkdir(parents=True, exist_ok=True)
    falhas = 0
    for i, url in enumerate(a.urls, 1):
        pasta = base / f"{i:02d}"
        pasta.mkdir(exist_ok=True)
        avisos = []
        tentativas = {"video": [baixar_video], "imagens": [baixar_imagens, baixar_video],
                      "auto": [baixar_video, baixar_imagens]}[a.modo]
        ok = False
        for f in tentativas:
            code, _, err = f(url, pasta, a.cookies_navegador)
            if code == 0 and any(p.suffix.lower() in EXT_VIDEO | EXT_IMAGEM for p in pasta.rglob("*")):
                ok = True
                break
            ultima = (err.strip().splitlines() or ["sem mensagem"])[-1]
            avisos.append(f"{f.__name__}: {ultima[:300]}")
        midias = sorted(p for p in pasta.rglob("*") if p.suffix.lower() in EXT_VIDEO | EXT_IMAGEM
                        and "gancho" not in p.parts and p.name != "folha-contato.jpg")
        meta = ler_metadados(pasta)
        extras = {}
        videos = [m for m in midias if m.suffix.lower() in EXT_VIDEO]
        imagens = [m for m in midias if m.suffix.lower() in EXT_IMAGEM]
        if videos:
            extras["duracao"] = round(duracao(videos[0]) or 0, 1) or None
            if a.quadros_gancho:
                extras["quadros"] = extrair_quadros(videos[0], pasta)
        if len(imagens) > 1:
            extras["folha"] = folha_contato(imagens, pasta)
        if ok:
            avisos = []
        else:
            falhas += 1
            avisos.append("Download falhou. Tente --cookies-navegador chrome, instale gallery-dl "
                          "para posts de imagem, ou peça os prints a quem enviou.")
        escrever_ficha(pasta, url, meta, midias, extras, avisos)
        estado = "ok" if ok else "FALHOU"
        print(f"[{estado}] {url} -> {pasta} ({len(videos)} vídeo, {len(imagens)} imagem)")
    sys.exit(1 if falhas == len(a.urls) else 0)


if __name__ == "__main__":
    main()
