# 6. Motion

**Entra:** corte travado e tabela de beats. **Sai:** animações que mostram o que a fala diz.

O [HyperFrames](https://github.com/heygen-com/hyperframes) monta o vídeo em HTML e renderiza quadro a quadro.

## Princípios

- O objeto muda de estado na palavra falada. Escolher vira uma opção sendo marcada. Comparar vira duas coisas lado a lado.
- Um protagonista por beat.
- Texto e número são HTML, nunca parte de imagem gerada.
- Alterne pessoa em quadro cheio, tela dividida, cartão e tela cheia conforme a fala.

## Tela dividida

- Ilustração em cima, pessoa embaixo, legenda na divisa.
- Bloco de pelo menos 5 s, com dois takes.
- Entrada e saída de 0,5 s com `power2.inOut`.
- O painel de cima nunca fica vazio.

## Passo a passo

1. Faça um teste de 5 a 8 s e aprove o estilo.
2. Monte uma cena por composição.
3. Rode `npx hyperframes check` e corrija os erros.
4. Rode `npx hyperframes snapshot --at 1.2,3.4` nos momentos de troca e olhe os quadros.
5. Mostre com `npx hyperframes preview`.
6. Renderize só depois do ok:

   ```bash
   npx hyperframes render --quality delivery --fps 24000/1001
   ```

Sem `--fps`, o render sai a 30 e um master de 23,976 fica com quadros repetidos. Em máquina de 8 GB, use um worker.

Para mudar a resolução, troque a configuração do projeto. Não monte de novo em outra ferramenta.

**Skills:** [edicao-dinamica](../skills/edicao-dinamica/SKILL.md), [tela-dividida](../skills/tela-dividida/SKILL.md), [paineis-ilustrados](../skills/paineis-ilustrados/SKILL.md), [gcs-sincronizados](../skills/gcs-sincronizados/SKILL.md), hyperframes (externa)

Erros já vistos: [armadilhas](../skills/edicao-dinamica/references/armadilhas.md)

Próxima: [legenda](07-legenda.md)
