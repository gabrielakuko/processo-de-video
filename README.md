# Processo de vídeo

Como a [Akuko](https://github.com/gabrielakuko) edita vídeo com ajuda de agentes de IA: as etapas, as ferramentas e as skills de cada uma, do arquivo bruto à entrega. Serve para Reel com fala, aftermovie, vídeo institucional e comercial de TV.

O agente faz o trabalho repetitivo e mede. A pessoa escolhe o take, ouve o som e aprova.

> **Skill** é uma pasta com um `SKILL.md`: instruções que o agente lê antes de fazer um tipo de tarefa. **MCP** é a ponte que deixa o agente mexer em outro programa, como o Premiere.

**Primeira vez?** [Comece aqui](COMECE-AQUI.md). O agente te guia da instalação ao primeiro corte.

## O fluxo

```mermaid
flowchart TD
    A[1. Referência e roteiro] --> B[2. Organização e corte]
    B --> P{Texto do corte aprovado?}
    P -- não --> B
    P -- sim --> C[3. Cor]
    C --> D[4. Voz e trilha]
    D --> E[5. B-roll]
    E --> F[6. Motion]
    F --> G[7. Legenda]
    G --> H[8. SFX]
    H --> I[9. Revisão]
    I -- ajuste --> C
    I -- aprovado --> J[Entrega em MP4]
    J --> K[10. TV, se for ao ar]
```

## Etapa, ferramenta e skill

| Etapa | Ferramentas | Skills |
|---|---|---|
| [0. Regras gerais](processo/00-regras-gerais.md) | todas | valem para todo vídeo |
| [1. Referência e roteiro](processo/01-referencia-e-roteiro.md) | yt-dlp, Whisper, ffmpeg | [analise-de-referencia](skills/analise-de-referencia/SKILL.md), [engenharia-reversa-reels](skills/engenharia-reversa-reels/SKILL.md), [decupagem-video](skills/decupagem-video/SKILL.md), [tempo-de-locucao](skills/tempo-de-locucao/SKILL.md) |
| [2. Organização e corte](processo/02-organizacao-e-corte.md) | Whisper, ffmpeg, Premiere | [organizacao-e-log](skills/organizacao-e-log/SKILL.md), [corte-de-silencio](skills/corte-de-silencio/SKILL.md), [edicao-dinamica](skills/edicao-dinamica/SKILL.md), [concatenacao-de-clipes](skills/concatenacao-de-clipes/SKILL.md), [revisao-de-cortes-no-premiere](skills/revisao-de-cortes-no-premiere/SKILL.md) |
| [3. Cor](processo/03-cor.md) | ffmpeg, LUTs, Premiere | [correcao-de-luz-antes-do-lut](skills/correcao-de-luz-antes-do-lut/SKILL.md) |
| [4. Voz e trilha](processo/04-voz-e-trilha.md) | ffmpeg, Earshot, Magnific, Openverse, Premiere | [edicao-de-audio](skills/edicao-de-audio/SKILL.md), [earshot-audio](skills/earshot-audio/SKILL.md), [pesquisa-de-trilhas](skills/pesquisa-de-trilhas/SKILL.md), [ducking-de-trilha-no-premiere](skills/ducking-de-trilha-no-premiere/SKILL.md) |
| [5. B-roll](processo/05-b-roll.md) | get-brolls, Magnific, vid.stab | [insercao-de-b-roll](skills/insercao-de-b-roll/SKILL.md), [estabilizacao-de-b-roll](skills/estabilizacao-de-b-roll/SKILL.md), [get-brolls](https://github.com/engenheirodevideo/get-brolls) (externa) |
| [6. Motion](processo/06-motion.md) | HyperFrames | [edicao-dinamica](skills/edicao-dinamica/SKILL.md), [tela-dividida](skills/tela-dividida/SKILL.md), [paineis-ilustrados](skills/paineis-ilustrados/SKILL.md), [gcs-sincronizados](skills/gcs-sincronizados/SKILL.md), [hyperframes](https://github.com/heygen-com/hyperframes) (externa) |
| [7. Legenda](processo/07-legenda.md) | HyperFrames ou ASS com ffmpeg | [legendas-dinamicas](skills/legendas-dinamicas/SKILL.md) |
| [8. SFX](processo/08-sfx.md) | ffmpeg, Magnific | [design-de-sfx](skills/design-de-sfx/SKILL.md) |
| [9. Revisão e entrega](processo/09-revisao-e-entrega.md) | ffprobe, HandBrakeCLI, Premiere, Google Drive, ClickUp | [exportacao-de-previas-pelo-premiere](skills/exportacao-de-previas-pelo-premiere/SKILL.md), [capa-de-reel](skills/capa-de-reel/SKILL.md), [versoes-de-um-mesmo-video](skills/versoes-de-um-mesmo-video/SKILL.md) |
| [10. TV](processo/10-tv.md) | Premiere, ffmpeg | [sequencias-de-broadcast](skills/sequencias-de-broadcast/SKILL.md) |
| [Extra: captação e aftermovie](processo/11-captacao-e-aftermovie.md) | câmera, Premiere | [organizacao-e-log](skills/organizacao-e-log/SKILL.md), [estabilizacao-de-b-roll](skills/estabilizacao-de-b-roll/SKILL.md) |

## Premiere controlado pelo agente

O [guia do MCP do Premiere](premiere-mcp/README.md) tem a instalação, a configuração, a ordem de uso e os limites que já encontramos.

## Quando usar Premiere e quando usar HyperFrames

| Situação | Caminho |
|---|---|
| Reel com motion, lettering e ilustração | HyperFrames monta, ffmpeg faz cor e som |
| Projeto que alguém vai continuar editando à mão | Premiere com MCP |
| Aftermovie, muitas câmeras, comercial de TV | Premiere com MCP |
| Corte simples de fala | ffmpeg com os [scripts](ferramentas/README.md) |

Escolha uma ferramenta para montar e vá com ela até o fim. Trocar no meio obriga a refazer tempo, cor e texto.

## Como começar

Se nunca usou, siga o [passo a passo guiado](COMECE-AQUI.md). Para quem já conhece terminal e agentes:

1. Instale o básico. No Mac:

   ```bash
   brew install ffmpeg-full node python yt-dlp
   brew link --force ffmpeg-full
   python3 -m venv ~/.venv-video
   source ~/.venv-video/bin/activate
   pip install numpy pillow fonttools
   ```

   O `ffmpeg` comum do Homebrew vem sem legenda e sem texto na imagem, por isso o `ffmpeg-full`. O `source` precisa ser repetido em cada terminal novo, antes de rodar os scripts.

2. Clone e copie as skills para o seu agente. No Claude Code:

   ```bash
   git clone https://github.com/gabrielakuko/processo-de-video.git
   cd processo-de-video
   mkdir -p ~/.claude/skills
   for s in skills/*/; do
     n=$(basename "$s")
     [ -e ~/.claude/skills/"$n" ] || cp -R "skills/$n" ~/.claude/skills/
   done
   ```

   Skill sua com o mesmo nome não é tocada. Alguns comandos dentro das skills usam o caminho `~/.claude/skills/<nome>/scripts/`. Se o seu agente guarda skills em outra pasta, ajuste.

3. Instale as skills externas pelos links em [CREDITOS.md](CREDITOS.md).
4. Se usar Premiere, siga o [guia do MCP](premiere-mcp/README.md).
5. Leia as [regras gerais](processo/00-regras-gerais.md) e peça algo pequeno primeiro, como cortar as pausas de um vídeo de um minuto.

## O que tem aqui

```
COMECE-AQUI.md  o caminho de quem nunca usou
processo/       o guia, um arquivo por etapa
skills/         26 skills nossas, prontas para copiar
ferramentas/    lista de programas e scripts de apoio
premiere-mcp/   instalação e uso do Premiere com agente
```

## O que não tem

- Material, nome ou marca de cliente.
- LUTs, trilhas e pacotes de som pagos. O processo diz onde eles entram, você usa os seus.
- Skills e programas de terceiros. Ficam como link, com a licença de cada um.

## Licença

Textos e scripts sob [MIT](LICENSE). As fontes em `skills/edicao-dinamica/assets/fonts` seguem a SIL Open Font License. Veja [CREDITOS.md](CREDITOS.md).
