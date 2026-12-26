---
name: capa-de-reel
description: Gera a capa de um Reel (PNG 1080x1920) e a legenda do post a partir de um vídeo pronto de cliente, com identidade do cliente. Também confere se vídeos de um lote se repetem. Use quando pedirem capa de Reel, thumbnail de Reel ou legenda e capa para postar um vídeo. Só roda se o cliente tiver arquivos de design (DESIGN.md ou tokens, mais logo). Sem eles, não faz nada.
---

# Capa de Reel

Fluxo replicável entre clientes. A identidade vem sempre dos arquivos de design do cliente, nunca do que a skill lembra de outro cliente.

## Portão: conferir o design antes de tudo

Primeiro passo, sempre:

```bash
python3 -I ~/.claude/skills/capa-de-reel/scripts/verificar-design.py PASTA_DO_CLIENTE
```

- Saída 1 ("BLOQUEADO"): parar. Não extrair quadro, não recortar, não criar pasta, não escrever título nem legenda, não criar tarefa. Responder só com o que falta e onde o script procurou. Quem decide como obter o design é o responsável.
- Saída 0: ler o `DESIGN.md`, os tokens e o logo listados. Se houver base de conhecimento da marca, ler também as notas de marca e de oferta.
- O portão confere só se os arquivos existem. O estado de aprovação está dentro deles. Se o design for "observado" ou "não aprovado", dizer isso no brief.
- Guardar os valores de design do cliente em um JSON (`capa-reel.json`) para as próximas peças. Chaves em `scripts/gerar-capa.py`.

## Entradas

- Um ou mais vídeos finalizados do cliente (caminhos).
- Pasta do cliente.
- Opcional: tema, ângulo e datas de publicação.

## Fluxo, um vídeo por vez

Quando houver vários vídeos, fazer um de cada vez e só começar o seguinte quando o anterior estiver fechado (capa e briefing).

### 0. Checar repetição (lote com mais de um vídeo)

- Comparar tamanho, duração e hash (`md5 -q`). Hash igual é o mesmo arquivo.
- Transcrever cada vídeo (passo 1) e comparar os textos normalizados com `difflib.SequenceMatcher`. Mesmo roteiro em outra tomada dá similaridade alta. Roteiros diferentes com a mesma mensagem dão similaridade baixa, mas vale registrar a sobreposição de mensagem.
- Comparar também com o que já foi publicado ou está agendado.
- Registrar o resultado na nota da série.

### 1. Entender o vídeo

Rodar a skill `decupagem-video` com o glossário do cliente (formato `errado=certo`). O título, o selo e o botão da capa usam só palavras da fala ou do que o cliente já documentou. Não inventar URL, preço, percentual, prazo nem canal de contato.

Olhar quadros de cada trecho antes de afirmar algo. Registrar no briefing o que for problema do vídeo, e não da capa:

- erro de texto na legenda queimada ou no título central (letra dobrada, "dá" por "da");
- tela de sistema vazia ou cortada no vertical, ou legenda sobre texto da interface;
- imagens de banco, com origem e licença desconhecidas;
- percentual, preço ou condição comercial dito no vídeo, que precisa ser validado com o cliente;
- CTA sem canal de ação;
- áudio com loudness muito abaixo da referência.

### 2. Extrair a identidade

Do `DESIGN.md` e dos tokens, tirar fonte, cor de texto, fundo, cor de destaque e sua versão clara e escura. Se faltar uma, derivar da de destaque e dizer isso no brief. Conferir contraste mínimo de 4,5:1 do eyebrow sobre o fundo e do texto sobre o destaque.

### 3. Escolher o modelo da capa

- `pessoa`, quando há uma pessoa falando para a câmera: recorte da pessoa sobre círculos de cor.
- `tela`, quando não há pessoa no vídeo (imagens de banco, locução, só gravação de tela): cartão com uma tela real do sistema. Não usar o rosto de alguém numa capa de vídeo em que a pessoa não aparece. Avisar o responsável dessa troca.

### 4a. Modelo pessoa

1. Extrair candidatos a cada meio segundo com `ffmpeg -ss T -i VIDEO -frames:v 1 quadro.png`. Evitar film burn, transição, texto de destaque no centro e gesto no rosto. Preferir olhos abertos e olhar para a câmera. Montar uma folha de contatos (`magick montage`) e conferir o tempo de cada quadro antes de escolher.
2. Recortar localmente: `swiftc -O ~/.claude/skills/capa-de-reel/scripts/recortar-pessoa.swift -o recortar && ./recortar quadro.png recorte.png`. Não enviar quadro nem vídeo de cliente para ferramenta externa (Magnific, remove.bg e similares).
3. Preparar o busto: `python3 -I ~/.claude/skills/capa-de-reel/scripts/preparar-busto.py --recorte recorte.png --saida busto.png --legenda-y Y --cor "#COR_DO_PAINEL"`. O script posiciona a cabeça, centraliza e escurece a base até a cor do painel, o que esconde a legenda queimada do vídeo. `Y` é a linha do quadro (em 1920) onde começa a legenda queimada, vista no próprio quadro.
4. Se a pessoa estiver sentada ou mais perto da câmera, o script já compensa. Não ampliar o recorte acima de 5%.

### 4b. Modelo tela

Extrair um quadro da gravação de tela, de preferência com o menu de módulos aberto e sem legenda queimada, e cortar acima da legenda (`magick quadro.png -crop 1080xALTURA+0+0 +repage tela.png`, sem deixar uma linha da interface cortada no meio). Telas vazias ("Nenhum registro") enfraquecem a capa. Se só houver telas vazias, dizer isso.

### 5. Montar a capa

```bash
python3 -I ~/.claude/skills/capa-de-reel/scripts/gerar-capa.py [--modelo pessoa|tela] \
  --base CAPA-REEL.json --texto TEXTO.json --recorte busto.png \
  --mes "11 - Novembro" --peca NOME --raiz ".../Redes Sociais"
```

O script grava o HTML e os assets em `Bruto e abertos/NOME/`, captura o PNG em `Finalizado/NOME/NOME-capa.png` e confere o tamanho 1080 x 1920. Depois abrir o PNG e ver acentos e cedilhas sob o marcador, contraste, o corte da base e um recorte de y 240 a 1680, que simula a grade do perfil. Títulos longos usam `tamanho_titulo` menor no TEXTO.json (72 cabe 26 caracteres por linha).

### 6. Legenda

- Montar três candidatas por vídeo: A segue a ordem do vídeo, B é mais curta e C abre com a palavra-chave e o público ou o benefício. Guardar em um JSON (`{"vídeo": {"palavras_chave": [...], "candidatas": {"A": "...", "B": "...", "C": "..."}}}`).
- Rodar `python3 -I ~/.claude/skills/capa-de-reel/scripts/checar-legenda.py arquivo.json`. Ele mede caracteres, gancho, hashtags, parágrafos, palavras-chave nos 125 primeiros caracteres e termos proibidos. Não mede desempenho.
- Dar nota de 1 a 5 em gancho, leitura rápida, fidelidade ao vídeo e à marca, CTA, voz da marca e descoberta. Dizer que a nota é julgamento, sem dado de desempenho. Fidelidade abaixo de 4 elimina a candidata.
- Entregar só a escolhida, com 3 a 5 hashtags. Guardar as descartadas e as notas na nota da série do cliente, para comparar com a métrica depois.
- Padrões que ganharam nos nossos testes: primeira frase com a palavra-chave do tema, no máximo 3 parágrafos, uma frase de CTA, sem repetir o que o vídeo já mostra, 4 hashtags. As fontes sobre corte de 125 caracteres e número de hashtags são blogs de marketing e divergem. Tratar como direção.
- Deixar `[CANAL A CONFIRMAR]` quando o vídeo não disser onde agir. Não repetir percentual ou condição comercial sem aprovação do cliente. Se a fala cita algo que o material comercial condiciona (por exemplo emissão fiscal), sugerir uma linha de ressalva no brief, sem inserir na legenda.

### 7. Brief e registro

Gravar `brief.md` com resumo, legenda, copy da capa, pontos de atenção, técnica do vídeo, pendências e caminhos dos arquivos.

## Pastas

```
Redes Sociais/NN - Mês/
├── Finalizado/NOME-DA-PECA/        só o vídeo e o PNG da capa
└── Bruto e abertos/NOME-DA-PECA/   brief.md, HTML, assets/
```

NN é o número do mês (`11 - Novembro`). As duas subpastas têm o mesmo nome, em minúsculas e com hífen. Copiar o vídeo para `Finalizado/` com o nome da peça (`NOME.mov`) e deixar o original onde estava. O PNG se chama `NOME-capa.png`.

## Regras de composição

- Logo e eyebrow no alto, acima do título (y 150 a 215). Título centralizado, em até 3 linhas, com a última linha em marcador de cor de destaque.
- Foto de vídeo costuma sair escura. O template já aplica `brightness(1.16) contrast(1.03) saturate(1.04)`. Conferir pele e roupa.
- Medidas: PNG de 1080 x 1920. O feed 4:5 e a grade do perfil mostram só y 285 a 1635. Título, rosto e selo ficam nessa faixa. Logo, eyebrow e botão podem ficar fora e só aparecem em tela cheia.
- O botão da capa é arte, não é link.
- Cada capa começa do template e do design do cliente. Não copiar HTML, cor ou texto da capa de outro cliente.

## Limites

- Quadro de vídeo em 1080 x 1920 serve para capa. Um quadro em 4K ou uma foto da mesma gravação melhora o rosto.
- O recorte usa o Vision da Apple e exige macOS 14 ou mais novo.
- Logo em PNG do site pode ter margem interna. Ajustar o `left` do logo no template para o desenho alinhar com a margem de 76 px.
