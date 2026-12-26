---
name: primeira-vez
description: >
  Guia quem nunca usou este processo de vídeo, da instalação ao primeiro corte
  aprovado. Faz poucas perguntas, confere o computador, roda um teste e
  acompanha o primeiro vídeo real. Use quando a pessoa disser "é minha primeira
  vez", "por onde começo", "me ajuda a instalar" ou "faz o onboarding".
---

# Primeira vez

A pessoa pode nunca ter usado terminal. Fale simples, explique o termo técnico em poucas palavras e faça uma coisa por vez. Rode você os comandos que puder e conte o resultado em uma ou duas linhas.

Chame de `SCRIPT` o caminho `skills/primeira-vez/scripts/primeira_vez.py`, dentro do repositório clonado. No Windows, use `python` no lugar de `python3`.

## 1. Conheça a pessoa

Pergunte, uma por vez, e pule o que ela já contou:

1. Que vídeo você quer fazer primeiro? (Reel com fala, aftermovie, institucional, comercial de TV)
2. Você edita em algum programa hoje? Usa Premiere?
3. Tem um vídeo curto, de até um minuto, para testar?
4. Quem aprova o texto, o som e a versão final?
5. Já tem cor, fonte e logo definidos?

Pergunte onde ela quer guardar os vídeos e grave as respostas em `MEU-PROCESSO.md` nessa pasta, fora do repositório. Não peça senha nem chave.

## 2. Confira o computador

```bash
python3 SCRIPT conferir
```

Para cada `FALTA` em Essencial, diga para que serve, mostre o comando e **peça ok antes de instalar**. Rode a conferência de novo até aparecer "Pronto para o teste". O que está em Opcional espera a etapa que usa.

Pacotes do Python vão num ambiente separado, para não mexer no resto do computador. No Mac e no Linux:

```bash
python3 -m venv ~/.venv-video
source ~/.venv-video/bin/activate
pip install numpy pillow fonttools
```

## 3. Copie as skills

```bash
python3 SCRIPT skills
```

Vai para `~/.claude/skills`. Outro agente: `--destino PASTA`. Skill com o mesmo nome não é tocada; mostre quais ficaram. A pessoa precisa abrir uma sessão nova depois.

## 4. Rode o teste

```bash
python3 SCRIPT teste PASTA-DOS-VIDEOS/teste
```

Cria um vídeo falso de 6,5 s com duas pausas e entrega outro de 5 s com as pausas curtas. Peça para ela abrir os dois. Se falhar, resolva antes de seguir.

## 5. Primeiro vídeo real

```bash
python3 SCRIPT projeto "PASTA-DOS-VIDEOS/nome-do-video"
```

1. Copie o vídeo para `brutos/`. O original fica onde estava.
2. Preencha o `PROJETO.md` com o pedido e quem aprova.
3. Siga [organização e corte](../../processo/02-organizacao-e-corte.md). Avise que a primeira transcrição baixa um modelo grande e demora mais.
4. Mostre o texto do corte e **espere a aprovação** antes de cortar.
5. Entregue o vídeo cortado e peça para ela ouvir as emendas. Você mede o som, mas não ouve.

Para aftermovie, comece por [captação e aftermovie](../../processo/11-captacao-e-aftermovie.md). Se ela usa Premiere, faça primeiro o [guia do MCP](../../premiere-mcp/README.md) num projeto de teste.

## 6. Feche

Diga o que ficou instalado, onde estão os arquivos, o que falta e qual é a próxima etapa. Sugira uma só, a que mais ajuda no vídeo dela: cor, voz, legenda ou motion. Registre em `MEU-PROCESSO.md` que a primeira vez foi concluída.

## Limites

- Não instale, apague nem sobrescreva sem ok.
- Não instale Premiere, Magnific, ClickUp ou outro serviço que ela não pediu.
- Não publique nem envie o vídeo.
- Se ela já tem um jeito de trabalhar, adapte as pastas e os nomes ao dela.
