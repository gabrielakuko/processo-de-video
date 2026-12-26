# 3. Cor

**Entra:** corte travado. **Sai:** planos parecidos entre si, com pele natural.

## Ordem

1. **Triagem** com `ffprobe`: 8 ou 10 bits, log, HDR.
2. **HDR primeiro.** Se `color_transfer` for `arib-std-b67` ou `smpte2084`, converta para SDR (`zscale` e `tonemap`) antes de mexer em qualquer coisa.
3. **Medidores** (waveform e vectorscope).
4. **Ruído**, só se aparecer.
5. **Luz**, pelos meios-tons.
6. **Balanço de branco e pele.**
7. **Igualar os planos.**
8. **LUT**, entre 30 e 70%.
9. **Acabamento.** Legenda e motion entram depois da cor.

LUT é um arquivo de visual pronto. Em cima de imagem mal corrigida, ele piora o defeito.

## Pele

| Tom | Brilho de partida (0 a 100) |
|---|---|
| Claro | 60 a 70 |
| Médio | 50 a 60 |
| Escuro | 30 a 50 |

No vectorscope, a linha da pele fica perto de 123°. São pontos de partida: a luz da cena manda.

## Como aprovar

- Teste num quadro parado e mostre 2 ou 3 opções lado a lado.
- Vermelho demais na pele: mexa no HSL do laranja antes do balanço de branco.
- Com LUT em `haldclut`, use `format=rgb48le` para não criar faixas.
- Aplique tudo numa codificação só. Cada nova gravação perde qualidade.

**Skill:** [correcao-de-luz-antes-do-lut](../skills/correcao-de-luz-antes-do-lut/SKILL.md), com `medir-cor.py`, `proteger-cor.py`, `analisar-take.py` e `aplicar-visual.py`

**Script:** `folha-luts.py` testa uma pasta de LUTs no mesmo quadro

Próxima: [voz e trilha](04-voz-e-trilha.md)
