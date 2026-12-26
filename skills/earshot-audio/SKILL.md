---
name: earshot-audio
description: Analisa som de vídeos localmente com Earshot para localizar entradas, pausas, eventos, batidas, loudness e problemas de sincronismo; use antes/depois da edição de áudio e para conferir SFX sem alegar escuta humana.
---

# Earshot para áudio e vídeo

Earshot é uma ferramenta local de análise. Ele pode descrever e classificar áudio, localizar eventos e medir propriedades, mas não substitui a escuta humana. Seus modelos podem errar. Nunca diga que ouviu uma mixagem com base no resultado do Earshot.

## Antes de usar

- Rode `earshot doctor` se a instalação ou os modelos não estiverem confirmados.
- Use os arquivos locais do projeto. Não envie mídia de cliente para serviços externos.
- Não use `earshot llm`: esse modo pode enviar áudio a um serviço externo e exige confirmação específica.
- Leia `earshot <comando> --help` quando as opções importarem.

## Fluxo de revisão de trilha

1. Analise o vídeo inteiro com `earshot timeline VIDEO --json` para ver entradas, eventos, batidas e sincronismo com cortes.
2. Se precisar de detalhe em um intervalo, use `earshot timeline VIDEO --from SEGUNDO --to SEGUNDO --detail high --json`.
3. Para medidas objetivas, use `earshot measure VIDEO --music --json`; confirme loudness e true peak também com `ffmpeg`/`ffprobe` ou os medidores exigidos pelo formato de entrega.
4. Use `earshot describe VIDEO --start SEGUNDO --end SEGUNDO --json` para entender o caráter sonoro de um trecho. É uma descrição estimada, não valida gosto, direitos ou adequação de marca.
5. Depois de qualquer ajuste, rode novamente a análise no arquivo exportado. Confira entradas e sincronia nos primeiros segundos e nos pontos de corte relevantes.
6. Registre a versão medida, faixa e fonte/licença. Avise quando a escuta humana ainda estiver pendente.

## Escolha do comando

- `timeline`: eventos no tempo, estrutura musical e sincronismo som/imagem.
- `measure`: loudness, picos e atributos musicais objetivos.
- `describe`, `match`, `rank` e `compare`: classificação ou comparação estimada entre sons.
- `critique`: scorecard comparativo para trilhas de filmes de lançamento; use apenas quando o formato combinar.
- `sheet`: gera uma imagem anotada para inspeção visual de eventos sonoros.

A saída do Earshot orienta onde verificar e o que medir; não aplique automaticamente sugestões de mix sem ouvir e comparar com o padrão do projeto.
