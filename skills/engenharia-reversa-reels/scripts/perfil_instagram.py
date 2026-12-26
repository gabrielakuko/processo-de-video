#!/usr/bin/env python3
"""Leitura de Instagram pela API oficial da Meta. Só faz GET: não publica, não responde, não mexe em anúncio.

Uso:
  perfil_instagram.py --chave ARQUIVO perfil USUARIO
  perfil_instagram.py --chave ARQUIVO hashtag TERMO

ARQUIVO é o caminho de um arquivo com o seu token da Meta. O valor nunca é impresso.
Defina antes a sua conta profissional: export INSTAGRAM_CONTA=usuario
"""
import argparse
import json
import os
import re
import statistics
import sys
import urllib.error
import urllib.parse
import urllib.request

API = "https://graph.facebook.com/v23.0"
CONTA_DE_CONSULTA = os.environ.get("INSTAGRAM_CONTA", "")  # usuário da sua conta profissional, sem @


def get(token, caminho, **params):
    url = f"{API}/{caminho}?{urllib.parse.urlencode(params)}"
    pedido = urllib.request.Request(url, headers={"Authorization": f"Bearer {token}"}, method="GET")
    try:
        with urllib.request.urlopen(pedido, timeout=30) as resposta:
            return json.load(resposta)
    except urllib.error.HTTPError as erro:
        try:
            motivo = json.load(erro)["error"]["message"]
        except (ValueError, KeyError):
            motivo = f"HTTP {erro.code}"
        sys.exit(f"Meta recusou: {motivo}")
    except urllib.error.URLError as erro:
        sys.exit(f"Sem resposta da Meta: {erro.reason}")


def conta_de_consulta(token):
    paginas = get(token, "me/accounts", fields="instagram_business_account{id,username}", limit=100)
    for pagina in paginas.get("data", []):
        conta = pagina.get("instagram_business_account") or {}
        if conta.get("username") == CONTA_DE_CONSULTA:
            return conta["id"]
    sys.exit(f"Conta @{CONTA_DE_CONSULTA} não encontrada nesta chave.")


def perfil(token, usuario):
    usuario = usuario.lstrip("@")
    if not re.fullmatch(r"[A-Za-z0-9._]{1,30}", usuario):
        sys.exit("Usuário inválido.")
    campos = (
        f"business_discovery.username({usuario}){{followers_count,media_count,"
        "media.limit(40){media_product_type,like_count,comments_count,view_count,timestamp,permalink,caption}}"
    )
    dados = get(token, conta_de_consulta(token), fields=campos)["business_discovery"]
    reels = [m for m in dados.get("media", {}).get("data", []) if m.get("media_product_type") == "REELS"][:12]
    views = [r["view_count"] for r in reels if r.get("view_count") is not None]
    return {
        "usuario": usuario,
        "seguidores": dados.get("followers_count"),
        "publicacoes": dados.get("media_count"),
        "reels_na_amostra": len(views),
        "mediana_views_reels": statistics.median(views) if views else None,
        "reels": [resumo(r) for r in reels],
    }


def hashtag(token, termo):
    termo = termo.lstrip("#")
    if not re.fullmatch(r"\w{1,80}", termo):
        sys.exit("Hashtag inválida: uma palavra só, sem espaço.")
    conta = conta_de_consulta(token)
    achadas = get(token, "ig_hashtag_search", user_id=conta, q=termo).get("data", [])
    if not achadas:
        return {"hashtag": termo, "posts": []}
    posts = get(
        token,
        f"{achadas[0]['id']}/top_media",
        user_id=conta,
        fields="media_type,like_count,comments_count,permalink,caption,timestamp",
        limit=15,
    ).get("data", [])
    return {"hashtag": termo, "posts": [resumo(p) for p in posts]}


def resumo(media):
    saida = {k: v for k, v in media.items() if k not in ("id", "media_product_type")}
    if saida.get("caption"):
        saida["caption"] = saida["caption"][:200]
    return saida


def main():
    parser = argparse.ArgumentParser(description="Leitura de Instagram pela API oficial da Meta (somente GET).")
    parser.add_argument("--chave", required=True, help="caminho do arquivo com o META_SYSTEM_TOKEN")
    parser.add_argument("comando", choices=["perfil", "hashtag"])
    parser.add_argument("alvo")
    args = parser.parse_args()
    with open(args.chave, encoding="utf-8") as arquivo:
        token = arquivo.read().strip()
    if not token or any(c.isspace() for c in token):
        sys.exit("O arquivo da chave não parece um token.")
    consulta = perfil if args.comando == "perfil" else hashtag
    print(json.dumps(consulta(token, args.alvo), ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
