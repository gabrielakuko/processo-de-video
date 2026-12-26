---
name: ducking-de-trilha-no-premiere
description: Faz ducking de trilha sob locução no Premiere via keyframes no MCP,
  com trilha sobe só em pausas de 2 s sem fala, e verifica os keyframes na
  resposta. Use ao mixar música de fundo com narração em vídeos.
---

## Objetivo
Mixar trilha sob locução no Premiere: a trilha cai quando a voz entra e sobe só em pausas longas de silêncio.

## Procedimento
1. **Mapear a fala.** Gere a transcrição da locução com timestamps de palavra (Whisper/hyperframes transcribe, `--language pt`). Liste as pausas entre palavras. Marque como janela de subida apenas pausa de pelo menos 2 s sem fala seguida de silêncio. Pausas curtas (ex.: 0,5 s antes de um nome ou slogan) não são janela. Motivo: subir em pausa curta faz a trilha pulsar e atrapalha a fala.
2. **Calcular os níveis.** Use -14 dB sob a voz como nível de trilha em fala (faixa aceitável 12 a 14 dB abaixo). Use o nível cheio da trilha nas janelas de pausa. Motivo: a faixa fica audível sem competir com a voz.
3. **Posicionar os keyframes antes da fala.** Coloque o keyframe de descida em cerca de 0,2 s antes de cada início de fala, não no início exato. Motivo: a trilha já deve estar baixa quando a palavra começa.
4. **Aplicar pelo MCP do Premiere.** Use `add_audio_keyframes` no clipe da trilha, na faixa A2, com a lista `[{time, level}]` em segundos da sequência. Crie um script de cliente em diretório próprio, que abre o servidor MCP com `PREMIERE_TEMP_DIR` apontando para a pasta de bridge.
5. **Verificar a resposta.** Confira `success` e a lista de keyframes que falharam na resposta. Se algum falhar, corrija e reenvie só os que falharam. Não dê o trabalho como pronto com falha pendente. Motivo: o MCP pode aceitar a chamada e ignorar keyframes individuais.
6. **Renderizar e medir.** Exporte a prévia 720p e meça com `ffmpeg -af ebur128=peak=true` (alvo perto de -15 LUFS, pico abaixo de -0,5 dBFS). Motivo: confirma o nível sem depender de escuta.

## Armadilhas
- Trilha longa em loop: analise a primeira volta do trecho e não a música inteira. Motivo: volta repetida gera janelas idênticas e análise duplicada.
- Conferir vocal na trilha antes de escolher: se a trilha tem voz cantada, ela compete com a locução. Prefira versão sem vocal para mixar sob narração. Motivo: duas vozes na mesma faixa de frequência anulam a inteligibilidade.
- Corte de trilha com fade de saída: deixe fade curto (cerca de 1,5 s) no fim de cada corte. Motivo: evita clique no ponto de corte.
- Mudança de volume de clipe: se for preciso ajustar o nível geral da trilha, faça isso por ganho de clipe antes dos keyframes, não recalculando todos. Motivo: mantém os keyframes relativos corretos.
- Não ouvir o resultado: a verificação é só numérica. Diga isso na entrega e peça confirmação de escuta para os trechos críticos.

## Como o usuário quer o resultado
- Duas versões quando houver escolha de trilha, com nomes que indiquem a trilha usada, para comparação.
- Locução inteira, sem corte nem perda de palavra.
- Trilha baixa durante a fala, subindo só nas pausas longas.
- Arquivos finais na pasta de aprovação, em 720p, e mensagem curta dizendo o que foi medido e o que não foi ouvido.

## Checagem final
- `success` verdadeiro e nenhum keyframe falho na resposta do MCP.
- Transcrição confere com as janelas de subida.
- LUFS e pico dentro da faixa.
- Trecho de fim com subida ocorrendo no tempo previsto.
