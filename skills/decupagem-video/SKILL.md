---
name: decupagem-video
description: Faz a decupagem e a análise técnica de um vídeo pronto (cortes e transições com tempo, ritmo, pausas, volume, transcrição com tempo por palavra, legenda fixa lida por OCR e um .srt) usando só ffmpeg e HyperFrames, sem instalar nada. Use quando alguém mandar um vídeo já editado ou publicado e pedir para analisar, revisar, decupar, medir ritmo, extrair o padrão de edição de um cliente, gerar .srt, ou montar a seção de vídeo do VIDEO.md de um cliente. Não reconstrói nem edita o vídeo (isso é do hyperframes).
---

# Decupagem de vídeo pronto

Entrada: um arquivo de vídeo finalizado. Saída: pasta com `decupagem.md`, `cortes.json`, `transcript.json`, `legendas_transcricao.srt` e `ocr_legendas.json`.

O vídeo de referência de um cliente é um dos formatos dele, não o único. Em `VIDEO.md` do cliente, cada formato ganha a sua seção.

## Como rodar

```bash
python3 -I ~/.claude/skills/decupagem-video/scripts/decupar.py VIDEO --saida PASTA \
  --glossario GLOSSARIO.txt --minusculas --sem-pontuacao --max-palavras 7
```

- `--glossario`: arquivo com linhas `errado=certo` (por exemplo `nome ouvido=Nome da Marca`). O Whisper erra nome de marca. A grafia certa vem das legendas do próprio vídeo.
- `--minusculas`, `--sem-pontuacao`, `--max-palavras`: copiam o estilo de quebra de legenda do cliente. Ler o estilo em `ocr_legendas.json` (palavras por bloco, maiúscula, pontuação) antes de escolher.
- O glossário de cada cliente fica no projeto dele. A troca é por prefixo de palavra. Confira a grafia na legenda queimada do vídeo antes de listar.
- O Whisper inventa despedida ou crédito no silêncio do end card ("até a próxima", "Legendas pela comunidade de Amara.org"). O script corta essas frases quando aparecem depois do último silêncio do arquivo. Se aparecer outra frase inventada, acrescente em `FRASES_ALUCINADAS` no `decupar.py`.
- `--sem-ocr` pula o OCR. `--retranscrever` ignora um `transcript.json` existente.
- `--modelo` escolhe o Whisper: `small` (padrão, cerca de 0,9 GB de RAM), `medium` (2,2 GB) ou `large-v3` (cerca de 4 GB, trava máquina de 8 GB com outros apps abertos). Medido num vídeo de 29 s: o `small` ficou tão próximo do `large-v3` quanto o `medium`. Usar `large-v3` só se o `small` errar muita palavra, e o glossário cobre nome de marca.
- A transcrição usa `npx hyperframes transcribe --language pt` com modelo multilíngue (`small`, `medium` ou `large-v3`). O padrão do hyperframes (`small.en`) traduz a fala para inglês.

Requer o `ffmpeg-full` (filtros `scdet` e `ocr`, `libtesseract`) e `/opt/homebrew/share/tessdata/por.traineddata`. Ferramentas open source, nada a instalar.

## O que o script mede e como ler

- Cortes: nota do `scdet` por quadro. Pico isolado de 1 a 2 quadros é corte seco. Rajada de 3 ou mais quadros com pico alto é efeito ou troca de enquadramento (0,2 a 0,5 s). Janela de 5 ou mais quadros com notas médias e sem pico é transição gradual. Não existe detector pronto de dissolução no ffmpeg nem no PySceneDetect. Uma dissolução de verdade aparece como nota baixa e constante, não como pico.
- Pausas: `silencedetect` a -35 dB e 0,3 s. Nos vídeos de fala, os cortes caem nas pausas (8 de 9 num vídeo medido). Usar isso ao editar vídeos novos do cliente.
- Volume: `ebur128`. As fontes citam -14 a -16 LUFS para redes sociais (guia de fornecedor, não norma). Perguntar se o arquivo analisado é o postado ou a exportação do celular.
- Ritmo: planos, duração média de plano, cortes por minuto, palavras por minuto.
- Números de ritmo de blogs (plano de 1 a 2 s, corte a cada 3 a 5 s) são opinião de fornecedor sem estudo. O padrão de verdade é o vídeo do cliente.

## Regras sobre legenda

1. Texto e tempo de cada palavra vêm da transcrição, com o glossário aplicado.
2. O OCR serve só para tempo de aparição e estilo de quebra. Ele perde acentos ("negcio", "decises") e lê menu de tela junto. O script já descarta blocos que não batem com a fala.
3. Legenda sobre gravação de tela mistura com o texto do menu e o OCR costuma perdê-la. Nesses trechos, confiar no tempo da transcrição e conferir nos quadros.
4. Os 3 primeiros segundos de um vídeo costumam ter título animado. Ele não entra no `.srt`.
5. Palavras de destaque no centro do quadro: o OCR falha enquanto o texto anima. Fazer uma passada dedicada (`crop` em torno de 71% a 85% da altura, `lutyuv` a 225, `scale` 2x, 30 fps) e confirmar nos quadros. Margem de 0,1 s.
6. O OCR roda a 15 quadros por segundo (margem de 0,07 s). Para legenda com precisão de quadro, repetir a 30.

## Depois do script, sempre

- Olhar quadros ao redor de cada rajada e de cada transição gradual antes de afirmar o tipo (efeito, zoom, deslize, dissolução). A tabela só diz que algo aconteceu.
- Registrar no `VIDEO.md` do cliente: nome correto da marca e glossário, estilo de legenda, ritmo, tipos de transição, volume alvo e a duração do end card.
- Na ficha do Reel analisado, registrar o gancho dos 3 primeiros segundos: categoria do gancho (ex.: pergunta, promessa, contraste, número, cena em ação), formato do vídeo e, se houver, primeira fala e primeiro quadro. É observação por perfil, sem virar regra nem meta. Alimenta o registro de ângulos do Social. Nunca cruzar com dados de outro cliente.
- Não enviar o vídeo de um cliente para fora da máquina. A `reverse-any-video` do HyperFrames exige conta HeyGen e plano Pro e reconstrói o vídeo, não faz decupagem.
- Nunca usar material de outro cliente como exemplo.

## Limites conhecidos

- A classificação de cortes é por nota de imagem. Câmera muito rápida ou flash de luz podem gerar falso corte.
- Dissolução lenta e suave não é detectada. Se o cliente usar, rodar um detector neural (TransNetV2, MIT) só nesse caso, com aval da pessoa para instalar.
- Escala de plano (close, médio, aberto) não é medida. Se for preciso, usar a altura do rosto dividida pela altura do quadro com um detector de rosto de licença aberta, conferida na fonte.
