# Ferramentas comuns de vídeo

Nasceram num Reel que passou por 29 versões. Servem para qualquer vídeo com fala, não só reel falado.
Tudo roda com Python 3 (`pip install numpy pillow fonttools`) e ffmpeg no PATH.
Regras por trás delas: [regras gerais](../../processo/00-regras-gerais.md).

## Ordem de uso num projeto

```
fala.txt + brutos
   │
   ▼
linha.json ──► conferir-decupagem.py ──► (corrige cortes)
   │
   ├──► montar.py (prévia 540) ──► checar-emendas.py
   │
   ├──► legenda-ritmo.py ──► legenda.ass (entra na linha.json)
   ├──► prancha-sfx.py ──► quem aprova escolhe ──► "sfx" na linha.json
   │
   ▼
montar.py --final  (MP4; --master só se pedirem)
```

## Ferramentas

| Arquivo | O que faz |
|---|---|
| `linha.py` | Módulo: lê a `linha.json` (a linha do tempo do vídeo, em quadros), converte segundos↔quadros, 2002 amostras por quadro a 48 kHz |
| `conferir-decupagem.py linha.json` | Acha corte em cima da fala, respiro curto, ar morto, pausa longa, frase de bastidor, hesitação, repetição de take. Usa a energia do áudio (a hora das palavras do whisper erra). Sai com código 1 se tiver erro grave |
| `montar.py linha.json` | Monta quadro a quadro: a-roll com cor (renderizado uma vez, em cache), camadas (b-roll, motion com alfa), legenda, SFX, fade. Voz cortada em amostra exata; recusa voz abaixo de 48 kHz. Prévia 540 dos proxies por padrão, `--final` do original, `--de/--ate` para um trecho |
| `checar-emendas.py video.mp4` | Confere cada corte: piscada, quadro repetido, corte colado, pulo de take |
| `legenda-ritmo.py` | Legenda pelo ritmo da fala, no estilo do kit (ASS). Quebra nas pausas, destaque com cor, nomes sem quebra, evita trechos com texto de motion |
| `kit-marca.py` | `instancia` (fonte variável → peso fixo), `validar` (kit completo, contraste, área segura) e `amostra` (folha do kit em PNG) |
| `sfx.py` + `sfx-catalogo.json` (copie do `.exemplo.json`) | Catálogo de SFX aprovados e proibidos, e o mixer de eventos. **SFX é sugestão, não regra** |
| `prancha-sfx.py momentos.json --voz --video` | Para cada momento, um vídeo curto com 3 opções de som em sequência e rótulo na tela. Recusa som proibido. `--lista` mostra o catálogo |

Medição e apoio:

| Arquivo | O que faz |
|---|---|
| `medir-voz.py` | Diagnóstico da locução em números: nível, ruído, zumbido, faixas, sibilância, eco |
| `medir-cauda.py` | Compara ruído nas pausas, eco e atraso entre versões |
| `tratar-voz.py` | Gera versões da locução no mesmo volume, para comparar de ouvido |
| `tom.py` | Estima a tonalidade de música ou SFX |
| `folha-luts.py` | Testa todos os LUTs de uma pasta num quadro parado e monta folhas |
| `zona-segura.py` | Desenha a área que o Instagram cobre sobre quadros do vídeo |

## linha.json (resumo)

Formato completo no topo de `linha.py`. Mínimo:

```json
{
  "fps": "24000/1001", "tamanho": [1080, 1920],
  "fontes": {"C011": {"video": "...mov", "proxy": "...mp4", "palavras": "...json"}},
  "aroll": [{"fonte": "C011", "de": 12.30, "ate": 15.62}],
  "camadas": [{"arquivo": "broll/b01.mp4", "em": 10.0, "dur": 2.5, "de": 0.0, "tipo": "broll"}],
  "cor": {"luts": ["../kits/cliente/cor/lut.hald.png"]},
  "legenda": "legenda.ass", "pasta_fontes": "fontes",
  "sfx": [{"som": "shutter", "t": 10.26}],
  "fade_saida": 2.0
}
```

## Kits de marca

`kits/<cliente>/` guarda só arquivos leves: `marca.json`, logos PNG, LUTs hald PNG, quadros de referência. As fontes ficam na pasta do projeto ou do cliente (`kit-marca.py instancia` gera o peso fixo quando precisar).

## Limites conhecidos

- `montar.py`: cor em camada (`"cor": true`) ainda não aplica; a camada precisa vir corrigida.
- `conferir-decupagem.py` não pega um fim de pedaço que caiu dentro de uma pausa (é inofensivo).
