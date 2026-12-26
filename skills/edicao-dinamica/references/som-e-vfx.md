# Trilha, SFX e VFX (leia na fase de som)

Leia também `hyperframes/references/sound.md` e `media-use/references/mixing.md`, que vêm com o HyperFrames.

- A voz é o relógio. A trilha que a pessoa mandou vem primeiro, como foi dada. Sem trilha, entregue sem e diga como adicionar.
- Trilha sob voz fica 12 a 14 dB abaixo dela e abaixa com ducking enquanto a pessoa fala. Meça a voz antes de escolher o volume. No preview do HyperFrames, use `data-automation` com lane de `volume` e tempos vindos da transcrição.
- Pico de cada arquivo em -1 dBTP ou menos. Mix final entre -16 e -14 LUFS.
- SFX são poucos e cada um tem causa na tela: whoosh em corte ou cartão rápido, pop em número ou selo, clique em clique real, tick em texto que chega, impacto uma vez no ponto de virada. O pico do som cai um quadro depois da imagem. Alterne duas ou três variações do mesmo som.
- Fontes, nesta ordem: arquivo da pessoa ou da marca; geração (Magnific, por exemplo); Openverse, só CC0 e CC BY com crédito; e a biblioteca de SFX do `media-use`. Diga o custo antes de gerar.
- Registre fonte, licença, prompt e modelo de cada faixa no `CREDITS.md` do projeto.
- Antes de buscar trilha, pergunte se a pessoa tem uma e mostre 3 trechos de 10 s em estilos diferentes. Música escolhida só por metadado não vai para o corte.
- VFX: procure no registro (`hyperframes-registry`) antes de escrever à mão. Textura e cor em footage passam por `media-treatment`, nunca por filtro CSS.
- O HyperFrames não normaliza nem faz ducking da voz do master. A mistura final sai do `mixar_voz_trilha_sfx.py` (skill `edicao-de-audio`: três stems e o mix), e o vídeo renderizado entra só com a imagem (`-c:v copy`). Os volumes do `index.html` valem para o preview.
- O agente mede o som (`npx hyperframes audio`, `medir_mix.py`) e não ouve. Diga isso no relatório e liste os pontos para a pessoa ouvir.

Openverse: `https://api.openverse.org/v1/audio/?license=cc0,by&category=music&q=...`. Crédito CC BY vai no `CREDITS.md` e na legenda do post.
