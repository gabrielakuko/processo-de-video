# Ferramentas

| Ferramenta | Para quê | Custo |
|---|---|---|
| [ffmpeg](https://ffmpeg.org) | corte, cor, som, conversão e medição | grátis |
| [HyperFrames](https://github.com/heygen-com/hyperframes) | motion, legenda, transcrição e render | grátis, Apache-2.0 |
| Whisper, pelo HyperFrames | transcrição com tempo por palavra | grátis, roda na máquina |
| [Premiere Pro](https://www.adobe.com/products/premiere.html) com [MCP](../premiere-mcp/README.md) | montagem, aftermovie e TV | assinatura da Adobe; MCP grátis |
| [get-brolls](https://github.com/engenheirodevideo/get-brolls) | busca de b-roll com origem | grátis, MIT |
| Earshot | análise de som | veja a [skill](../skills/earshot-audio/SKILL.md) |
| [Magnific](https://www.magnific.com) | banco de imagens e geração de imagem, música e SFX | pago |
| [Openverse](https://openverse.org) e [Pixabay](https://pixabay.com/music/) | trilhas | grátis, confira a licença de cada faixa |
| [HandBrakeCLI](https://handbrake.fr) | prévia leve | grátis |
| [yt-dlp](https://github.com/yt-dlp/yt-dlp) | baixar referência para estudo | grátis |
| [DeepFilterNet](https://github.com/Rikorose/DeepFilterNet) | ruído, opcional | grátis |
| NotebookLM | pesquisa com fontes | tem versão grátis |
| Google Drive e ClickUp | entrega e tarefas | têm versão grátis |

## Notas de máquina

Trabalhamos num Mac com 8 GB de memória:

- Whisper `small` e `medium` rodam. O `large-v3` trava.
- Uma tarefa pesada por vez.
- Projeto em Full HD, com proxy e prévia em 540p.
- Para ler texto na imagem (`ocr`), o ffmpeg precisa ter sido compilado com Tesseract. No Homebrew, é o `ffmpeg-full`.

## Scripts

Ficam em [`scripts/`](scripts/LEIAME.md). Os que pertencem a uma skill estão dentro dela, em `skills/<nome>/scripts/`.

Nenhum script altera o arquivo de entrada de propósito. Mesmo assim, teste numa cópia.
