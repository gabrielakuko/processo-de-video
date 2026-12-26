---
name: legendas-dinamicas
description: "Monta legendas dinâmicas de destaque para vídeos de marca: uma
  linha por tela, quebras nas pausas do áudio, fonte e tokens do design system,
  palavra de destaque em cor, checagem por folha de quadros. Use ao criar ou
  revisar legendas animadas de vídeos curtos."
---

## Procedimento

1. **Transcrição.** Gere a transcrição com timestamps por palavra antes de qualquer estilo. Rode uma transcrição por vez, com o modelo Whisper menor se a máquina tiver pouca memória (até 8 GB), porque transcrições paralelas com o modelo grande travam o computador. Confira se as palavras-chave batem com a fala real.
2. **Tempo do áudio, não da transcrição.** Não quebre telas nem marque entradas pelo arquivo de palavras (SRT) de transcrição, porque o fim de uma palavra costuma colar no começo da próxima. Meça no áudio original, de preferência o de 48 kHz do bruto (não uma cópia de 16 kHz feita só para transcrever), onde a voz respira e onde o som da primeira palavra começa. Cada tela entra nesse instante.
3. **Quebra de telas.** Use uma linha por tela, de 2 a 3 palavras, até 5 nas telas com destaque. Quebre nas pausas medidas e na pontuação. Nunca separe nomes próprios, nem entre telas nem dentro delas. Uma frase de destaque (ex.: "missão cumprida") ganha tela própria; pode levar uma palavra pequena antes.
4. **Tamanho e cor.** Use um tamanho único para todas as palavras. O destaque muda só a cor, da cor da marca, sem trocar fonte, tamanho nem escala, porque qualquer diferença extra distrai da leitura.
5. **Fonte.** Use os tokens completos da fonte do cliente (família, peso e letter-spacing), não só a família. Copie o peso e o tracking da definição do título do site; sem o peso certo a fonte parece genérica.
6. **Posição.** Fixe a legenda numa altura estável, abaixo do rosto ou no peito quando houver apresentador. Não mova a legenda entre telas, porque o movimento desvia a leitura. Use um halo ou sombra preta suave para legibilidade sobre fundos claros.
7. **Animação.** Use só um fade curto, no tempo da fala. Não anime posição nem digitação em legendas que a pessoa lê.
8. **Pontuação.** Pergunta leva interrogação. Nenhuma tela termina com ponto final ou vírgula, porque a legenda é fragmento e não frase fechada.
9. **Área segura.** Num quadro de 1080x1920 do Reels, as áreas cobertas são aproximadamente: os 210 px de cima, tudo abaixo de y 1520 e a coluna a partir de x 920 entre y 960 e 1520. Confira legendas e motions com esse overlay antes de mostrar.
10. **Conferência.** Extraia uma folha de quadros (tile) das telas com destaque e das transições, e meça a diferença entre quadros consecutivos para achar saltos. Confira nos quadros: palavras corretas, sem corte, sem sobreposição com o rosto, "R$" completo nos valores.
11. **Cortes e frames de transição.** Ao emendar takes, comece o corte no ponto em que o take novo já está estável. Um take que começa com 1 ou 2 quadros de transição gera pisca visível; corte esses quadros antes de render.
12. **Renders.** Faça a prévia do trecho alterado antes do render final. Num render final que repete uma prévia já aprovada, confira só por amostra e entregue o MP4 de postagem antes de qualquer master pesado.

## Regras

- Preserve a palavra que o apresentador falou, mesmo se a transcrição divergir. Se houver dúvida, sinalize ao usuário em vez de trocar.
- Preços sempre com "R$" e o mesmo tamanho para valores parecidos, porque a comparação precisa ser legível.
- Não aplique zoom, enquadramento ou efeito que o usuário não pediu. Efeito não pedido parece erro e tira o controle da entrega.
- Não confirme a aparência ou o som só com quadros parados: diga claramente que a conferência foi por quadros e peça revisão do usuário em movimento.
- Não publique, não agende e não envie o resultado para fora. Entregue o arquivo localmente e peça aprovação.
- Use os arquivos de fonte e de áudio do próprio projeto. Não reconstrua o áudio a partir de cópias de menor qualidade.

## Entrega

Descreva ao usuário o que mudou, em lista curta, com os tempos das telas. Informe o que foi conferido (quadros, medição de áudio) e o que não foi (assistir em movimento, ouvir). Peça a aprovação do usuário antes de seguir.
