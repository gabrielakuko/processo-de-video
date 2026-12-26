---
name: organizacao-e-log
description: Organiza arquivos brutos de vídeo, registra decisões e pendências
  em um manifesto e mantém um log atualizado do projeto. Use ao preparar mídia
  para edição, ao conferir a escala dos clipes numa sequência e sempre que for
  preciso liberar espaço apagando brutos ou originais de um projeto.
---

# Organização e log de vídeo

Organize o material bruto de vídeo sem perder a ligação com os arquivos de origem. Deixe claro o que foi observado, o que foi confirmado por alguém e o que ainda precisa de revisão.

## Antes de mexer nos arquivos

1. Leia as instruções do cliente, a skill de vídeo aplicável e as regras de armazenamento do projeto. Mantenha cada cliente separado.
2. Confirme a pasta autorizada e onde ficam os originais. Não apague nem sobrescreva arquivos fora da seção "Liberar espaço e apagar originais". Preserve uma cópia de origem ou mova apenas dentro da estrutura permitida pelo cliente.
3. Inventarie os arquivos antes de renomear ou mover. Registre caminho original, nome, extensão e quantidade. Se a pasta também contiver fotos, contabilize-as, mas deixe a organização delas fora deste fluxo.
4. Registre a data do inventário e as ferramentas usadas. Não use data de criação como única prova de que um vídeo pertence ao evento. Compare metadados, sequência da câmera, imagem e contexto fornecido.

## Triagem e classificação

1. Leia metadados de vídeo com `ffprobe` quando disponível. Registre duração, resolução, taxa de quadros e horário gravado, se o arquivo trouxer esses dados.
2. Gere quadros de referência ou uma folha de contato para localizar cenas. Use-os para triagem, não para afirmar conteúdo de uma fala que não foi ouvida.
3. Separe, conforme o material, palestras ou entrevistas (A-roll), cobertura e cenas de apoio (B-roll), material fora da data esperada e itens sem identificação. Não force uma classificação quando a evidência for fraca.
4. Para depoimentos, confira áudio e imagem. Identifique a pessoa só por reconhecimento seguro ou por confirmação explícita de uma fonte identificada. Anote quem confirmou e quando.
5. Faça uma triagem técnica local quando ajudar: arquivo legível, duração, imagem preta ou congelada, silêncio longo e picos de áudio. Esses sinais servem para marcar revisão, não para decidir automaticamente que um take é inutilizável.
6. Não transcreva nem analise todos os vídeos com IA por padrão. Comece pelos depoimentos, falas e arquivos sinalizados. Use transcrição ou análise adicional quando isso reduzir uma dúvida editorial concreta.

## Pastas e nomes

Antes de propor ou criar a estrutura de um projeto, consulte a estrutura que a equipe já adota e a que existe no projeto em questão. Use como base `brutos/`, `cortes/`, `legendas/`, `referencias/`, `ver/`, `prontos/` e `PROJETO.md`; mantenha o manifesto e inclua o projeto de edição necessário. Distinga o padrão documentado das adaptações propostas, justificando pastas adicionadas ou omitidas. Preserve os brutos existentes e registre seus caminhos, sem duplicar ou mover automaticamente. Se uma referência não estiver acessível, informe o limite e não apresente uma estrutura inventada como padrão confirmado.

Crie pastas por função editorial e por pessoa ou sessão quando a identificação tiver evidência suficiente. Mantenha uma pasta de identificação pendente para os casos incertos. Adapte a organização ao projeto: um bruto pode ficar diretamente em `brutos/`; vários takes podem ser agrupados por câmera, cena ou data, conforme o material. Não imponha uma estrutura detalhada antes de inspecionar os arquivos.

Use nomes que ajudem a localizar o conteúdo e preservem o ID original da câmera, por exemplo:

`SIGLA_DATA_TIPO_PESSOA_OU_SESSAO_IDORIGINAL.ext`

Use a data confirmada da gravação, não a data do dia em que os arquivos foram organizados. Preserve a extensão correta. Se o ID de origem não estiver disponível, anote isso no manifesto. Evite nomes que afirmem uma pessoa, fala ou tema ainda não confirmados.

## Manifesto e mapa do projeto

Mantenha um CSV ou formato tabular com uma linha por arquivo. Inclua pelo menos:

- nome e caminho originais;
- nome e caminho atuais;
- ID original da câmera;
- classificação e estado: identificado, revisar ou fora do escopo;
- base da classificação e fonte da confirmação, quando houver;
- duração, resolução e demais metadados técnicos disponíveis;
- observação de qualidade ou pendência, sem nota única que esconda problemas diferentes.

Mantenha o `PROJETO.md` como mapa central do projeto, tanto para um vídeo feito de um bruto quanto para projetos com vários takes e montagem em ferramentas como o Premiere. Registre a origem e o papel dos arquivos, a ordem proposta dos depoimentos, o encaixe com trilha e imagens, as decisões e as pendências. Adapte a organização de transcrições e folhas de quadros ao material; mantenha cada fala e referência ligada ao arquivo de origem. Defina a estrutura detalhada depois de inspecionar o projeto.

Separe evidência observada de confirmação humana. Exemplos: `quadro e sequência da câmera`, `áudio ouvido`, `confirmação do responsável, por escrito`. Não converta inferência em fato confirmado.

## Log do projeto

Crie ou atualize um log legível com:

- escopo, data, caminho e status atual;
- inventário e método aplicado;
- estrutura de pastas e convenção de nomes;
- decisões relevantes e a fonte de cada correção;
- pendências atuais e limites da revisão;
- contagem do manifesto e resultado da checagem final.

Quando novas informações chegarem, acrescente uma entrada datada e atualize também o resumo, as contagens e as pendências antigas que deixaram de valer. Não deixe afirmações contraditórias no resumo atual. Preserve o histórico como histórico.

## Checagem final

Depois de mover ou renomear os vídeos:

1. Verifique que cada caminho atual do manifesto existe e que cada vídeo inventariado aparece uma vez.
2. Compare a contagem final com o inventário inicial. Explique diferenças, arquivos ausentes e itens que chegaram depois.
3. Confirme que os IDs originais permanecem rastreáveis nos nomes ou no manifesto.
4. Confira amostras reproduzindo os arquivos. Para itens sinalizados, revise o take inteiro antes de afirmar que áudio ou conteúdo está bom.
5. Se a sequência de edição tiver resolução diferente da do bruto, confira a escala de cada clipe antes de transições e color. No Premiere, desmarque Scale to Frame Size antes de ajustar a escala, porque a opção reduz o 4K antes da escala e impede aproximar sem perda; depois use Set to Frame Size para o clipe caber no quadro sem borda preta.
6. Não descarte arquivos automaticamente. Registre a recomendação e deixe a decisão de descarte para quem tem autorização.
7. No relatório, diga o que foi organizado, onde estão o log e o manifesto, o que foi conferido e o que continua pendente. Não chame uma triagem inicial de decupagem integral.

## Liberar espaço e apagar originais

Quando o pedido for liberar espaço, ou quando um projeto for apagar brutos ou originais:

1. Liste o disco inteiro com tamanhos (por exemplo, `du -sh` nas pastas de primeiro nível e nos projetos), e não só a pasta do projeto. Assim o usuário vê onde está o espaço real e pode escolher o que liberar.
2. Antes de apagar brutos ou originais, registre os aprendizados do projeto nas notas dele (retrospectiva, decisões e erros). Apagar antes de registrar perde o que o próximo projeto precisa.
3. Confirme se existe segunda cópia verificável (nuvem, outro disco, backup) e onde ela está. Confira o tamanho e a existência dessa cópia, não só o nome da pasta.
4. Se não houver segunda cópia, avise que aquele arquivo será a única cópia. Apague só com confirmação escrita do usuário sobre essa lista específica.
5. Apague somente a lista confirmada, nunca por padrão de pasta. Depois, confira o espaço livre do disco e registre no log o que foi apagado, o que foi mantido e onde está a cópia restante.

## Limite de escopo

Esta skill cobre vídeo e seus registros. Fotos podem aparecer no inventário para manter a contagem, mas EXIF, classificação, renomeação e organização de fotos ficam para um processo próprio.
