---
name: gcs-sincronizados
description: "Sincroniza GCs (gráficos de cena) com a locução em projetos de
  vídeo no HyperFrames: duração pela fala, posicionamento e verificação antes de
  renderizar. Use ao criar ou revisar GCs sobre locução."
---

## Objetivo
Criar ou revisar GCs de texto sobre a locução, com entrada e saída amarradas à fala, sem duração fixa.

## Procedimento
1. Leia o texto da locução com os tempos reais (transcrição ou marcação de palavras). Antes de fixar qualquer tempo, confirme no texto onde cada frase começa e termina.
2. Para cada GC, defina o início na primeira palavra da frase que o GC acompanha. Motivo: o GC precisa aparecer junto com a fala, não antes dela.
3. Defina o fim cerca de 0,3 s depois da última palavra da frase. Motivo: o texto precisa ficar visível até a fala terminar, mas sem sobrar tempo ocioso.
4. Não use duração fixa. Calcule o tempo de saída a partir da fala. Motivo: durações fixas fazem o GC sumir antes de a frase acabar.
5. Escolha o posicionamento pelo tipo de GC:
   - Frase longa ou nome de atração, como carros cenográficos: centralize na tela. Motivo: fica legível e equilibrado.
   - Data e local: mantenha embaixo à esquerda, no padrão da versão de referência. Motivo: manter a identidade entre versões.
   - Rótulo sobre pessoa: posicione na parte de baixo, sem cobrir o rosto. Motivo: não esconder o conteúdo principal do plano.
6. Ao alterar pausas da locução para dar mais tempo a um plano, gere arquivo de áudio novo e preserve o original. Motivo: a versão original precisa continuar disponível.
7. Ao encurtar pausas, confira o áudio nos pontos editados antes de entregar. Motivo: cortes de pausa podem soar abruptos.
8. Antes de renderizar, rode o lint do HyperFrames e corrija erros. Motivo: evita renderização de composição quebrada.
9. Renderize cada GC com o intervalo exato de início e fim. Use o formato e fps do projeto.

## Verificação
- Extraia quadros nos instantes de entrada, meio e saída de cada GC e confira se o texto está visível e o GC não some antes do fim da frase.
- Compare cada tempo com a transcrição, não com a estimativa.
- Meça o loudness final e confira se a locução está inteira.
- Informe o que foi verificado por quadro e o que não foi ouvido ou assistido em sequência.

## Regras de conteúdo
- Use apenas material liberado pelo cliente para o projeto. Não use imagens de outros anos ou de fontes não autorizadas sem aprovação explícita. Motivo: evita risco de uso indevido.
- Não registre datas ou dados como confirmados sem conferência na fonte.
- Não publique, agende ou envie nada para fora sem liberação explícita no chat.
- Não apague arquivos de cliente nem misture dados de clientes diferentes.

## Entrega
- Informe os tempos de cada GC, o posicionamento escolhido e os pontos onde a locução foi alterada.
- Liste o que ficou pendente de aprovação ou de escuta.
