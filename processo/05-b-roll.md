# 5. B-roll

B-roll é a imagem de apoio que entra por cima da fala.

**Entra:** tabela de beats. **Sai:** clipes aprovados, com origem anotada, no quadro certo.

1. **Use o material próprio primeiro.** Depois, banco de imagens e busca com `get-brolls`, que mostra uma prévia e registra a origem.
2. **Anote fonte e licença** de cada clipe. Sem origem, não entra.
3. **Converta tempo em quadro:** `f = round(t * 24000/1001)`.
4. **Corte no quadro exato.** No ffmpeg, `enable='between(n,entrada,saida-1)'`.
5. **Confira o primeiro e o último quadro.** É onde aparece câmera ajeitando, piscada ou sobra do plano anterior.
6. **Estabilize só o que treme**, com um take de teste antes.

Partida leve do vid.stab, em duas passadas:

```
vidstabdetect=shakiness=5:accuracy=15
vidstabtransform=smoothing=10:maxshift=38:maxangle=0:optzoom=0:zoom=3
```

- O áudio de quem fala continua por baixo. O som do b-roll entra mudo, salvo quando importa.
- Clipe curto: encurte o trecho ou mude o visual. Não repita em loop.

**Skills:** [insercao-de-b-roll](../skills/insercao-de-b-roll/SKILL.md), [estabilizacao-de-b-roll](../skills/estabilizacao-de-b-roll/SKILL.md), [get-brolls](https://github.com/engenheirodevideo/get-brolls) (externa, MIT)

Próxima: [motion](06-motion.md)
