---
name: insercao-de-b-roll
description: Insere b-roll sobre o a-roll com cortes exatos no quadro,
  convertendo tempos em quadros, sem pulos, sem repetir takes e com verificação
  quadro a quadro. Use ao montar ou revisar cortes de b-roll, sobreposições,
  mapas, motions e exportações de vídeo.
---

## Objetivo
Inserir b-roll sobre o a-roll sem vazar quadros do a-roll, com entrada e saída exatas e verificadas.

## Procedimento
1. Use a transcrição final da voz como fonte de tempo. Se o a-roll mudou, transcreva de novo antes de mapear qualquer palavra, porque tempos de versão antiga deslocam as palavras em relação à fala.
2. Antes de ler o JSON de palavras, imprima as chaves (podem ser inicio/start, i/f, texto/palavra/text). Não assuma nomes de campos.
3. Converta cada ponto de corte em quadro: f = round(t * 24000 / 1001). Guarde entrada e saída como inteiros. Faça toda a aritmética de duração em quadros. Para decimais no shell, use python3 -c.
4. Antes de rodar, confirme com ls que todos os arquivos de entrada existem. Coloque caminhos com espaço entre aspas.
5. Para cada b-roll, registre (quadro de entrada, quadro de saída, arquivo, quadro inicial dentro do arquivo). Extraia o trecho por quadro com trim=start_frame=N:end_frame=M, setpts=PTS-STARTPTS e fps 24000/1001.
6. Sobreponha com enable='between(n,entrada,saida-1)' (saída exclusiva). Defina essa convenção uma vez e use em todo o projeto.
7. Mantenha um registro de uso dos b-rolls. Não repita o mesmo take no projeto, salvo pedido explícito.
8. Exporte com -fps_mode passthrough. O -vsync está obsoleto. Mantenha a taxa 24000/1001 e a mesma contagem de quadros do a-roll.
9. Em transições entre b-rolls, use crossfade e confira quantos quadros do a-roll aparecem nos extremos. Some os quadros de transição ao total.
10. Em scripts, escreva o arquivo com heredoc entre aspas simples (<<'EOF') para não expandir $ nem barras invertidas.

## Pegadinhas
- Tempo em segundos no filtro arredonda para um quadro diferente e gera pulo de 1 quadro. Use sempre quadros.
- O python do sistema pode não ter Pillow ou numpy. Rode com uv run --with pillow --with numpy python -I arquivo.py, passando caminhos como argumento.
- Fotos HEIC precisam de pillow-heif. Fotos com rotação EXIF precisam de ImageOps.exif_transpose antes de medir ou usar.
- Não sobrescreva entregas existentes. Use cp -n ou verifique antes que o destino não existe.
- Ao mexer em fotos de pessoas, confirme a identidade antes (ver a regra de identidade abaixo).

## Critério de identidade
Só use foto ou vídeo de uma pessoa específica quando a identidade estiver confirmada pelo usuário ou claramente verificada. Classifique cada candidato como seguro, provável ou incerto e informe a classificação. Se houver dúvida, peça confirmação e não use o take.

## Verificação (obrigatória antes de entregar)
- Contagem: ffprobe -count_frames -select_streams v -show_entries stream=nb_read_frames deve bater com o total esperado.
- Para cada b-roll, extraia os 10 primeiros e 10 últimos quadros, mais os 5 quadros do a-roll antes da entrada e 5 depois da saída. Monte uma folha com select e tile para inspeção visual.
- Numérica: compare cada quadro do b-roll com o a-roll no mesmo instante. Nenhum quadro do a-roll pode aparecer dentro do b-roll.
- Áudio: duração do vídeo e do áudio devem ser iguais. Meça loudness com loudnorm (print_format=json) e o pico com volumedetect.
- Texto: meça a largura de cada linha com PIL e falhe se alguma passar da caixa.
- Sobreposição: confira com zoom, em vários quadros, que rosto e texto legível não são cobertos e que rótulos não encostam em linhas de rota.
- Mapas: confirme a posição das labels em pelo menos três momentos da animação.

## Entrega
- Salve a prévia em uma versão nova (nunca sobrescreva) na pasta de cortes do projeto.
- Não publique, não agende e não mova arquivos de cliente sem autorização.
- Relate o que foi medido e o que não foi ouvido ou visto. Julgamento de áudio e estética fica com o usuário.
- Informe o custo de qualquer material de banco ou crédito gasto, com o registro correspondente.
