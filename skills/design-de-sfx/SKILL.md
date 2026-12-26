---
name: design-de-sfx
description: "Desenha os efeitos sonoros (SFX) de um vídeo vertical para Reels
  com narração: escolhe sons tonais na tonalidade da trilha, monta riser, hit,
  whoosh e cliques com timing e níveis, e confere tudo por medição. Use ao criar
  ou revisar SFX de vídeo curto."
---

## Objetivo
Montar a camada de SFX de um vídeo curto vertical com narração, alinhada à trilha, à cena e à fala, e verificar o resultado por medição, porque o agente não escuta o áudio.

## Procedimento
1. Leia as instruções e o registro do projeto antes de começar.
2. Liste as cenas com início e fim em segundos, a partir da transcrição da fala e da lista de motions. Classifique cada cena: texto digitado, foto, contagem de números, card, transição, logo ou fala pura.
3. Se você tiver um caderno de pesquisa sobre SFX (nós usamos o NotebookLM), consulte-o para cada cena com efeito. Descreva a cena em detalhe: duração, o que aparece, como entra e sai, o que a fala diz naquele trecho. Peça tipo de som, momento exato e nível. Use a resposta como base e confira com as regras abaixo.
4. Meça a tonalidade da trilha com `ferramentas/scripts/tom.py`. Ela costuma trocar maior pelo relativo menor, então considere as três opções mais prováveis. Escolha sons tonais dentro dessa tonalidade ou com notas comuns a ela.
5. Escolha os sons na biblioteca. Prefira sons tonais sem timbre de sino, cristal ou brilho agudo, que soam como fantasia. Meça cada escolha antes de encaixar.
6. Monte cada evento com ganho, pan, fade de entrada e saída, filtro por tipo (passa-baixa em whoosh e sub, passa-alta em cliques) e posição exata. Converta tempo em quadro com o frame rate exato do vídeo (por exemplo 24000/1001), não arredonde para 24 fps.
7. Feche o mix com loudnorm e alimiter, e um fade de saída onde o vídeo termina.
8. Exporte, faça a mescla com o vídeo e meça (ver Verificação).

## Timing e camadas
- Deixe um respiro de cerca de 80 ms de silêncio antes do impacto de riser ou hit, porque o silêncio curto dá força ao impacto.
- O riser termina no impacto, não depois. O impacto cai no quadro em que a imagem muda, por exemplo quando o logo aparece.
- Entre as camadas do impacto no mesmo quadro: whoosh grave, sub em mono e hit. O sub vai em mono porque em estéreo ele some no celular.
- Dê cauda ao hit com fade de cerca de 1,5 s. Corte seco soa como erro.
- Não ponha hit sem motivo visual ou de fala. Cada impacto precisa marcar algo na tela.
- Se a cauda passa por baixo de uma fala que volta logo, encurte ou baixe a cauda para não brigar com a voz.
- Em contagens (números, barras, pontos) use um clique ou batida por marco, não um efeito contínuo. Um som por marco dá ritmo sem poluir.
- Menos é mais: poucos eventos bem escolhidos. Cada evento precisa justificar sua presença.

## Níveis
- Cliques e moedas sob a fala: pico entre -20 e -16 dBFS. Abaixo disso somem no celular; acima brigam com a voz.
- Whoosh e riser de transição: entre -24 e -18 dBFS, conforme a cena.
- Impacto grave: perto de -18 a -16 dBFS, sem estourar.
- Soma de todos os efeitos no pior momento: pico em torno de -5 dBFS ou menos.
- Mix final: perto de -16 LUFS, com pico verdadeiro até -1,5 dBTP.
- Silêncio programado, por exemplo entre o fim da fala e um corte: meça zero na janela, não só confie no ouvido.

## Pitfalls de execução
- Chame o ffmpeg pelo caminho completo, porque o PATH do shell pode não incluir o Homebrew.
- Antes de rodar um script Python gerado, verifique a sintaxe (py_compile) e os colchetes. Um erro de sintaxe no meio de um gerador longo derruba a execução inteira.
- Ponha aspas em todo caminho com espaço ou parênteses. O zsh falha com glob sem correspondência.
- Em macOS, o sed in-place exige sed -i '' (sintaxe BSD).
- O ffmpeg -ss aceita um único valor por chamada; para vários quadros, faça um laço.
- Confirme que um segmento não está vazio antes de concatenar ou medir. Um trim fora do limite gera saída em branco e quebra o mix.
- Guarde a lista de eventos num único lugar e reutilize. Editar linhas espalhadas em vários scripts gera divergência.
- Não sobrescreva versões anteriores. Copie com cp -n e use número de versão novo.

## Cor e imagem (quando o trecho depende de tela)
- A correção do a-roll também vale para b-rolls, cards e motions. Todo elemento na tela recebe a mesma correção e a mesma LUT.
- Highlights: meça o topo com waveform, parade RGB e vetorscópio, e confira que os brancos ficam abaixo do teto pedido pelo projeto. Reduza o topo com uma curva depois da LUT, porque a LUT pode empurrar o vermelho.
- Ajuste de HSL só no a-roll, para escurecer vermelho e laranja claros da pele, sem mexer em sombras nem no fundo.
- Compare sempre com a versão aprovada anterior antes de aplicar.

## Fotos horizontais
- Em formato de álbum: cada foto cai inteira, com borda, leve rotação e sombra, empilhada sobre um fundo escuro com motion. Assim nenhuma pessoa é cortada e o enquadramento parece escolha.
- Dê zoom nos rostos em cada quadro de entrada para conferir.

## Verificação (o agente não escuta)
- Diga no resultado que a conferência foi por medição, não por escuta, e deixe a decisão auditiva para o usuário.
- Loudness e pico: ffmpeg com ebur128=peak=true, filtrando as linhas I e Peak.
- Nível de cada evento: astats ou volumedetect na janela do evento.
- Silêncio: silencedetect com limiar baixo, ou volumedetect na janela confirmando max_volume baixo.
- Quadros: extraia quadros nos tempos dos eventos e monte uma folha com grade. Confira rosto e texto em zoom.
- Cor: waveform, parade e vetorscópio no mesmo quadro, conferindo o teto de highlights.
- Apresente as medidas em tabela, com antes, depois e a meta de cada uma.

## Entrega
- Exporte para a pasta do projeto: vídeo, trilha separada, SFX separado e folha de quadros, com versão nova.
- Registre no arquivo do projeto as decisões: tonalidade, sons escolhidos, níveis e as respostas do notebook que mudaram o plano.
- Separe o que foi medido do que precisa de decisão auditiva.
