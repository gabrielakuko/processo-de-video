# Premiere Pro com agente (MCP)

Com o MCP, o agente lê e edita o projeto aberto no Premiere: lista sequências, corta, move clipe, aplica efeito, cria keyframe e exporta.

Usamos o [Adobe_Premiere_Pro_MCP](https://github.com/hetpatel-11/Adobe_Premiere_Pro_MCP), de hetpatel-11, licença MIT. O código não está aqui. Este guia foi escrito com a versão 1.2.9. Se algo mudou, vale o README de lá.

```mermaid
flowchart LR
    A[Agente] <--> B[Servidor MCP]
    B <--> C[Pasta de troca]
    C <--> D[Painel MCP Bridge]
    D <--> E[Projeto no Premiere]
```

## Instalar

Precisa de Premiere Pro e Node.js 20 ou mais novo.

**1. Servidor e painel**

```bash
git clone https://github.com/hetpatel-11/Adobe_Premiere_Pro_MCP.git
cd Adobe_Premiere_Pro_MCP
npm run setup:mac     # no Windows: npm run setup:win
```

**2. Agente**

No Claude Desktop, junte o conteúdo de [`claude_desktop_config.exemplo.json`](claude_desktop_config.exemplo.json) ao seu arquivo de configuração. No Claude Code:

```bash
claude mcp add premiere-pro \
  -e PREMIERE_TEMP_DIR=/tmp/premiere-mcp-bridge \
  -e PREMIERE_MCP_TELEMETRY=0 \
  -- npx -y adobe-premiere-pro-mcp@latest
```

No Windows, a pasta é `%TEMP%\premiere-mcp-bridge`.

**3. Premiere**

1. Em Preferences > Plugins, ligue o modo de desenvolvedor e reinicie o Premiere.
2. Abra Window > Extensions > MCP Bridge (CEP).
3. Em Temp Directory, ponha a mesma pasta da configuração.
4. Clique em Save Configuration, Start Bridge e Test Connection.

**4. Teste**

Reinicie o agente, abra um projeto de teste e peça: "verifique a conexão com o Premiere e liste as sequências".

## Se não conectar

| Sinal | O que fazer |
|---|---|
| Painel não aparece | Abra o painel **CEP**. O UXP não carregou aqui |
| Teste falha | Confira se a pasta é igual nos dois lados e clique em Run Diagnostics |
| Continua falhando | Rode `npm run setup:doctor` na pasta clonada |
| Agente não acha a ferramenta | Só 5 aparecem de início. Peça para usar `search_tools` |

## Como o agente deve trabalhar

1. `verify_premiere_connection`, sempre primeiro.
2. `search_tools` para achar a ferramenta, `get_tool_schema` para ver os campos e `invoke_tool` para usar.
3. Listar sequências, trilhas e clipes, e anotar os IDs antes de editar.
4. **Duplicar a sequência** e editar a cópia.
5. Fazer uma mudança pequena, ler de volta e só então repetir no resto.
6. Conferir o resultado na timeline e em quadros exportados.

O catálogo tinha 283 ferramentas nessa versão. `PREMIERE_MCP_TOOLSET=full` mostra todas de uma vez, o que ocupa bastante o contexto do agente.

Pedido que funciona bem:

> Verifique a conexão. Duplique a sequência "Reel 01" como "Reel 01 v02". Na cópia, liste os clipes da V1 com início e fim. Não edite nada ainda.

## Onde usamos

| Tarefa | Skill |
|---|---|
| Conferir cortes quadro a quadro | [revisao-de-cortes-no-premiere](../skills/revisao-de-cortes-no-premiere/SKILL.md) |
| Baixar a trilha sob a fala | [ducking-de-trilha-no-premiere](../skills/ducking-de-trilha-no-premiere/SKILL.md) |
| Exportar prévia | [exportacao-de-previas-pelo-premiere](../skills/exportacao-de-previas-pelo-premiere/SKILL.md) |
| Montar sequência de TV | [sequencias-de-broadcast](../skills/sequencias-de-broadcast/SKILL.md) |

## Limites que encontramos

- O agente não mede volume pelo Premiere. Exporte e meça com ffmpeg.
- O fader do mixer de trilha só mexe pela tela.
- `detect_silence` precisa do ffmpeg instalado.
- Algumas funções não alcançam uma sequência que nunca foi aberta. Abra uma vez.
- Importar para um bin que não existe falha. Crie o bin antes.
- Depois de remover áudio, confira se a voz continua inteira.
- Uma exportação por vez, com caminho completo do preset.
- Se a exportação passar do tempo limite, veja com `ffprobe` se o arquivo ficou pronto antes de repetir.

## Segurança

- Salve o projeto e trabalhe em cópia. O agente altera o projeto de verdade.
- A telemetria vem ligada por padrão. `PREMIERE_MCP_TELEMETRY=0` desliga, e os exemplos daqui já fazem isso.
- `@latest` baixa a versão nova sozinho. Para travar, troque por `@1.2.9`.
