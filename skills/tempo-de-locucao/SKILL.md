---
name: tempo-de-locucao
description: >
  Calcula a prévia de duração da fala de qualquer roteiro em português (Reel,
  vídeo, locução, anúncio em áudio, ROTEIRO.md do get-brolls) e confere se a
  fala cabe no tempo alocado. Um script conta as palavras ditas e estima o
  tempo em 120, 145 e 170 palavras por minuto. Use sempre que escrever,
  revisar ou adaptar um roteiro com fala, mesmo sem blocos cronometrados, e
  mostre a prévia de duração junto com o roteiro. Use também quando alguém
  pedir para "conferir o tempo do roteiro", "ver se a fala cabe" ou "calcular
  tempo de locução", ou disser que um roteiro "ficou curto" ou "ficou longo".
  Vale para qualquer marca.
---

# Tempo de locução

Um roteiro que lê bem no papel pode ter bloco com fala sobrando (silêncio morto) ou faltando tempo (fala atropelada). Esse problema só aparece no set, depois que a gravação já custou. Essa skill mostra isso antes.

Baseada na calculadora da Dumela (https://dumela.tv/tools/tempo-de-locucao/), com a mesma calibração e os mesmos indicadores.

## Regra de uso

- Ao escrever ou revisar um roteiro com fala, rodar o script e colar a prévia de duração no fim da resposta. Sem tempo alocado, a prévia mostra o total nos três ritmos.
- Nunca contar palavra de cabeça. A contagem é do script.
- Com blocos cronometrados, rodar depois de cada bloco e não só no final. Corrigir bloco "Estourado" ou "Sobra tempo" antes de seguir para o próximo.
- No fechamento, olhar o total: palavras faladas, faixa estimada e tempo alocado.

## Como rodar

```sh
python3 ~/.claude/skills/tempo-de-locucao/scripts/tempo.py CAMINHO/ROTEIRO.md
python3 ~/.claude/skills/tempo-de-locucao/scripts/tempo.py - --alvo 45 <<'EOF'
texto do roteiro
EOF
```

Opções: `--alvo SEGUNDOS` compara o total com uma duração alvo, `--tudo` conta todo texto solto como fala, `--json` devolve os números para outra ferramenta. O script usa só a biblioteca padrão do Python 3.9 ou mais novo.

## O que o script reconhece como fala

- Blocos de citação sob um cabeçalho de fala, como `> ### 🎙️ FALA` ou `> ### 🎙️ LOCUÇÃO (VO)`.
- Linhas que começam com `Fala:`, `Locução:`, `VO:`, `Narração:` ou `Narrador:`.
- Sem nenhuma marcação de fala no arquivo, todo texto solto conta como fala. Isso cobre texto corrido e o `ROTEIRO.md` do get-brolls.

Nunca entram na conta: cabeçalhos, diretivas sozinhas na linha (`[A-ROLL]`, `[SFX: ...]`), linhas `Visual:`, `Cena:`, `Texto em tela:`, `SFX:`, `Música:` e comentários HTML. Marcações editoriais dentro da fala (`(Pausa)`, `[Respira]`, `(Off)`, `[risos]`) saem da contagem de palavras, e as pausas explícitas aparecem no diagnóstico.

Os blocos de tempo vêm de cabeçalhos como `### HOOK [0–4s]` ou de linhas que começam com `[4–15s]`. O script também lê `duracao_alvo_s` do frontmatter do `ROTEIRO.md`.

## Ritmos de referência

| Ritmo | Palavras por minuto | Palavras por segundo |
|---|---|---|
| Lento, pausado | 120 | cerca de 2,0 |
| Normal | 145 | cerca de 2,4 |
| Rápido, dinâmico | 170 | cerca de 2,8 |

`segundos = palavras ÷ palavras por minuto × 60`

A faixa realista vai do ritmo rápido (mínimo) ao lento (máximo). Para conferência rápida sem rodar o script: 10 palavras levam de 3,5 s a 5 s, e um bloco de 10 s comporta de 20 a 25 palavras com folga.

## Classificação por bloco

O script compara a faixa estimada com o tempo alocado (`fim − início`).

- Estourado: mesmo no ritmo rápido a fala não cabe. É o erro mais grave, porque o narrador atropela ou o bloco passa do corte planejado. Cortar palavras até chegar perto de `alocado × 2,4` (ritmo normal), ou aumentar o bloco.
- Sobra tempo: mesmo no ritmo lento a fala termina com folga de 15% ou mais. O roteiro está fino ou o bloco deveria ser mais curto.
- Compatível: a faixa cobre o tempo do bloco, sem sobra nem estouro.
- Sem locução: bloco sem fala. Vale quando é visual de propósito, mas confirmar.

Se o roteiro todo sobra tempo com os blocos individualmente corretos, o conjunto está fino demais. Isso indica falta de arco narrativo e não só de palavras.

## Diagnóstico

O script também informa caracteres, palavras longas (8 ou mais letras), números, siglas, frases, média de palavras por frase e pausas explícitas. Número e sigla pedem leitura mais lenta, então o tempo real tende ao lado lento da faixa. Esses indicadores não mudam a estimativa principal.

## Com o get-brolls

O `roteiro check` do get-brolls usa cerca de 2,5 palavras por segundo e só avisa quando a soma das cenas passa de `duracao_alvo_s`. Para decidir se a fala cabe, usar a faixa desta skill e preencher `duracao_alvo_s` no frontmatter do `ROTEIRO.md`. O script lê esse campo sozinho.

## Limite do método

É estimativa por contagem de palavras, não medição. Sotaque, pausa dramática e ritmo de edição mudam o resultado real. A prévia pega o problema óbvio antes da gravação, mas não substitui ler o roteiro em voz alta com cronômetro antes de fechá-lo como definitivo.
