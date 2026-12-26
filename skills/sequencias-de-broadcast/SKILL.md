---
name: sequencias-de-broadcast
description: "Monta e valida sequência de broadcast para TV a partir de uma de referência: duplicar, trocar o aninhado, ajustar o fader da A12, exportar o MXF direto pelo Premiere e medir loudness por par de canais no arquivo. Use ao preparar entregas de TV."
---

## Procedimento

1. Duplique a sequência de broadcast de referência (ela traz o medidor de loudness na master e o limitador na A12). Organização: pasta do vídeo > subpasta "Broadcast" com uma sequência por emissora, por exemplo "| BROADCAST EMISSORA A" e "| BROADCAST EMISSORA B".
2. Troque o aninhado no V1 e na A12 pela "| EDIT" do mesmo vídeo e canal. Entrada/saída: 0 a 39,039 s na emissora com claquete de 5 s e 0 a 38,038 s na emissora com claquete de 4 s.
3. Antes, confira que a edição termina exatamente em 37,037 / 36,036 s (último quadro do comercial com imagem; 30 s cheios).
4. Ajuste o nível no fader da A12 (clipe em 0 dB; o limitador vem antes do fader, ganho no clipe só achata). Pan da A12 centralizado.
5. **Calibre pelo arquivo exportado, não pelo medidor da master.** O medidor da master está em layout 5.1 e soma os canais; o controle de qualidade da emissora mede cada par estéreo. Num caso real a master marcava -23,4 e a emissora mediu -26,7 e recusou ("Audio is too quiet").
   - Exporte e meça cada par: `ffmpeg -i X.mxf -filter_complex "[0:a:0][0:a:1]amerge=inputs=2,ebur128=peak=true" -f null -` (repita para 2/3 e 6/7).
   - Alvo: todos os pares entre -23,0 e -24,0 LUFS, com folga de ~0,2 abaixo de -23. Corrija o fader na diferença medida (1 LU = 1 dB) e exporte de novo.
   - Anote o valor final do fader: ele serve de ponto de partida para os próximos filmes da mesma campanha.
   - Fader só muda pela tela (Mixer da faixa de áudio). O mixer não troca de sequência fácil: duplique a sequência já calibrada em vez de recalibrar cada uma.
6. Exporte direto pelo Premiere (`exportAsMediaDirect`), sem Media Encoder, com preset XDCAMHD 50 NTSC 60i alterado para 8 canais (`ADBEAudioNumChannels` = 8). Uma exportação por vez; verifique a ponte entre elas.
7. Apague os `.xmp` ao lado de cada MXF. Nova exportação = nova versão (v2), sem sobrescrever.

## Critérios

Valores usados em entregas no Brasil. Confirme sempre a especificação da emissora antes de exportar.

- Loudness por par 1/2, 3/4, 7/8: -23 LUFS (+0/-1); true peak ≤ -3 dBTP; LRA ≤ 8 LU.
- Canais 1-4 e 7-8 com programa; 5/6 mudos; claquete e blacks em silêncio; duração 39,039 / 38,038 s.

## Como responder
Tabela por arquivo: par 1/2, 3/4, 7/8, true peak, LRA; caminho; fader final; o que não foi verificado.
