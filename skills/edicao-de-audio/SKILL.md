---
name: edicao-de-audio
description: Mixa e trata o áudio de vídeo curto com voz falada, trilha e SFX usando só ffmpeg. Mede a voz antes de decidir qualquer volume, trata a voz (EQ, compressão, de-esser), abre espaço para a voz na trilha, faz ducking suave, posiciona os SFX, normaliza em LUFS e grava stems separados (voz, trilha, SFX, mix). Use quando pedirem mixagem, equalização, normalização, ducking, "o som ficou ruim", "a trilha está alta", "voz abafada" ou stems para o Premiere. Não grava nem gera música e SFX (isso é do media-use e do Magnific) e não ouve o resultado.
---

# Edição de áudio para vídeo curto

Método que saiu de um Reel real, refeito três vezes. As duas primeiras versões foram rejeitadas: a trilha saiu tão alta quanto a voz e a voz só tinha filtro de graves e normalização. Os valores são pontos de partida de guias e fabricantes, não norma. O agente não ouve o resultado: ele mede, e quem aprova ouve e decide.

Skills irmãs: `edicao-dinamica` (monta o vídeo e chama esta etapa), `hyperframes` e `media-use` (trilha e SFX).

## 1. Meça antes de decidir qualquer volume

```bash
ffmpeg -hide_banner -i MASTER.mp4 -vn -af ebur128=peak=true -f null - 2>&1 | grep -E "^\s+(I|LRA|Peak):"
```

Meça a voz do bruto e a trilha. Num caso real a voz estava em -25,1 LUFS e a trilha entrou em -25,9, porque a voz foi suposta em -16. Nunca suponha. Faixa de referência do mix final: -14,7 a -16,2 LUFS.

## 2. Cadeia da voz (lapela, voz masculina)

Ordem "sanduíche": EQ que corta, compressor, EQ que acrescenta. Todos são filtros do ffmpeg.

| Etapa | Filtro | Valor inicial |
|---|---|---|
| Passa-alta | `highpass=f=80:p=2` | 70 a 80 Hz |
| Lama da lapela | `equalizer=f=250:t=q:w=1.4:g=-3` e `f=500:w=1.2:g=-1.5` | 3 a 5 dB em 200 a 350 Hz, 1 a 2 dB em 400 a 600 Hz |
| Compressão | `acompressor=threshold=0.063:ratio=3:attack=6:release=120:makeup=2` | 3:1, ataque rápido |
| De-esser | `deesser=i=0.4:m=0.6:f=0.5` | 3 a 5 dB nos "s" (4 a 8 kHz) |
| Presença | `equalizer=f=3000:t=q:w=0.9:g=2.2` | 2 a 4 dB entre 2 e 5 kHz |
| Ar | `highshelf=f=10000:g=1.2` | 2 a 3 dB acima de 10 kHz |
| Nível | `loudnorm=I=-16:TP=-1.5:LRA=7,aresample=48000` | -16 LUFS; o `loudnorm` sobe a taxa para 192 kHz |

Ruído: só com mão leve (`afftdn` demais deixa a voz robótica). Voz limpa dispensa. Divergências entre as fontes: reforçar 1 a 3 dB em 200 a 300 Hz (corpo) contra cortar (lapela perto do peito); de-esser antes ou depois do compressor; RedShark News desaconselha de-esser e prefere baixar o volume dos "s" à mão.

## 3. Trilha

- `highpass=f=35` para limpar o subgrave que não é da batida.
- Abrir o espaço da voz cortando a trilha: `equalizer=f=300:g=-2`, `f=1500:t=q:w=0.6:g=-4.5` (800 Hz a 3 kHz, 3 a 6 dB) e `f=3500:g=-3` (2,5 a 5 kHz).
- Liberar o centro do estéreo para a voz: `extrastereo=m=1.3`. No celular o som é quase mono; uma trilha medida caiu 3,2 dB somada em mono.
- Sample de voz humana na trilha briga com a locução de qualquer jeito: avalie trocar a faixa.
- Ducking por `sidechaincompress` com a voz como chave (filtrada de 200 Hz a 4 kHz e adiantada 120 ms): `threshold=0.05:ratio=3:attack=40:release=700`. Ataque de 15 ms com razão 6 bombeia. As fontes divergem sobre a profundidade: 2 a 5 dB (padrão do DaVinci) contra empurrar a trilha para -18 a -25 dB; batida pesada pede mais.
- Nível: a trilha fica 12 a 14 dB abaixo da voz enquanto a pessoa fala (em torno de -29 LUFS), sobe uns 6 dB no encerramento sem voz, com fade de 0,8 s na entrada e 1,5 s na saída.
- **Alinhamento do drop (vídeo curto):** não deixe intro longa de trilha rodando sobre o gancho. Meça o salto de energia da trilha (`ebur128`) para achar o drop e corte o início (`atrim=start=...`) para o drop bater exatamente na virada da fala (ex.: fim da pergunta de gancho).
- Aftermovie de evento (depoimentos com vários falantes): a trilha foi fixada 18 LU abaixo da voz durante as falas e 1 LU abaixo na abertura e no encerramento, com envelope de volume por quadro (`volume=eval=frame`). A versão anterior, com a trilha mais perto da voz, foi reprovada ("trilha muito alta"). Como fazer: meça a voz já tratada do mix (`ebur128`, foi -21,0 LUFS), calcule o ganho da trilha `g = 10^((VL - 18 - ML)/20)`, com `ML` a loudness da trilha medida, e aplique `g` nos trechos de fala. Mix final em -15 LUFS com pico perto de -1,6 dBTP (`alimiter` no fim).
- Sincronismo antes de entregar: transcreva 3 trechos curtos do render (início, meio e fim das falas) e compare o tempo de cada palavra com o da transcrição do bruto. Foi assim que se pegou o áudio 7,5 s adiantado da v1.

## 4. SFX

Picos uns 7 dB abaixo do pico da voz, nunca mais altos que ela, exceto um impacto intencional. Efeito pequeno (pop) fica bem abaixo. Desloque levemente para esquerda e direita, alternando, para não lotar o centro; impactos e brilhos ficam no centro. Cauda longa que cai sobre a fala (whoosh de 5 s) pede -3 dB a mais.

## 5. Rodar

```bash
python3 -I ~/.claude/skills/edicao-de-audio/scripts/mixar_voz_trilha_sfx.py \
  --voz MASTER.mp4 --trilha TRILHA.wav --saida exports/stems \
  --dur 63.5 --fim-voz 58.5 --html index.html --raiz PROJETO --base-db -8
```

Opções: `--perfil-voz eco` (captação com eco, seção 8), `--voz-pronta` (a voz já foi tratada, só normaliza), `--lowpass-trilha 5000` (padrão) e `--sfx-db -2`. Grava `voz.wav`, `trilha.wav`, `sfx.wav` e `mix.wav`. Os SFX vêm das tags `<audio id="sfx-...">` do `index.html`. Ajuste `--base-db` até a trilha ficar 12 a 14 dB abaixo da voz. Entrega: a imagem do render do HyperFrames entra com `-c:v copy` e o áudio vem do `mix.wav`:

```bash
ffmpeg -i RENDER.mp4 -i exports/stems/mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -ar 48000 -movflags +faststart -shortest FINAL.mp4
```

O HyperFrames não normaliza nem faz ducking da voz do master, então os volumes do `index.html` valem só para o preview. O `alimiter` reescala o pico para 0 dBFS se o `level` não for 0 (o script já cuida). Mantenha os stems entregues: ele abre no Premiere e mexe em cada faixa.

## 6. Verificação (medida, não escuta)

```bash
python3 -I ~/.claude/skills/edicao-de-audio/scripts/medir_mix.py --stems exports/stems --fim-voz 58.4 --bruto MASTER.mp4
```

Mostra: voz em -16 LUFS com pico até -1,5; trilha 12 a 14 dB abaixo; SFX uns 7 dB abaixo do pico da voz; mix entre -14,7 e -16,2 com pico até -1,4; faixa de 500 Hz a 4 kHz com a voz 15 a 20 dB acima da trilha; queda da trilha em mono; e o balanço da voz (no caso medido, +2 a +5 dB de 2 a 16 kHz contra o bruto). Relate as medidas e diga que não foram ouvidas.

## 7. Ajuste por sintoma

Peça a quem aprova o sintoma com palavras. Cada um vira um número isolado e a mistura refaz em segundos.

| Ele diz | Mexa em |
|---|---|
| áspero, "s" estourado | baixe a presença (3 kHz) e a prateleira (10 kHz) em 1 dB; suba `deesser=i` para 0,5 |
| abafado, sem presença | suba a presença em 1 dB ou corte 1 dB a mais em 250 Hz |
| grave demais, boxy | corte 2 dB a mais em 250 Hz ou suba o `highpass` para 100 Hz |
| trilha alta | `--base-db` 2 dB mais baixo |
| trilha some, voz seca | `--base-db` 2 dB mais alto ou suavize o ducking (ratio 2, release 900) |
| trilha "respira" no ritmo da fala | release mais lento (900 a 1000) e razão menor |
| voz coberta no celular | corte mais a trilha em 800 Hz a 3 kHz ou troque a faixa |
| efeito alto demais | o fator 0,55 do ganho dos SFX no script, ou o `data-volume` na tag |

## 8. Captação com eco de sala 

O que resolveu depois de três versões reprovadas:

- Eco de sala não se resolve com compressão. Compressor mais pesado levanta a cauda do eco entre as palavras (medido: nível das pausas subiu). Use redução de ruído leve, corte em 300 Hz, expansor (`agate`) e compressor 2,5:1. Esse é o perfil `--perfil-voz eco` do script, aprovado de ouvido. Compare mais de uma variante lado a lado já na primeira rodada.
- Trilha: low-pass em 5 kHz por padrão (`--lowpass-trilha`), `--base-db -8,5` para ficar cerca de 14 dB abaixo da voz.
- Entregue o arquivo de voz isolado já na primeira variante, para a pessoa ouvir sem a trilha.
- `earshot` mede e critica, não substitui o ouvido de quem aprova.
- SFX reais CC0 (Openverse, `license=cc0`) trocaram os sintéticos; créditos no `CREDITS.md`. `--sfx-db -2` deixou o pico 7 dB abaixo da voz.

## 8b. Eco e chiado medidos antes de aplicar 

Antes de mexer, meça o nível das pausas e a cauda: se a cauda relativa ao pico fica perto de -12 dB, há eco audível.

- O `agate` só resolve o eco quando o limiar fica acima do nível da fala **antes** do ganho. Isso vira expansor e rebaixa a voz; foi o erro da primeira rodada. Ligue o gate depois de normalizar, com limiar 6 a 10 dB acima do piso de ruído.
- Melhor resultado veio do script `scripts/reduzir-eco-ruido.py` (subtração espectral de cauda + ruído, `uv run --with numpy --with scipy`). No take do estúdio: cauda de -12,5 para -20,6 dB relativa ao pico, piso de ruído 10 dB abaixo do original, e a voz mudou no máximo 1,6 dB por banda entre 200 Hz e 8 kHz.
- Ruído baixo e grave (pico em 220 Hz e 720 Hz) não é chiado: é zumbido de sala. O denoise ajuda pouco; o gate depois do ganho resolve mais.
- Depois da limpeza, refaça o EQ a partir da referência aprovada, conferindo banda por banda (só quadros de fala, acima do percentil 80 de energia), e não pelo gráfico.
- Sempre entregue duas forças de limpeza ("limpo" e "mais limpo") e diga o que cada uma mediu. Quem aprova escolhe ouvindo.
- **Se a limpeza espectral soar robotizada:** descarte a subtração espectral e use apenas filtros lineares: corte fino (`equalizer=f=<freq>:t=q:w=10..12:g=-8..-12`) nos zumbidos medidos + `agate` suave (`ratio=1.5..2:attack=8..10:release=200..250:range=0.35..0.5`). Confira antes/depois com `astats` (RMS, piso de ruído, pico, flat factor) e `showwavespic`.

## 9. Limites

- Não ouço: nunca diga "ficou bom". Diga o que foi medido e peça o julgamento.
- Música e SFX são gerados no Magnific ou vêm da biblioteca do `media-use` (ver `edicao-dinamica`). Confira a licença de uso comercial de toda trilha antes de publicar.
- Valores de EQ e de-esser são de guias gerais de mixagem de voz, não de Reels. Quase nenhum é norma.
