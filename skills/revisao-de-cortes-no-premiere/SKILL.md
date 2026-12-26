---
name: revisao-de-cortes-no-premiere
description: "Revisa cortes de um vídeo já montado no Premiere: detecta trocas
  de plano com ffmpeg, confere cada corte frame a frame para que cada plano
  fique inteiro, e reaplica os cortes pelo MCP sem perder sincronia nem trechos
  da locução. Use quando o pedido for conferir ou corrigir cortes mal
  posicionados."
---

## Objetivo
Revisar os cortes de um vídeo já montado, garantindo que cada corte caia na fronteira real entre planos, sem piscar de cena vizinha, e que a locução continue inteira e sincronizada.

## Procedimento
1. Ler duração e taxa de quadros com ffprobe, por exemplo: `ffprobe -v error -show_entries format=duration:stream=r_frame_rate -of compact ARQUIVO`. Use a taxa exata (ex.: 30000/1001), não arredonde para 30.
   - Por quê: arredondar a taxa desloca os tempos em frames e gera cortes fora do lugar.
2. Detectar trocas de plano com o filtro scene e limiar baixo: `ffmpeg -hide_banner -i ARQUIVO -vf scale=320:-1,select='gte(scene,0)',metadata=print:key=lavfi.scene_score:file=scores.txt -f null -`. Depois, extraia os pares tempo/score do arquivo gerado e aplique limiar 0,12.
   - Por quê: limiar mais alto perde trocas curtas, justamente os cortes de 1 a 3 frames dentro do plano vizinho.
3. Fundir candidatos a menos de 3 frames (cerca de 0,1 s) em um único corte.
   - Por quê: uma troca gera vários picos próximos, e contá-los separadamente cria cortes falsos.
4. Montar a lista de planos: bordas = [0] + cortes + [duração]. Cada plano é um par início/fim.
5. Conferir cada corte frame a frame antes de alterar qualquer coisa:
   - Extraia um quadro por frame na janela de ±3 frames em volta do corte (`ffmpeg -ss T -i ARQUIVO -frames:v 1`), com o timestamp desenhado na imagem (drawtext), e monte uma folha de contato.
   - Verifique se o último quadro do plano A e o primeiro do plano B estão corretos e se nenhum quadro do vizinho entra no início ou no fim do plano.
   - Por quê: o detector acha a troca, mas não diz onde o plano realmente começa; só a inspeção visual confirma o limite.
6. Ajustar pontos de entrada e saída: encurte o plano que invade o vizinho, mantendo a duração total. Registre quais trechos foram ajustados.
7. Ao juntar pedaços de planos que vieram do mesmo bruto, confira a continuidade frame a frame antes de unir.
8. Refazer cortes no Premiere pelo MCP:
   a. Inicie o servidor MCP com node, passando a variável PREMIERE_TEMP_DIR apontando para a pasta de bridge. Use um cliente que envie chamadas e aguarde a resposta pelo ID.
   b. Antes de editar, liste trilhas e clipes da sequência (list_sequence_tracks). Trabalhe pelos IDs retornados, nunca pela posição.
   c. Converta segundos em posição da timeline com a taxa exata e o deslocamento inicial da sequência: T = (deslocamento + round(t × taxa)) / taxa.
   - Por quê: o Premiere trabalha em ticks, e a conta sem o deslocamento joga o corte para fora do lugar.
   d. Mantenha os tempos da timeline iguais aos originais sempre que possível, para não sair de sincronia com a locução.
   e. Remover clipes de áudio pode apagar trechos da locução. Depois de qualquer remoção ou recorte no áudio, liste a trilha de voz de novo e confirme que ela cobre do início ao fim sem buracos. Se faltar algo, reinsira o trecho.
9. Exportar prévia para revisão: se o Media Encoder não estiver instalado, use o comando interno de exportação do Premiere. Confira duração e intervalo do trecho exportado.
10. Medir áudio da prévia: `ffmpeg -i PREVIA -af ebur128=peak=true -f null -` e leia I (LUFS), LRA e Peak. Informe os números e deixe claro que medir não é ouvir.
11. Fechar: salve o projeto, anote no arquivo de estado os cuidados encontrados (ex.: trecho de áudio que foi apagado e recolocado) e informe o que não foi assistido em sequência.

## Arquivos externos e limites
- Se a trilha ou o bruto não estiver sincronizado localmente, não contorne avisos de segurança de download. Peça ao usuário que baixe ou crie um atalho, e confirme tamanho e duração antes de usar.
- Se a trilha for muito mais longa que o necessário, extraia trechos de 30 s com início e fim limpos e apresente antes de encaixar.
- Não publique, não agende, não envie mensagens externas e não altere tarefas sem liberação explícita do usuário.

## Resultado esperado
- Cada corte dentro de um plano só, sem piscar de cena vizinha.
- Locução inteira e sincronizada com a timeline original.
- Relatório curto com o que estava errado, o que foi feito e o que o usuário precisa olhar no Premiere (ex.: trechos do meio, onde a medição não basta).
- Não afirme que assistiu se apenas mediu.

## Verificação final
- Recontar as trocas com o mesmo filtro scene e confirmar que cada corte está na borda de um plano.
- Conferir os quadros nas bordas alteradas.
- Listar a trilha de voz e confirmar cobertura sem buracos.
- Comparar os tempos da timeline com os originais.
- Confirmar que o projeto foi salvo.
