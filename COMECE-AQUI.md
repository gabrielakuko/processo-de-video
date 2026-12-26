# Comece aqui

Para quem nunca usou. No fim, você tem tudo instalado e um vídeo seu com as pausas cortadas.

## O jeito fácil: o agente te guia

Você precisa de um agente de IA que rode comandos no seu computador. Nós usamos o [Claude Code](https://claude.com/claude-code). No Mac, instale também o [Homebrew](https://brew.sh/pt-br/), que baixa os outros programas.

1. Abra o terminal, o programa onde se digitam comandos, e rode:

   ```bash
   git clone https://github.com/gabrielakuko/processo-de-video.git
   cd processo-de-video
   claude
   ```

2. Escreva para o agente:

   > É minha primeira vez. Me guia.

Ele faz cinco perguntas, confere o computador, pede ok antes de instalar, roda um teste e acompanha o seu primeiro vídeo. Em outro agente, peça para ele seguir o arquivo `skills/primeira-vez/SKILL.md`.

## O que separar antes

- Um vídeo curto seu, de até um minuto, com alguém falando.
- Pelo menos 20 GB livres.
- Cor, fonte e logo, se já tiver.

## O que instalar

| O quê | Quando |
|---|---|
| Python, ffmpeg e Node | agora |
| yt-dlp | para estudar um vídeo de referência |
| HyperFrames | para transcrever, animar e legendar |
| Premiere e [MCP](premiere-mcp/README.md) | se você já edita no Premiere, faz aftermovie ou TV |
| get-brolls e Magnific | quando faltar imagem de apoio |
| Google Drive e ClickUp | se trabalha em equipe |

Dá para fazer o primeiro vídeo sem pagar nenhuma das ferramentas de vídeo. O agente tem o custo do plano dele.

## O jeito manual

Dentro da pasta clonada:

```bash
python3 skills/primeira-vez/scripts/primeira_vez.py conferir
python3 skills/primeira-vez/scripts/primeira_vez.py skills
python3 skills/primeira-vez/scripts/primeira_vez.py teste ~/Movies/teste
python3 skills/primeira-vez/scripts/primeira_vez.py projeto ~/Movies/meu-primeiro-video
```

1. **conferir** mostra o que falta e o comando para instalar. Não instala nada.
2. **skills** copia as skills para o Claude Code. As suas não são tocadas.
3. **teste** cria um vídeo falso, tira as pausas e diz se funcionou.
4. **projeto** cria as pastas. Copie seu vídeo para `brutos/`.

Depois abra o agente e peça:

> Transcreva o vídeo que está em brutos, me mostre as pausas e os erros de fala e espere meu ok para cortar.

## O primeiro vídeo, em ordem

1. Transcrever e ler a fala.
2. Aprovar o texto do corte.
3. Cortar e ouvir as emendas.
4. Só então escolher uma melhoria: [cor](processo/03-cor.md), [voz](processo/04-voz-e-trilha.md), [legenda](processo/07-legenda.md) ou [motion](processo/06-motion.md).

Não tente usar as dez etapas no primeiro vídeo.

## Se travar

| O que aparece | O que fazer |
|---|---|
| `command not found` | O programa não está instalado, ou o terminal precisa ser reaberto |
| `No such filter: 'ass'` ou `'drawtext'` | Seu ffmpeg veio reduzido. No Mac: `brew unlink ffmpeg`, `brew install ffmpeg-full`, `brew link --force ffmpeg-full` |
| `externally-managed-environment` | Falta ligar o ambiente do Python: `source ~/.venv-video/bin/activate` |
| O agente não acha a skill | Abra uma sessão nova depois de copiar |
| O computador trava na transcrição | Use o modelo `small` e feche os outros programas |

Testamos no Mac. Os scripts de primeira vez foram escritos para rodar também em Windows e Linux, mas ainda não foram testados lá.
