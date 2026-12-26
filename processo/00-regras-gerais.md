# 0. Regras gerais

Valem para todo vídeo, em qualquer ferramenta. Quase todas nasceram de erro nosso.

## Fala

1. A fala vira texto (`fala.txt`) antes de qualquer corte. A decisão de corte se faz lendo.
2. A legenda e o corte usam o que foi dito. Trecho duvidoso vai marcado com `[?]`, frase que está no roteiro e não foi gravada vai como `NÃO FOI DITO`.
3. Refine cada trecho a partir da primeira versão, sem ir cortando em cima do que já foi cortado.

## Tempo

| Medida | Valor de partida |
|---|---|
| Respiro antes da primeira palavra | 0,15 s |
| Respiro depois da última | 0,10 s |
| Espaço entre um corte e outro | 0,25 s |
| Pausa interna máxima | 0,35 s |
| Foto parada na tela | até 2,5 s |

- O ponto de corte sai da energia do som. O horário de palavra do Whisper erra.
- Uma linha do tempo só, contada em quadros (`linha.json` ou a sequência do Premiere). Legenda, b-roll, motion e SFX leem dela.
- Mantenha o fps do bruto do começo ao fim. 23,976 se escreve `24000/1001`.

## Imagem

Área segura do Instagram em 1080×1920, em pixels aproximados:

| Região | Motivo |
|---|---|
| Acima de y 210 | topo do aplicativo |
| Abaixo de y 1520 | nome, legenda do post e botões |
| x maior que 920, entre y 960 e 1520 | coluna de curtir e comentar |

- Rosto e texto nunca se cobrem.
- B-roll não se repete. Confira o primeiro e o último quadro de cada um.
- Frase de impacto vira texto na tela. Número, lista e processo viram desenho.
- Projeto em Full HD. Para máquina fraca, use proxy e prévia em 540p, sem diminuir o projeto.

## Som

- A voz final sai do original em 48 kHz, nunca da cópia de 16 kHz feita para transcrever.
- Trilha e SFX só entram com ok de quem aprova.
- O agente mede o som e não ouve. O relatório diz isso e lista os pontos para a pessoa escutar.

## Arquivo

- Nunca sobrescreva o bruto. Cada versão ganha a sua pasta (`trabalho/v01`, `v02`).
- Nada importante em pasta temporária.
- Antes de apagar um original, confirme que existe uma segunda cópia que abre.
- MP4 primeiro. ProRes só quando pedirem.

## Trabalho com agente

- Uma fase por sessão. No fim, grave em `ESTADO.md` o que foi aprovado, os comandos que funcionaram e o que falta.
- Uma tarefa pesada por vez. Num Mac de 8 GB, transcrição e render juntos travam.
- Uma folha de imagens por conferência, em vez de dezenas de quadros soltos.
- Teste de 5 a 8 segundos antes de renderizar o vídeo inteiro.
- O agente não publica, não agenda e não manda mensagem sem autorização escrita.
