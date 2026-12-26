# Skills

Cada pasta tem um `SKILL.md`, no formato que o Claude Code e outros agentes leem. A tabela por etapa está no [README principal](../README.md#etapa-ferramenta-e-skill).

| Skill | O que faz | Tem script |
|---|---|---|
| [analise-de-referencia](analise-de-referencia/SKILL.md) | mede o estilo de um vídeo de referência | — |
| [capa-de-reel](capa-de-reel/SKILL.md) | capa e legenda do post | ✓ |
| [concatenacao-de-clipes](concatenacao-de-clipes/SKILL.md) | junta clipes sem perder quadro | — |
| [correcao-de-luz-antes-do-lut](correcao-de-luz-antes-do-lut/SKILL.md) | luz e pele antes do visual | ✓ |
| [corte-de-silencio](corte-de-silencio/SKILL.md) | tira pausas e erros de fala | — |
| [decupagem-video](decupagem-video/SKILL.md) | mede cortes, ritmo e fala de um vídeo pronto | ✓ |
| [design-de-sfx](design-de-sfx/SKILL.md) | escolhe e posiciona efeitos sonoros | — |
| [ducking-de-trilha-no-premiere](ducking-de-trilha-no-premiere/SKILL.md) | abaixa a trilha sob a fala | — |
| [earshot-audio](earshot-audio/SKILL.md) | mede som com o Earshot | — |
| [edicao-de-audio](edicao-de-audio/SKILL.md) | trata voz e mistura com trilha e SFX | ✓ |
| [edicao-dinamica](edicao-dinamica/SKILL.md) | do bruto de fala ao vídeo com motion | ✓ |
| [engenharia-reversa-reels](engenharia-reversa-reels/SKILL.md) | ficha de um Reel a partir do link | ✓ |
| [estabilizacao-de-b-roll](estabilizacao-de-b-roll/SKILL.md) | tira tremida | — |
| [exportacao-de-previas-pelo-premiere](exportacao-de-previas-pelo-premiere/SKILL.md) | prévia em MP4 direto da sequência | — |
| [gcs-sincronizados](gcs-sincronizados/SKILL.md) | gráficos no tempo da locução | — |
| [insercao-de-b-roll](insercao-de-b-roll/SKILL.md) | b-roll no quadro exato | — |
| [legendas-dinamicas](legendas-dinamicas/SKILL.md) | legenda com destaque em cor | — |
| [organizacao-e-log](organizacao-e-log/SKILL.md) | pastas, inventário e registro | — |
| [paineis-ilustrados](paineis-ilustrados/SKILL.md) | desenho para número, lista e comparação | — |
| [pesquisa-de-trilhas](pesquisa-de-trilhas/SKILL.md) | busca e compara músicas | — |
| [revisao-de-cortes-no-premiere](revisao-de-cortes-no-premiere/SKILL.md) | confere cada corte | — |
| [primeira-vez](primeira-vez/SKILL.md) | guia quem nunca usou, da instalação ao primeiro corte | ✓ |
| [sequencias-de-broadcast](sequencias-de-broadcast/SKILL.md) | sequência e volume para TV | — |
| [tela-dividida](tela-dividida/SKILL.md) | pessoa embaixo, imagem em cima | — |
| [tempo-de-locucao](tempo-de-locucao/SKILL.md) | estima a duração do roteiro | ✓ |
| [versoes-de-um-mesmo-video](versoes-de-um-mesmo-video/SKILL.md) | variação com planos novos | — |

## Avisos

- `corte-de-silencio` cita comandos do kit de um curso, que não está aqui. A própria skill indica o substituto.
- `engenharia-reversa-reels` usa a API da Meta só na consulta de perfil. Ela pede um token seu, guardado fora do projeto.
- `capa-de-reel` recorta a pessoa com um script em Swift, que só roda no Mac.
- Os valores são pontos de partida medidos nos nossos vídeos. Confira no seu material.
