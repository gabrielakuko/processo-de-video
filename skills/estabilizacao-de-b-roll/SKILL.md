---
name: estabilizacao-de-b-roll
description: "Estabiliza b-roll com vid.stab no FFmpeg e monta a cor em projetos
  HyperFrames: começa por um take de teste, confere bordas e movimento, depois
  processa o resto. Use ao estabilizar planos de vídeo ou ao reprocessar um lote
  de b-roll."
---

# Estabilização de b-roll com vid.stab

Use esta skill para estabilizar planos de b-roll com o filtro vid.stab do FFmpeg, em conjunto com correção de cor e montagem no HyperFrames. A estabilização é local, sem IA generativa, e não redesenha a imagem.

## Procedimento

1. **Inventário antes de processar.** Liste os arquivos de b-roll (`assets/*.mp4`) e identifique quais são de tripé e quais são de mão livre. Planos de tripé e entrevistas recebem só correção de cor, não estabilização. Motivo: estabilizar um plano sem tremor só adiciona zoom e deformação.

2. **Faça um take de teste primeiro.** Escolha um plano representativo, de preferência o que tem mais movimento, e gere uma versão estabilizada lado a lado com o original. Motivo: os parâmetros padrão costumam deformar planos com movimento de pessoas, e só dá para ver isso no resultado.

3. **Confira o teste antes de liberar o lote.** Verifique bordas, linhas retas e sinais de efeito de gelatina. Verifique também se o movimento lateral não ficou arrastado. Se algo estiver errado, reduza a força antes de seguir. Não processe o resto sem essa aprovação.

4. **Ajuste os parâmetros com moderação.** Use suavização (`smoothing`) menor, `zoom` baixo e `optzoom` conservador, e limite a força do warp. Motivo: valores fortes geram warp visível e arrastadas laterais que tornam o plano artificial.

   Modo leve que funcionou num aftermovie de evento (4K, câmera na mão):

   ```bash
   ffmpeg -i in.mp4 -vf vidstabdetect=shakiness=5:accuracy=15:result=t.trf -f null -
   ffmpeg -i in.mp4 -vf vidstabtransform=input=t.trf:smoothing=10:maxshift=38:maxangle=0:optzoom=0:zoom=3:interpol=bicubic out.mp4
   ```

   O ajuste anterior (`smoothing=30` com `optzoom=1`) deformou a imagem. `maxshift` limita o deslocamento e `maxangle=0` impede rotação. Para vertical, estabilize antes de recortar (escale para 3414x1920 ou o tamanho do painel) e só depois faça o `crop`.

5. **Mantenha a duração dos planos.** Não encurte cortes para acelerar o processo nem para disfarçar problemas. Motivo: plano encurtado deixa a edição apressada e o espectador não consegue ler a cena.

6. **Processe o lote em uma única passagem controlada.** Gere os planos estabilizados em paralelo só se a máquina aguentar; caso contrário, use um worker por vez. Antes de processar, remova saídas antigas dos planos que serão refeitos. Motivo: restos de execuções anteriores contaminam a montagem.

7. **Valide os arquivos gerados.** Rode `ffprobe` em cada `.mp4` gerado. Se algum falhar, apague-o e refaça só aquele. Motivo: arquivo incompleto quebra o build sem aviso claro.

8. **Monte e verifique.** Rode o build, depois `npx hyperframes check --json` e o render. Confira o sincronismo das falas, o enquadramento e o volume.

## Pontos de atenção

- **Volume da trilha.** Antes de renderizar, compare o nível da trilha com o da voz. Trilha alta demais esconde a fala. Motivo: a voz precisa ficar inteligível sobre a música.
- **Cor em lote.** Se a cor é processada junto com a estabilização, qualquer ajuste de cor exige reprocessar o lote inteiro. Defina a cor no teste antes de liberar o lote. Motivo: evita refazer horas de processamento.
- **Coerência de tom.** Confira se a cor não puxa o verde do palco ou o salão para outra tonalidade. Motivo: a paleta da marca precisa se manter entre os planos.

## Como o resultado deve ser

- Movimento natural, sem gelatina nem warp visível.
- Bordas limpas, sem preto aparecendo nos cantos.
- Duração original preservada em todos os planos.
- Falas sincronizadas, com enquadramento correto e volume da voz acima da trilha.

## Como verificar

- Compare o plano original e o estabilizado lado a lado, em quadros-chave e em trechos com movimento.
- Confira a duração de cada arquivo com `ffprobe` e compare com o original.
- Rode `npx hyperframes check --json` e confirme que não há erros.
- Reporte ao responsável o que foi verificado visualmente e o que não foi, especialmente movimento e mixagem de áudio, que exigem olhar ou ouvir o resultado final.
