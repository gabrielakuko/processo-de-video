---
name: correcao-de-luz-antes-do-lut
description: "Faz correção de luz e cor de um quadro antes de aplicar qualquer
  LUT: mede a pele só em tons saturados, clareia os meios-tons, confere a faixa
  da pele e só então aplica o estilo. Use ao equalizar takes ou ajustar
  exposição e cor de vídeo antes de LUT."
---

## Objetivo
Corrigir a luz e a cor de um quadro antes de qualquer LUT, validando o resultado em imagem parada antes de mexer no vídeo.

## Procedimento
Antes de começar, leia a [etapa de cor](../../processo/03-cor.md).

Antes do passo 1, rode `scripts/analisar-take.py video` para saber o formato e a faixa de brilho do take (só lê o arquivo).

1. **Escolha um quadro parado representativo.** Use um quadro do trecho aprovado (por exemplo, a partir de 20 s), não o início nem um corte.
 - Por quê: o primeiro quadro pode ter transição ou luz de abertura que engana a medição.
2. **Meça antes de ajustar.** Registre a luz da pele (escala 0 a 100), o tom da pele e a luz da parede.
 - Marque pontos de pele (testa e bochecha) e de parede à mão, e use esses pontos só para esse quadro.
 - Meça a pele só em pixels de tom de pele saturados, com máscara de matiz e saturação. Uma máscara simples pega roupa bege, parede clara e fundo, e a média fica distorcida.
 - Antes de corrigir um take escuro ou claro, confira a causa. Se a roupa (por exemplo, preta) ou o cenário (por exemplo, parede vinho ou vidro claro) é o motivo, deixe esse take como está e registre o motivo. Corrigir a luz da cena inteira apagaria uma intenção do cenário.
 - Por quê: pontos automáticos mudam de quadro para quadro e geram números que não se repetem, e a cena pode ser escura ou colorida de propósito.
3. **Leia os números, mostre a folha.** Rode `scripts/medir-cor.py quadro.png painel.png --pele x,y,l,a --parede x,y,l,a --tom clara|media|escura`, e `--base original.png` nas versões corrigidas. Decida pelo JSON da saída (pele, waveform de luz, parade RGB, zonas, estouro e alertas) e confirme na folha de quadros, que é o critério final de pele e cor. O painel PNG vai para quem aprova.
 - Os scripts precisam de ffmpeg, numpy e Pillow.
 - Exceção: o mapa de proteção de cor (passo 8) e defeitos de imagem (borda, faixas, ruído) precisam ser olhados na imagem, porque não aparecem nesses números.
4. **Clareie só os meios-tons.** Aplique uma curva suave, por exemplo com ffmpeg `curves`, que sobe a faixa central e deixa pontos pretos e brancos puros como estão.
 - Por quê: subir o preto escurece o contraste e subir o branco estoura o detalhe.
 - Evite `colorbalance` com valores em expressão: ele falha com parâmetros mal formatados.
5. **Teste 2 ou 3 intensidades.** Gere versões leve, média e forte, e compare lado a lado com o original.
 - Por quê: a melhor intensidade só aparece na comparação.
6. **Confira os números e a saturação na folha.** A faixa da pele depende do tom da pessoa (clara 60 a 70, média 50 a 60, escura 30 a 50), e nada pode estourar, nem em um canal R, G ou B isolado. Meça também a área de preto fechado e não deixe ela subir.
 - Ajuste a saturação da pele olhando a folha de quadros, não só o número. Um valor dentro da faixa pode ficar estranho na imagem, e a comparação com a pele dos takes vizinhos, lado a lado, mostra o que destoa.
 - Essas faixas são referência prática, e a decisão final é do olho de quem aprova.
7. **Só depois aplique o LUT.** Teste a 50% sobre o quadro já corrigido, meça pele e preto de novo e use mistura mais fraca se pesar. Para o LUT escolhido, mostre 2 ou 3 variações de saturação ou contraste.
 - Por quê: a maioria dos LUTs escurece imagens já escuras e mistura rosto com fundo.
 - LUT, força e saturação são escolha de cada cliente. Não leve de um para outro sem testar e aprovar.
8. **Proteja uma cor de cena só quando as regras pedirem.** Cor de cena é qualquer cor que precisa continuar como está: luz colorida, parede, cenário, produto, uniforme ou marca.
 - Sem cor intencional na cena, corrija o quadro inteiro.
 - Com cor intencional, aplique primeiro no quadro inteiro e compare. Se quem aprova não vê a cor mudar, não proteja.
 - Se mudou, proteja por matiz (HSL) com a faixa medida neste take: `scripts/proteger-cor.py quadro.png "cadeia do ffmpeg" saida --pele x,y,l,a --manter x,y,l,a`. Repita `--pele` (rosto, pescoço, mãos) e `--manter` (todos os pontos da cor).
 - O script para se a cor tiver pouca saturação ou se misturar com a pele marcada. Aí fica a correção no quadro inteiro, ou máscara se quem aprova aceitar o risco de tremor.
 - Olhe sempre o mapa em `comparar.jpg`. Pontos marcados com 0% não garantem que o resto da pele ficou fora.
 - Nunca leve a faixa de matiz nem os valores de um cliente ou take para outro.
9. **Aplique no vídeo depois da aprovação.** Use `scripts/aplicar-visual.py --base correcao.hald.png --lut estilo.cube --forca 0.5 --sat 0.25 --hald visual.hald.png --video corte-sem-cor.mp4 --saida corte-visual.mp4`. Sem `--lut`, aplica só a correção. Sem `--video`, gera só a tabela para testar em quadro parado.
 - Parta sempre do corte sem cor, para ter um único encode. O script aceita Rec.709 em faixa completa ou limitada, não sobrescreve e confere quadros e áudio.
 - Depois confira um quadro contra a prévia, fundo escuro com zoom e quadros vizinhos nas bordas (cabelo, mãos).

## Limites
- Teste em imagem parada antes de qualquer vídeo. Não altere vídeos do projeto sem aprovação explícita.
- Aplique só a correção pedida pelo usuário. Takes que ele já aprovou não são tocados, nem reajustados junto com os demais.
- Não copie código de projetos externos; use apenas as ideias da ferramenta e registre a licença.
- Deixe claro que é um teste de um quadro e diga se a correção age no quadro inteiro ou protege algum tom.

## Como o resultado é apresentado
- Mostre o original e as versões em uma imagem comparativa, com o rótulo de cada versão.
- Registre no projeto, em uma linha, a escolha e o motivo, sem alterar o vídeo.
- Pergunte qual versão o usuário prefere e aguarde a escolha antes de aplicar o LUT.

## Como conferir
- Pele na faixa do tom da pessoa, sem estouro por canal, e com saturação e matiz parecidos com os dos takes vizinhos na folha.
- Take escuro ou claro por causa de roupa ou cenário foi mantido de propósito e o motivo está registrado.
- Antes de aplicar no vídeo: meça vários quadros ao longo do corte, veja ruído ou faixas no fundo escuro com zoom e confira a faixa de cor da saída com ffprobe.
- Preto fechado não aumentou em relação ao original.
- A parede não ficou mais clara do que o necessário.
- A versão final foi validada pelo olhar do usuário, não só pelos números.
