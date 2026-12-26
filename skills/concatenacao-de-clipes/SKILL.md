---
name: concatenacao-de-clipes
description: Concatena clipes de vídeo em um único arquivo com ffmpeg sem perder
  quadros e mantendo a sincronia com o áudio. Use ao juntar cortes, proxies ou
  brutos e antes de mixar a voz.
---

## Procedimento

1. **Antes de concatenar, conte os quadros de cada parte.** Para cada clipe, rode `ffprobe -v error -count_packets -select_streams v -show_entries stream=nb_read_packets,r_frame_rate -of csv=p=0 arquivo.mp4` e anote a duração com `-show_entries format=duration`. Motivo: a cópia direta pode perder quadros e desalinhar a imagem da voz.
2. **Gere a lista do concat com caminhos absolutos ou relativos ao diretório de trabalho.** Use `ls c*.mp4 | sed 's/^/file /' > lista.txt`. Motivo: o concat demuxer lê os caminhos a partir do arquivo de lista.
3. **Se a taxa de quadros não for constante, normalize o tempo.** Use `ffmpeg -v error -y -f concat -safe 0 -i lista.txt -map 0:v -an -dn -vf "setpts=N/(24000/1001)/TB" -fps_mode passthrough -video_track_timescale 24000 -c:v libx264 -preset veryfast -crf 20 -pix_fmt yuv420p saida.mp4`. Motivo: o setpts recria o tempo por quadro e o passthrough evita duplicação ou descarte.
4. **Não combine `-r` com `-fps_mode passthrough`.** O ffmpeg recusa a combinação, pois são opções contraditórias. Motivo: o `-r` força CFR e o passthrough pede timestamps originais.
5. **Reconfira após gerar.** Conte os pacotes de vídeo de novo e compare com a soma dos clipes. Confira também a duração do vídeo com a do áudio. Motivo: uma diferença de quadros indica perda ou duplicação antes da mixagem.
6. **Só então mixe o áudio.** Corte cada pedaço de voz na duração exata do trecho de vídeo correspondente, para que ambos tenham a mesma duração total. Motivo: se a soma das partes do áudio divergir do vídeo, a fala se desloca ao longo do arquivo.
7. **Ao montar o arquivo final, remova streams e metadados indesejados.** Use `-dn -write_tmcd 0 -map_metadata -1` e mapeie explicitamente `0:v:0` e `1:a`. Motivo: streams extras de dados ou timecode podem alterar a duração percebida.

## Armadilhas

- **Cuidado com arquivos de proxy ausentes.** Antes de listar um clipe, verifique que o arquivo existe com `ls`; um glob sem correspondência quebra o laço. Motivo: o shell interrompe o comando e a lista fica incompleta.
- **Não execute scripts de teste em paralelo.** Antes de iniciar um render, confirme que nenhum processo anterior ainda está rodando com `pgrep -fl ffmpeg`. Motivo: duas cópias competindo pelo mesmo arquivo de saída geram resultados inconsistentes e demora.
- **Evite somar durações com `bc` sem tratar `N/A`.** Substitua valores `N/A` por 0 antes da soma. Motivo: um clipe sem duração legível zera ou quebra o total.

## Como o usuário quer o resultado

- Prévia rápida em resolução baixa primeiro, para validar cortes e áudio. Só então o render final.
- Nomeie os arquivos com versão e sufixo (`-previa540`) e registre no projeto.
- Não diga que o resultado foi ouvido: relate apenas o que foi medido (quadros, durações, níveis em LUFS e pico).

## Checagem final

- Quadros de vídeo: soma dos clipes igual ao total do arquivo final, sem repetidos.
- Duração do vídeo igual à do áudio, com diferença de no máximo um quadro.
- Pico de áudio abaixo de 0 dBFS e volume final na faixa pedida.
- Entregue a lista do que entrou, do que saiu e as medições, deixando a escuta de emendas para o usuário.
