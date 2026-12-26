---
name: corte-de-silencio
description: "Use para cortar silêncios e erros de fala em gravações brutas com
  a ferramenta cortar-silencio: planejar o corte numerado, revisar o texto,
  cortar de fato, conferir o áudio, girar ou enquadrar em pé, aplicar zoom e
  registrar no PROJETO.md."
---

# Corte de silêncio em gravação de fala

Use esta skill sempre que for limpar uma gravação de fala (silêncios, retakes, vícios). Trabalhe sempre a partir do bruto, nunca de um arquivo já cortado.

> **Dependência.** Os comandos `cortar-silencio.mjs`, `reenquadrar.mjs` e `transcrever.py` são do kit de um curso e não estão neste repositório. `<kit>` é a pasta dele. Sem o kit, use [`cortar_pausas.py`](../edicao-dinamica/scripts/cortar_pausas.py) (modos `segmentos`, `edl` e `master`) e `npx hyperframes transcribe`: o procedimento e as conferências são os mesmos.

## Procedimento

1. **Localize o bruto e a pasta do projeto.** Entre na pasta do projeto, onde ficam `brutos/`, `ver/`, `cortes/` e `PROJETO.md`. Confirme que o arquivo de entrada está em `brutos/`.
2. **Gere o plano sem cortar.** Rode `node <kit>/ferramentas/editar/cortar-silencio.mjs brutos/<arquivo> --erros --so-plano`. Ele mostra os silêncios e os erros, sem gerar vídeo. Porque o plano é a base da revisão, nunca corte antes de ver a lista.
3. **Escolha a pausa pelo tipo de vídeo.** Use `--pausa 0.35` para Reel de dica, `--pausa 0.7` para história ou bastidor, e o padrão 0,5 nos demais. Porque pausas menores que 0,7 s podem comer a palavra no limite, e pausas maiores mantêm respiro natural.
4. **Monte o plano de corte com o texto de cada frase.** Numere as frases da fala, com tempo, texto e motivo de cada silêncio. Salve em `ver/<arquivo>.plano-corte.md`. Porque a revisão precisa ler o texto, não só os motivos.
5. **Trate retakes à mão.** A ferramenta não escolhe qual tentativa fica. Liste as tentativas da mesma ideia e peça a decisão do usuário. Para remover um trecho, use `--tirar inicio-fim` com o intervalo exato. Porque a ferramenta compara só as três primeiras palavras e deixa passar retakes com começo diferente.
6. **Confira o texto antes de cortar.** Verifique no plano, frase por frase, que o intervalo `--tirar` cobre exatamente a frase indicada. Porque um intervalo errado remove conteúdo bom sem aviso.
7. **Só então corte de verdade.** Rode o comando sem `--so-plano`, com os `--tirar` decididos, por exemplo `node <kit>/ferramentas/editar/cortar-silencio.mjs brutos/<arquivo> --erros --tirar 99.1-104.3`. Porque o corte real é o último passo, depois da decisão.
8. **Confira a saída, incluindo o áudio, antes de entregar.** Faça os quatro:
   - Duração final com `ffprobe`.
   - Abra a onda antes/depois (`ver/<arquivo>-limpo.onda.png`) e mostre a imagem ao usuário.
   - Transcreva o arquivo cortado do zero (`<kit>/voz/transcrever.py`, saída em arquivo separado) e compare palavra por palavra com a fala esperada, para achar palavra que sumiu.
   - Meça o nível 40 ms antes e depois de cada emenda (as emendas saem da lista `.cortes.json`) e o volume geral com `ffmpeg -af ebur128=peak=true` ou `earshot measure`. Emenda com nível perto do da voz indica palavra cortada.
9. **Registre no PROJETO.md.** Acrescente uma linha no histórico e atualize o "Próximo passo". Porque o kit exige o registro, e sem ele a próxima sessão não sabe o estado do corte.

## Regras de respiro e vícios

- Deixe respiro de 0,15 a 0,25 s: 0,15 s no meio da frase, 0,25 s no fim. Porque respiros maiores deixam o vídeo lento e menores soam colados.
- Nunca deixe zero entre frases. Porque a emenda sem respiro soa apressada.
- Pausas longas de suspense podem ser mantidas, mas só por decisão do usuário. Porque nem toda pausa é ruim.
- Verifique vícios (é, ãh, né, hum) nos trechos cortados. O `--erros` pega só marcadores como "ãh", "hum" e "eh", e não pega "né" nem "é" como vício. Porque esses vícios escapam da regra padrão e precisam de `--tirar` manual.
- Não assuma que "é" é vício: confira o contexto no `palavras.json`. Porque o verbo ser é igual ao vício em texto.

## Revisão

- Revise lendo a lista e o texto, não assistindo ao vídeo. Porque a decisão de corte se faz no texto.
- As medições e a transcrição não são escuta. Diga o que foi medido e que o gosto (respiração, ritmo, tom) depende do ouvido do usuário.
- Se a transcrição tiver erro de palavra, corrija o `fala.txt` e o `palavras.json`, sem mexer no vídeo. Porque o texto e o vídeo são independentes depois do corte.
- Peça ao usuário que ouça o resultado nos pontos de emenda antes de dar o corte por encerrado.

## Depois do corte: em pé e zoom

1. **Olhe um quadro antes de enquadrar.** Arquivo 16:9 pode ser gravação em pé sem o giro salvo (pessoa deitada na imagem). Nesse caso, gire com `ffmpeg -vf transpose=1` (ou `transpose=2`, conforme o lado) e não use `reenquadrar.mjs`. Registre o giro nos dados técnicos do `PROJETO.md`.
2. **Só use `reenquadrar.mjs` em vídeo deitado de verdade.** Para seguir o rosto, a edição precisa estar instalada (`voz/instalar.mjs edicao`, com aprovação). Rosto achado em poucos quadros é sinal de problema: confira antes de aceitar.
3. **Zoom discreto em HD.** Cerca de 1,15x com `--rosto`, em trechos alternados, nunca em toda frase. Em 4K dá para aproximar mais.
4. **Não some zoom a gesto.** Se a pessoa já se aproxima da câmera num trecho, deixe esse trecho sem zoom (use `--em` com os demais).
5. **Prova em `ver/`.** Salve uma folha de quadros do vídeo final e confira antes de entregar.

## Entrega

Ao final, informe: duração antes e depois, lista de silêncios cortados, retakes removidos, pendências de áudio e o caminho do arquivo limpo em `cortes/`. Não publique nem agende o vídeo.
