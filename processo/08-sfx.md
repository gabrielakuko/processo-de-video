# 8. SFX

SFX são os efeitos sonoros: clique, whoosh, impacto. São sugestão, e muito vídeo fica melhor sem.

1. Liste os momentos em que algo **acontece na tela**.
2. Monte uma prancha com 3 opções de som por momento (`prancha-sfx.py`).
3. A pessoa ouve e escolhe. Nenhuma é uma resposta válida.
4. Posicione pelo ataque do som, um quadro depois da imagem.
5. Meça e peça a escuta no vídeo inteiro.

| Som | Pico de partida |
|---|---|
| Clique | -20 a -16 dBFS |
| Whoosh e riser | -24 a -18 dBFS |
| Impacto | -18 a -16 dBFS |

- No geral, cerca de 7 dB abaixo do pico da voz.
- Som com nota musical fica no tom da trilha (`tom.py` estima o tom).
- 80 ms de silêncio antes de um impacto dão mais peso que volume.
- Mesma ação, mesmo som. Em série, alterne o lado de leve.
- Nada em cima de palavra importante.

**Skill:** [design-de-sfx](../skills/design-de-sfx/SKILL.md)

Próxima: [revisão e entrega](09-revisao-e-entrega.md)
