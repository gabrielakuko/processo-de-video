# 9. Revisão e entrega

## Conferência antes de mostrar

- [ ] `ffprobe`: duração, tamanho, fps, áudio em 48 kHz
- [ ] Cada corte, quadro antes e depois (`checar-emendas.py`)
- [ ] Um quadro de cada cena, em tamanho de celular
- [ ] Legenda lida contra a fala
- [ ] Rosto, texto e área segura
- [ ] B-roll repetido
- [ ] Volume e pico medidos
- [ ] Final com respiro, sem corte seco no áudio

Diga o que foi conferido e o que ninguém ouviu ou assistiu ainda.

## Rodadas

Duas rodadas de revisão e uma final. Junte os ajustes e renderize uma vez. Quando a mesma correção aparece duas vezes, ela vira regra na skill.

## Prévia

Para arquivo acima de 100 MB:

```bash
HandBrakeCLI -i entrada.mp4 -o previa.mp4 -e x264 -q 23 \
  --encoder-preset medium -E ca_aac -B 160 --optimize
```

No Premiere, exporte direto da sequência com `exportacao-de-previas-pelo-premiere`.

## Entrega

1. MP4 H.264 em Full HD, na maior qualidade que o destino aceita. ProRes só se pedirem.
2. Capa de 1080×1920 com o importante dentro do recorte 3:4 da grade.
3. Legenda do post, que complementa o vídeo.
4. Upload no Google Drive. Compare o tamanho do arquivo e abra o link.
5. Atualize a tarefa no ClickUp, ou no gerenciador que você usa.
6. Publicação só com autorização.

**Skills:** [exportacao-de-previas-pelo-premiere](../skills/exportacao-de-previas-pelo-premiere/SKILL.md), [capa-de-reel](../skills/capa-de-reel/SKILL.md), [versoes-de-um-mesmo-video](../skills/versoes-de-um-mesmo-video/SKILL.md)

Vai para a televisão? Siga para [TV](10-tv.md).
