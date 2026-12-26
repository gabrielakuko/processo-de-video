# 4. Voz e trilha

**Entra:** voz original em 48 kHz. **Sai:** voz tratada, trilha abaixo dela e faixas separadas (voz, trilha, SFX, mix).

## Voz, nesta ordem

1. Medir nível, ruído, eco e sibilância.
2. Filtro de graves em 80 Hz.
3. Corte leve em 250 e 500 Hz (abafado e caixa).
4. Compressor 3:1.
5. De-esser, que segura o "s".
6. Presença perto de 3 kHz e ar perto de 10 kHz.
7. Normalizar em torno de -16 LUFS.

LUFS é a medida de volume percebido. Redução de ruído forte deixa a voz metálica, então comece por filtros simples e compare de ouvido.

## Trilha

| Item | Partida |
|---|---|
| Distância da voz | 12 a 14 dB abaixo |
| Vários falantes, depoimentos | perto de 18 LU abaixo |
| Ducking | 3:1, ataque 40 ms, retorno 700 ms, adiantado 120 ms |
| Mix final para rede social | -16 a -14 LUFS |
| Pico máximo | -1,5 dBTP |

Ducking é a trilha abaixar sozinha quando alguém fala. Meça a voz antes de escolher o volume da música.

## Escolha da música

- Pergunte primeiro se a marca tem trilha.
- Mostre 3 trechos de 10 s, de estilos diferentes, já com a voz por cima.
- Anote fonte e licença no `CREDITS.md` do projeto. No Openverse, filtre `cc0,by`.

## Depois

Mostre as medidas, avise que são medidas e peça a escuta. A skill `edicao-de-audio` tem uma tabela de ajuste por queixa ("abafado", "trilha alta", "eco").

**Skills:** [edicao-de-audio](../skills/edicao-de-audio/SKILL.md), [earshot-audio](../skills/earshot-audio/SKILL.md), [pesquisa-de-trilhas](../skills/pesquisa-de-trilhas/SKILL.md), [ducking-de-trilha-no-premiere](../skills/ducking-de-trilha-no-premiere/SKILL.md)

**Scripts:** `medir-voz.py`, `tratar-voz.py`, `medir-cauda.py`

Próxima: [b-roll](05-b-roll.md)
