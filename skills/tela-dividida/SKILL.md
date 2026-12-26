---
name: tela-dividida
description: Molde replicável de tela dividida com apresentador (talking head)
  e b-roll no HyperFrames, em 16:9 ou 9:16, para qualquer cliente. Define o
  bloco por fala, a entrada e saída do painel, a posição da legenda e o recorte
  por pessoa, com checagem de quadros antes de renderizar. Use em edições com
  layout dividido, em horizontal ou vertical.
---

## Objetivo
Criar blocos de tela dividida em que o apresentador fica de um lado e o b-roll do outro, com o rosto livre de legenda e de sobreposição. O molde não tem nada de um cliente específico: tudo que muda entre projetos entra como parâmetro.

## Parâmetros (defina antes de montar)

| Parâmetro | Exemplo | Origem |
|---|---|---|
| Proporção | 16:9 (1920x1080) ou 9:16 (1080x1920) | pedido |
| Cor da emenda e da legenda | token de acento do cliente | DESIGN.md ou tokens do cliente |
| Lista de falas | início e fim de cada fala | transcrição |
| Centro de cada pessoa | fração da largura (0 a 1) | um quadro por take |
| Takes de b-roll por bloco | 2 | material liberado |

## Procedimento

1. **Um bloco por fala, de uns 5 s, com 2 takes de b-roll.** Um take só é rápido demais e parece arrastado. Dois takes de 2,5 a 3 s deixam a cena legível.

2. **Posição por proporção.**
   - Horizontal: o b-roll ocupa o painel da direita e o apresentador desloca para a esquerda (x de 0 até cerca de -460 px), centralizado no espaço que sobrou.
   - Vertical: o b-roll ocupa o painel de cima (cerca de 820 px de altura) e o apresentador desce (y de 0 até cerca de 800 px).

3. **Entrada e saída de 0,5 s com `power2.inOut`.** O painel entra e sai deslocando o apresentador, sem corte seco.

4. **Painel ocioso com opacidade 0.** Fora do tempo do bloco, o painel e a borda ficam com `opacity:0` (`tl.set`). Sem isso aparece uma linha da cor da emenda na tela quando não há divisão.

5. **Legenda na emenda enquanto o painel está aberto.** Na tela dividida, a legenda sobe para a linha da emenda (classe própria, por exemplo `.cap.seam`) para não cobrir o rosto. Mova a posição com `tl.set` nos instantes de entrada e saída (início do bloco +0,25 s e fim -0,25 s), e acompanhe o painel durante as transições.

6. **Recorte vertical por pessoa.** Para 9:16, estabilize antes (veja a skill de estabilização) e só depois recorte com `crop=1080:{h}:{x}`, com `x = clamp(fx*largura - 540)` e `fx` o centro da pessoa naquele take. Use `crop` com 1080 fixo, nunca `crop={w}:{h}`, que ignora o centro.

7. **Confira quadros antes de renderizar.** Gere uma folha com alguns quadros antes e depois de cada transição de cada bloco e verifique rosto livre de legenda, painel sem linha solta e pessoa centralizada na sua metade. Em 9:16, teste um quadro de cada take antes do render completo, porque cada render leva uns 12 min.

8. **Só então renderize** e confira o sincronismo por trechos transcritos do render.

## Restrições

- Não publique, agende, envie mensagens externas nem apague arquivos de clientes sem liberação explícita do usuário por escrito no chat.
- Não misture dados de clientes entre projetos.
- Se uma ferramenta de edição estiver indisponível, informe o usuário e aguarde a correção, sem repetir tentativas em loop.

## Entrega esperada

- Blocos de tela dividida com rosto livre de legenda em toda a transição.
- Nenhuma linha de painel visível fora dos blocos.
- Folha de quadros conferida antes do render.
- Resumo curto ao usuário indicando o que foi conferido por quadro e o que não foi (movimento e áudio não são checados só por quadros).
