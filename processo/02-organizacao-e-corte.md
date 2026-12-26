# 2. Organização e corte

**Entra:** o bruto. **Sai:** fala limpa, na ordem certa, com o texto aprovado.

## Pastas

```
projeto/
  brutos/        nunca é alterado
  referencias/
  trabalho/v01/  uma pasta por versão
  ver/           prévias e folhas de conferência
  prontos/
  PROJETO.md     decisões, pendências e próximo passo
```

## Passo a passo

1. **Confira o arquivo** com `ffprobe`: tamanho, fps, rotação, áudio. Olhe um quadro. Vídeo gravado em pé pode chegar deitado, e `transpose=1` resolve.
2. **Transcreva** com `npx hyperframes transcribe bruto.mp4 --language pt --model medium`. O modelo padrão `small.en` traduz a fala para inglês.
3. **Planeje sem cortar.** Liste frase por frase, com tempo, fala literal, motivo do corte e dúvida.
4. **A pessoa escolhe os takes repetidos.** O agente lista as opções e não decide sozinho.
5. **Aprove o texto.** Leia a fala final inteira contra o roteiro.
6. **Corte pelo som.** `cortar_pausas.py` mede o silêncio, monta os trechos e grava o master.
7. **Transcreva de novo o que foi cortado** e compare com o texto aprovado. É assim que se acha palavra comida.
8. **Confira cada emenda:** 40 ms antes e depois. Nível perto do da voz indica palavra cortada.
9. **Trave o corte** antes de começar o motion. Mudar depois desloca legenda, animação e som.

Um zoom leve entre dois trechos do mesmo plano disfarça o corte.

## No Premiere

O agente marca, apara e reordena pelo [MCP](../premiere-mcp/README.md). Para vídeo já montado, `revisao-de-cortes-no-premiere` confere quadro a quadro.

**Skills:** [organizacao-e-log](../skills/organizacao-e-log/SKILL.md), [corte-de-silencio](../skills/corte-de-silencio/SKILL.md), [edicao-dinamica](../skills/edicao-dinamica/SKILL.md) (seção "Preparo do bruto"), [concatenacao-de-clipes](../skills/concatenacao-de-clipes/SKILL.md), [revisao-de-cortes-no-premiere](../skills/revisao-de-cortes-no-premiere/SKILL.md)

**Scripts:** `conferir-decupagem.py`, `montar.py`, `checar-emendas.py`

Próxima: [cor](03-cor.md)
