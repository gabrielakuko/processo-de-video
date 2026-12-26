---
name: paineis-ilustrados
description: Cria cenas ilustradas para painéis de vídeo de palestra quando a
  fala traz número, fórmula, comparação, contagem, prazo ou gatilho, no lugar de
  texto sobre fundo sólido. Use ao montar, revisar ou renderizar painéis de
  cortes com zona segura de Reels.
---

## Quando usar
Use para painéis de vídeo de palestra (HyperFrames ou equivalente) em que a fala contém número, fórmula, comparação, contagem, prazo ou gatilho.

## Procedimento
1. Leia o roteiro e a legenda do corte. Liste cada painel e o trecho da fala que ele acompanha.
2. Classifique cada painel pelo tipo de fala:
   - Prazo ou contagem regressiva: timer animado.
   - Aviso de escassez: card de interface imitando o aviso.
   - Preço ou comparação: etiqueta de preço e calendário ou barras que mudam no momento da fala.
   - Fórmula: cartões de entrada, sinal de operação e resultado que entram em sequência.
   - Contagem de clientes: ícones que entram um a um, com total crescente.
   - Gatilho antigo substituído: texto riscado e novo elemento que entra no lugar.
   Razão: a cena precisa acontecer junto da fala, senão vira legenda decorativa.
3. Monte cada cena com elementos que se movem na linha do tempo do painel. Use tempos de entrada e saída fixos, vindos do padrão de motion da marca.
   Razão: movimento inconsistente entre painéis gera rejeição.
4. Não use texto sobre fundo sólido repetindo a legenda. Razão: vira legenda duplicada e já foi rejeitado em aprovação.
5. Mantenha os elementos dentro da zona segura do Reels: evite as bordas laterais, o topo onde a interface cobre e a faixa inferior. Razão: a interface do app cobre essas áreas.
6. Rode o `check` do projeto e corrija todos os erros. Anote os avisos de zona segura. Razão: o check aponta elementos fora da área útil.
7. Gere 3 a 6 snapshots nos tempos de cada painel e confira se cada cena está visível e legível.
8. Gere a versão em uma pasta nova, como `vN-ilustrado`. Não sobrescreva a versão anterior. Razão: a versão aprovada precisa continuar disponível para comparação.
9. Não renderize o MP4 sem aprovação de beats do cliente.
10. Não altere a ordem ou o texto da fala. Não mixe áudio nem trilha, salvo pedido explícito.

## Render (somente após aprovação)
1. Desanexe o processo do terminal com `setsid` dentro de `nohup`, com saída para o log, por exemplo: `nohup perl -MPOSIX -e 'setsid; exec @ARGV' python3 -I <script> <corte> <versão> > <log> 2>&1 &`. Razão: sem `setsid`, o render cai quando o processo pai termina em segundo plano.
2. Aponte `TMPDIR` para o disco externo do projeto, por exemplo `TMPDIR=<disco-externo>/tmp-render`. Razão: o disco interno costuma ter pouco espaço livre e o render estoura nele.
3. Espere o término com laço `until`, não com `sleep` longo: `until grep -qE 'LUFS|Render failed|Traceback' <log>; do sleep 5; done`. Razão: uma espera longa fixa é bloqueada pela ferramenta e não reage ao fim real do render.
4. Ao terminar, leia o log filtrando o progresso (`grep -vE 'hf-progress|Capturing frame'`) e confirme LUFS, duração e existência do MP4. Razão: o log tem muito ruído de progresso que esconde erros.
5. Não apague a pasta temporária sem pedido. Razão: ela pode ser reaproveitada em renders seguintes.

## Ajustes comuns
- Se a pessoa ou um elemento encostar na faixa inferior ou no topo, suba ou reduza o conteúdo e reposicione. Razão: a interface do app cobre essas bordas.
- Se o texto do painel ficar pequeno, aumente a fonte antes de aumentar o elemento. Razão: legibilidade no celular depende do tamanho do texto.
- Deixe cerca de 1 s de quadro parado depois da última palavra, para a animação de saída concluir antes do corte. Razão: sem essa folga o corte pega a animação ainda em andamento.

## Verificação
- `check` sem erros.
- Snapshots de cada painel mostram a cena no instante da fala.
- Snapshots dos últimos 2 a 3 s mostram a animação de saída concluída e o quadro parado.
- Nenhum elemento fora da zona segura, ou os avisos restantes estão listados e explicados.
- Versão anterior preservada.
- Relatar o que não foi feito: render, áudio e gancho, se mantidos.

## Entrega
Informe o caminho da versão, o número de erros e avisos do check, os painéis trocados e os pontos ainda em texto. Pergunte se deve renderizar um rascunho ou transformar os padrões em blocos reutilizáveis.
