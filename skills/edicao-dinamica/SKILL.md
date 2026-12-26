---
name: edicao-dinamica
description: Prepara o bruto (gira, corta pausas, cor), planeja e monta a edição dinâmica de um vídeo narrado com apresentador (ou clone), em que a fala ganha ilustração animada, lettering, tela cheia editorial ou b-roll de apoio, tudo sincronizado ao áudio. Gera a tabela de beats, constrói a composição no HyperFrames, chama a mistura de áudio (skill `edicao-de-audio`) e cuida de render, capa e entrega. Use quando alguém pedir "edição dinâmica", "edita esse Reel", "põe ilustração e b-roll na fala", "monta os beats", "lettering sobre o apresentador" ou "encaixa o material do get-brolls no vídeo". Não serve para comercial de produto sem apresentador, nem para coletar b-roll (isso é do get-brolls).
---

# Edição dinâmica

A fala é o roteiro visual. A pessoa apresenta a ideia e a edição a torna concreta: cada trecho ganha algo na tela que explica o que está sendo dito. Esta skill decide o que entra em cada trecho e quando. A construção técnica (composição, legenda, render) é do `hyperframes`; o material de apoio vem do `get-brolls`.

Método adaptado do pacote "Edição dinâmica Brabo com IA" (Fernando Araújo / Brabo Space), reescrito para HyperFrames. Os vídeos e o código de exemplo do pacote não foram incorporados.

O briefing e as correções de quem aprova prevalecem. Preserve cortes e arquivos já aprovados e faça ajustes pontuais sem refazer o vídeo.

## 1. Reúna os insumos

- Vídeo do apresentador e a transcrição com tempo por palavra. Para fala em português, `npx hyperframes transcribe ARQUIVO --language pt` com modelo multilíngue (`small`, `medium` ou `large-v3`). O padrão `small.en` traduz a fala para inglês.
- `ROTEIRO.md` e `entrega/` com `ORIGEM.md`, quando o get-brolls já rodou.
- Padrão de uma referência (cortes, ritmo, estilo de legenda), se houver `decupagem.md` ou um guia de vídeo da marca. Use as cores e fontes da marca atual, não as de vídeos antigos.
- Duração, resolução e FPS do arquivo e da composição. Confira com `ffprobe`, não pelo nome do arquivo.

Se a fala ainda não foi conferida com `tempo-de-locucao`, rode antes de montar os beats.

### Preparo do bruto de fala

Scripts em `~/.claude/skills/edicao-dinamica/scripts/` (usar com `python3 -I`; cada um tem o modo de uso no topo).

1. **Achar o que ainda não foi editado.** `brutos_nao_editados.py --brutos PASTA --finalizados PASTA`: compara sequências de 4 palavras entre a transcrição de cada bruto e a dos vídeos finalizados. Num teste com 8 brutos, os 6 já editados deram de 60 a 77% de coincidência e os 2 sem uso, de 1 a 2%. Confirme com a lista de vídeos publicados antes de afirmar.
2. **O bruto pode estar deitado.** Gravado com a câmera em pé, o arquivo sai 1920×1080 sem rotação, com a pessoa de lado. `transpose=1` gira 90° para a direita e dá 1080×1920 nativo, sem recorte nem ampliação. Olhe um quadro antes de decidir.
3. **Cortar as pausas pelo áudio, não pela Whisper.** A Whisper cola as palavras e não mostra pausa. `cortar_pausas.py segmentos` mede o silêncio com `silencedetect` (-35 dB, 0,25 s), preenche cada trecho com 0,10 s e grava o áudio só da fala. Exemplo real: 131 s de bruto renderam 58 s de fala útil.
4. **Transcrever o áudio já cortado** (`npx -y hyperframes transcribe audio.wav --model medium --language pt`; o `small` erra mais). Com a fala corrida, os tempos das palavras passam a valer. Depois `cortar_pausas.py edl --excluir N` mapeia as palavras para a linha do tempo final e descarta takes repetidos.
5. **Cor igual à das referências.** `curva_de_cor.py` compara quadros do bruto com os mesmos vídeos já publicados da mesma gravação e gera uma curva `curves` por canal. O look de uma pessoa muda com o tempo: pergunte qual vídeo publicado é a referência. Confira a imagem ao lado de um quadro publicado.
6. **Gerar o master.** `cortar_pausas.py master --giro transpose=1 --curva curvas.txt` corta, gira, aplica a cor e grava H.264 com keyframe a cada segundo, que o HyperFrames exige. Mantenha o FPS do bruto (23,976 = `24000/1001`; o `data-fps` do root aceita o racional).
7. **Transcrever o master pronto** para a legenda: o arredondamento em quadros desloca os tempos até ~0,1 s ao fim. A transcrição ainda erra ("tá" ou "está", "Eisso"): liste o ponto ambíguo para a pessoa conferir.
8. **Leia a fala final inteira contra o roteiro antes de animar.** Procure frase repetida, take que não está no roteiro e frase que termina no meio. Já aconteceu de um take errado só ser visto depois de cinco versões. Mostre a transcrição final junto com o primeiro preview, marcando as emendas.
9. **Trave o corte antes de animar.** Cortar depois que as cenas existem obriga a deslocar legenda, beats, `data-start` do index, automação da trilha e SFX (oito arquivos, num caso real). Se ainda precisar cortar, use `remover_trecho.py --master M.mp4 --saida N.mp4 --tempo INICIO:FIM`: corta por quadros inteiros, imagem e voz juntas, confere o número de quadros e imprime o deslocamento a aplicar nos tempos seguintes. Cortar a imagem por tempo e a voz por outro tempo dessincroniza (aconteceu uma vez), e sem `-fps_mode cfr` o ffmpeg perde quadros.

## 2. Monte a tabela de beats

Antes de construir qualquer cena, escreva `beats.csv` no projeto, com tempos reais em segundos:

`id, inicio, fim, fala, palavra_gatilho, modo, objeto, acao, resultado, midia, som, timing`

Para cada beat, complete a frase: "Ao ouvir X, a pessoa deve entender Y; vou mostrar Z fazendo W". Se Z não explica X, redesenhe.

**Gancho dos 3 primeiros segundos.** No topo do `beats.csv` (ou em `beats.md`), escreva uma linha "gancho 0-3 s" com duas partes: a primeira fala e o primeiro quadro, ambos vindos do roteiro aprovado. O beat 1 nasce dessa linha. Se a abertura mudar no roteiro, o beat 1 muda junto. Se o roteiro trouxer o gancho só como legenda, peça a divisão em fala e quadro antes de montar. Sem meta numérica de retenção.

A coluna `timing` marca `medido` (veio da transcrição ou foi conferido no áudio) ou `editorial` (estimado). Não derive alinhamento por palavra de timestamps de frase. Para uma ênfase exata, confira a palavra no áudio.

Beat, legenda e evento são camadas diferentes. Um beat pode ter várias legendas e vários eventos (clique, contagem, destaque). Não troque o visual a cada legenda.

**Ritmo e fim.** Nenhum trecho passa de 4 s sem a imagem mudar: corte, aproximação, texto, ilustração ou b-roll. A última fala e o último quadro puxam o começo, para o vídeo emendar quando repetir, sempre com o texto aprovado pela Redação. Se o roteiro não permitir, devolva à Redação.

## 3. Escolha o modo de cada beat

| Modo | Composição | Quando |
|---|---|---|
| Ilustração e apresentador | Visual em cima, pessoa embaixo, legenda perto da divisão | Explicar uma ação, comparação ou processo enquanto a fala continua |
| Lettering e apresentador | Frase curta em cima, pessoa embaixo | Destacar uma ideia que não pede demonstração |
| Tela cheia editorial | Fundo com texto dominante, às vezes uma imagem | Tese, contraste, pergunta, número, conclusão |
| Footage de apoio | Clipe aprovado do get-brolls em cima ou em tela cheia | A fala cita um fato, pessoa, produto, notícia ou tela que existe de verdade |
| Apresentador em quadro cheio | Pessoa ocupando o quadro, legenda na metade de baixo, troca de enquadramento (aberto e aproximado) | Modo base; vale quando nada precisa ser mostrado |
| Cartão sobre apresentador | Capa de livro, print ou card no centro, fundo desfocado, legenda desligada ou fora do cartão | A fala cita um objeto que cabe num cartão |
| Apresentador recortado sobre b-roll | Recorte do apresentador no centro, footage aprovado atrás | Pede recorte (`npx hyperframes remove-background`, local; o do Magnific limita a 20 s por clipe) |
| B-roll por cima com a locução por baixo | Corte seco para o footage em tela cheia. O vídeo do apresentador fica escondido e o áudio continua | Fala que cita algo mostrável. O master de vídeo segue montado sob o b-roll, sem reiniciar |

Posições do vídeo do apresentador por layout: `hyperframes/references/overlays.md`. Em vertical (1080×1920), a divisão em y=960 funciona, mas nada importante fica nos 168 px de cima nem abaixo de 1330 px (`hyperframes/references/types/vertical.md`). Confira rosto, boca e mãos no recorte.

Alterne os modos conforme a narrativa. Dois beats seguidos podem usar o mesmo modo. Não troque de layout só para cumprir uma fórmula. Na volta da tela cheia, o apresentador continua no instante certo, sem reiniciar.

### Footage de apoio

- Use só o que está em `entrega/` com `ORIGEM.md`. Clipe sem origem registrada não entra.
- Corte exatamente o intervalo aprovado. Se o beat for mais longo que o clipe, encurte o beat, mude o modo ou segure o último quadro com intenção. Não repita o clipe em loop sem avisar.
- O clipe entra sem som por padrão (`muted`). A voz do apresentador é a única fonte audível. Se o som do clipe importar, ele vai em `<audio>` separado, abaixo da voz.
- Grade, grão e blur passam por `npx hyperframes media-treatment`, nunca por filtro CSS.
- Se a plataforma ou o `ORIGEM.md` exigir crédito, ele vai na composição.
- Foto e print de site seguem a mesma regra: fonte real, não redesenhada.

## 4. Faça a ilustração executar o verbo

Transforme a ideia abstrata em estado visível. Escolher vira selecionar uma opção. Processo vira etapas se organizando. Comparar vira duas alternativas com foco alternando. Escala vira multiplicação. Resultado vira a ação concluída.

Uma interação tem estado inicial, ação, mudança e resultado legível. Se há clique, a ponta do cursor chega ao alvo e a resposta nasce do mesmo instante. Cursor, digitação e contador são recursos, não obrigações.

Desenhe interfaces e rótulos em HTML, em camadas editáveis. Use imagem só para fotografia, colagem e metáfora, e deixe área livre para lettering. Texto que precisa estar exato nunca vai dentro de imagem gerada. Mostre coisas reais a partir da fonte (tela do produto, logo da marca) e desenhe só o que não tem fonte.

Um protagonista visual por beat. Nomes, números e etapas na tela batem com o que foi dito.

## 5. Legenda e lettering são coisas diferentes

- Legenda segue a fala, em blocos curtos, sem antecipar a frase seguinte nem destacar palavra antes de ser dita. Detalhes em `hyperframes/references/captions.md`.
- Lettering sintetiza ou enfatiza e pode usar outras palavras, sem parecer citação literal.
- Texto de interface descreve o estado mostrado e fica dentro da ilustração.

Use as fontes da marca. O HyperFrames só resolve fonte por arquivo local. De exemplo, Gabarito (legenda e texto corrido) e Momo Trust Display (destaques) estão em `~/.claude/skills/edicao-dinamica/assets/fonts/` (Gabarito variável e Momo Trust Display, ambas SIL OFL 1.1, com o texto da licença e um `fonts.css` pronto). Copie a pasta para `assets/fonts/` do projeto, mas não linke o `fonts.css` como stylesheet: o `url()` de um CSS resolve relativo ao próprio CSS, vira `assets/fonts/assets/fonts/...` e dá 404 (`missing_stylesheet_asset`). Copie as duas regras `@font-face` para dentro do `index.html`, com `url("assets/fonts/...")` relativo ao documento. A Gabarito variável cobre pesos de 400 a 900, e a Momo Trust Display só tem o peso Regular.

Em tela cheia com lettering que já transmite a fala, não duplique com uma segunda legenda. Lettering por palavra mantém as posições finais, para a frase não pular a cada palavra.

## 6. Sincronize com o áudio

- O áudio é o relógio. A informação precisa estar reconhecível quando a fala chega nela. A palavra-chave dispara o evento, e a preparação pode começar antes, sem entregar a surpresa.
- Cada beat reserva entrada, ação, leitura do resultado e saída. Se a fala for curta, simplifique o visual. Nunca estenda a timeline para caber uma animação.
- Cortes caem nas pausas da fala. Preserve o último fonema e o espaço de saída.
- Se a fala foi cortada, mantenha o mapa fonte para saída e recalcule legenda, beats e eventos a partir dele. Subtrair a mesma duração de todos os timestamps acumula erro.
- Um vídeo master contínuo fica sob os overlays. Esconder o vídeo em tela cheia não pode interromper o áudio. Nunca deixe duas fontes de áudio audíveis.
- Mecânica de curvas, transições e cartas sobre apresentador: `hyperframes/references/motion.md` e `overlays.md`.

## 7. Trilha, SFX e VFX

Leia `references/som-e-vfx.md` antes de mexer em som. Em resumo: a voz é o relógio; trilha 12 a 14 dB abaixo da voz com ducking; poucos SFX, cada um com causa visível; o som se mede e não se ouve, então diga isso. Mixagem pela skill `edicao-de-audio`.

## 8. Construa e revise

1. `beats.csv` pronto e aprovado quando houver dúvida de direção.
2. Construa no HyperFrames seguindo o `hyperframes` (contrato, uma cena por sub-composição, ids estáveis).
3. `npx hyperframes check --json` e corrija todo erro.
4. Marque o início de cada beat com `data-beat` na composição, com o `id` do `beats.csv`. Rode `npx hyperframes timeline --json` e confira cada beat contra a tabela: início, fim e modo.
5. Siga `hyperframes/references/review.md`: `npx hyperframes snapshot --review` gera as três folhas (início e meio de cada cena e cada `data-beat`, faixa em cada corte, quadros dos beats em 360 px). Abra todas. Complete com `snapshot --at` em t-1, t e t+1 de cada troca de modo e no evento principal. Os avisos do `check` (`line_unread`, `dead_stretch`, `text_below_floor`, `first_frame_empty`) são perguntas: corrija ou justifique.
6. `npx hyperframes preview --background`, entregue a URL e espere a aprovação. Só renderize depois da aprovação, do pedido do arquivo ou de ordem para não parar.
7. Depois do render, confira com `ffprobe` duração, resolução e áudio, rode `npx hyperframes audio ARQUIVO --json` para ver onde o som bate e quão alto, e olhe quadros decodificados. O som é medido, não ouvido.

Armadilhas conhecidas de montagem (HyperFrames, corte, áudio): `references/armadilhas.md`. Leia uma vez antes de construir.

## 9. Render, capa e entrega

Leia `references/entrega.md` ao fechar. Ordem: render (`--quality delivery --frames-cache-dir off`, troca do áudio pelo `mix.wav`), capa (3 direções, quadro escolhido nas pausas do bruto), legenda do post (complementa e não resume), envio para a pasta de entrega, limpeza e retrospectiva.

## 10. Gaste menos tokens

Medido num Reel feito em uma sessão de 386 turnos: cerca de 68% do custo foi releitura do contexto a cada turno, 17% foi saída e 15% foi escrita de cache. O gasto vem de **contexto grande vezes muitos turnos**. As regras atacam isso sem cortar verificação:

1. **Uma fase por sessão.** (a) preparo do bruto e beats, (b) montagem e motion, (c) áudio, (d) legenda e entrega. Ao fim de cada fase, grave em `ESTADO.md` os valores aprovados, os comandos que funcionaram, os arquivos atuais e as pendências, e comece a próxima com `/clear`.
2. **Poucos turnos.** Encadeie comandos e faça chamadas independentes em paralelo.
3. **Não carregue o que não vai usar.** Leia as referências desta skill por fase.
4. **Imagens.** Uma folha de contato por verificação, só das cenas que mudaram, sem reler a mesma imagem.
5. **Renderize pouco.** Só depois da aprovação do preview. Antes, valide com `check`, `snapshot --at` e a mixagem por stems, que são baratos.
6. **Pesquisa.** Junte as perguntas em uma consulta e salve a resposta em arquivo.
7. **Esforço.** Baixo para copiar arquivo, render, upload e limpeza. Alto para roteiro, direção de arte e problema de sincronismo.
8. **Corte antes de animar** (passos 8 e 9 do preparo): refazer cenas e deslocar tempos foi um dos maiores consumos.

## 11. Relate o que foi verificado

Separe três níveis e não afirme o que não fez: verificação estrutural (check, timeline, ffprobe), quadros inspecionados (snapshots) e reprodução com áudio. Quadros isolados não provam sincronismo nem ritmo. Se você não reproduziu o áudio junto com a imagem, diga isso e aponte os trechos de risco (palavras-chave, cliques, contagens, emendas) para a pessoa ouvir.

Entregue os caminhos dos arquivos e um resumo curto do que mudou.
