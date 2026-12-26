---
name: analise-de-referencia
description: Analisa em detalhe um vídeo de referência (Reel, TikTok, Short) e entrega uma ficha de estilo com estrutura de planos, ritmo, enquadramento, texto, cor, som e aplicação ao vídeo do projeto. Usa só ffmpeg, a transcrição do HyperFrames e leitura das folhas de quadros. Use quando alguém mandar link ou arquivo de referência para estudar, replicar a estrutura ou entender por que o vídeo funcionou. Não edita o vídeo do projeto e não copia conteúdo nem marca da referência.
---

Método validado em três referências de um projeto real (01: motion puro; 02 e 03: vídeo com apresentador). Parte das medições foi inspirada na skill `steal`, do Melvynx.

## Procedimento

1. **Conferir o arquivo antes de analisar.** `ffprobe` precisa mostrar stream de vídeo e de áudio. Download do Instagram às vezes vem sem áudio: nesse caso, capturar o áudio pelo reprodutor, medir a duração decodificada e comparar com a do vídeo. Sem áudio confiável, dizer isso na ficha e não opinar sobre som.
2. **Criar a pasta** `referencias/<nome-do-estilo>/` com `ficha.md`, `prints/` e `teste/` (folhas, quadros, medições). Guardar origem, perfil, data, duração e métricas públicas do vídeo; marcar o que não é público como "n/d".
3. **Gerar as medições** (comandos na seção abaixo): folhas a 2 quadros por segundo, mudanças de cena com `scdet`, loudness, pausas, espectrograma, transcrição com tempo por palavra.
4. **Ler todas as folhas**, não só uma amostra. Anotar, por trecho: qual layout está na tela, o que o texto e o gráfico mostram, onde o enquadramento muda.
5. **Escolher o limiar do `scdet` pelo tipo de vídeo.** Vídeo de apresentador com cortes duros: limiar 12. Vídeo de motion puro, sem cortes (as mudanças são dissoluções e entradas animadas): limiar 12 não acha nada, rodar em 3 a 5 e conferir cada marca na folha. Em zsh, escrever `${t}` e não `$t` antes de `:`.
5b. **Classificar os planos.** Usar os tempos do `scdet` para dividir o vídeo em segmentos e conferir cada um na folha. Contar quantos planos de cada tipo, a duração média, a menor e a maior, e a fração do tempo de cada tipo.
5c. **Montar a tabela cut a cut** em `teste/tabela-cut-a-cut.md`. Uma linha por plano, com `# | Tempo (s) | Duração (s) | Layout | Na tela (título e gráfico) | Fala`. Regras:
   - Tempo em segundos com decimal e vírgula ("4,7 a 6,7"). Nunca "9:38", que mistura minuto e centésimo.
   - A fala vem da transcrição, repartida pelo meio de cada palavra (script abaixo). Cada linha mostra o que é dito naquele plano.
   - A legenda que se repete em todos os planos (por exemplo, uma palavra por vez) vai uma vez no cabeçalho, com as exceções. Não escrever "igual à fala" em cada linha.
   - Acima da tabela, uma linha "Estrutura em fases" com os planos e o tempo de cada fase, por exemplo `Gancho: 1 a 2 (0,0 a 6,7 s) | Passo 1: 3 a 7 (...)`.
   - Vídeo sem cortes duros (motion puro): usar um beat por linha, com os tempos do `scdet` em limiar baixo.
   - Abaixo da tabela, "O que a tabela mostra" (observações) e "Limites".
6. **Cruzar com a transcrição.** Para cada tipo de plano, listar o que está sendo dito. A regra de uso (por exemplo "plano fechado quando a fala não tem o que mostrar") sai desse cruzamento e entra na ficha como hipótese.
7. **Procurar estrutura repetida** (um mapa de passos, um título fixo por etapa, uma chamada que volta) e contar quantas vezes aparece e em que tempos.
8. **Escrever `ficha.md`** com a tabela "Na referência" e "No nosso vídeo" (ritmo, gancho, texto na tela, onde fica o texto, legenda, cores, movimento, telas e imagens, som, final) e um `teste/resultado.md` com as medições e os limites.
9. **Aplicar ao projeto só como proposta.** Perguntar o que ficou fraco, não editar.

## Comandos

```bash
# folhas: 24 quadros por imagem, 2 quadros por segundo
ffmpeg -i REF.mp4 -vf "fps=2,scale=270:-1,tile=6x4" -q:v 4 teste/folha-%02d.jpg
# mudanças de cena candidatas
ffmpeg -i REF.mp4 -vf "scdet=t=12:s=1" -an -f null - 2> teste/scdet.log
grep -o "lavfi.scd.time: [0-9.]*" teste/scdet.log | awk '{print $2}' > teste/candidatos-scdet.txt
# loudness, pausas e espectrograma
ffmpeg -i REF.mp4 -af ebur128=peak=true -f null - 2>&1 | tail -14
ffmpeg -i REF.mp4 -af silencedetect=n=-35dB:d=0.4 -f null - 2>&1 | grep silence
ffmpeg -i REF.mp4 -lavfi "showspectrumpic=s=1600x600:legend=1" teste/espectrograma.png
# transcrição (português: --model large-v3 --language pt)
npx hyperframes transcribe REF.mp4
# fala por plano (fala.json tem "palavras" com p, i, f; candidatos-scdet.txt tem um tempo por linha)
python3 -I -c "
import json
d=json.load(open('fala.json'))
c=[0.0]+[float(x) for x in open('teste/candidatos-scdet.txt').read().split()]+[d['duracao']]
for n,(a,b) in enumerate(zip(c,c[1:]),1):
    print(n, f'{a:.1f}-{b:.1f}', ' '.join(w['p'] for w in d['palavras'] if a<=(w['i']+w['f'])/2<b))
"
# conferir o tempo exato de um corte (a folha pode mostrar o corte um quadro de folha antes ou depois)
ffmpeg -ss T_MENOS_0.5 -t 1 -i REF.mp4 -vf "fps=10,scale=180:-1,drawtext=text='%{pts\\:hms}':x=5:y=5:fontcolor=yellow:fontsize=20,tile=10x1" -frames:v 1 teste/corte.png
```
O `-ss` zera o relógio do quadro: o tempo real é `T_MENOS_0.5` mais o carimbo desenhado.

## Regras

- **Observação, candidato e hipótese ficam separados.** Mudança do `scdet` é candidata até ser conferida na folha. Motivo de o vídeo ter funcionado é hipótese, e só se compara desempenho com outros vídeos do mesmo perfil.
- **Limites que sempre entram na ficha:** áudio não ouvido (espectrograma da mixagem não separa voz, trilha e efeitos), cortes dentro de um mesmo layout que o detector não vê, retenção e alcance não públicos.
- **Vídeo sem apresentador não tem medida de rosto.** Pular essa etapa e dizer na ficha.
- **Medida visual se diz visual.** Tamanho de rosto ou zoom estimado olhando a imagem não é medida de detector.
- **Não copiar.** A ficha guarda ritmo, estrutura e regra de uso. Títulos, textos, números, falas, marcas, sons e gráficos da referência não viram material do projeto.
- **Dependências:** ffmpeg e HyperFrames já instalados. O `rea-video` é opcional, só para uma segunda lista de cortes. Não instalar skills de terceiros sem revisar antes.
- **Pasta de estilo reutilizável.** Se a ficha servir a mais de um vídeo, copiar `ficha.md` e `prints/` para a pasta geral de estilos e dizer onde ficou.

5d. **Separar por motion, não só por layout.** Um plano de layout pode ter vários motions (na 03, o plano de 10,6 s tem 3). Para achar os motions: `scdet` global em t=3 a 5; `scdet` só na região do gráfico (`crop=1080:900:0:60,scdet=t=4`); subtrair os cortes de layout já conhecidos; conferir cada candidato em par de quadros antes e depois (descartar o que é só o apresentador mexendo); completar dissolvências e entradas lentas pela leitura das folhas. A tabela vira uma linha por motion, com id de beat (3a, 3b, 3c) e coluna "Origem do tempo": "scdet" (preciso) ou "folha, ±0,5 s".

5e. **Motion puro e vídeo com apresentador.** Sem apresentador (01), troque a coluna "Layout" por "Bloco" (parte do roteiro). Com apresentador e cortes de câmera (02), use "Enquadramento" e um beat por corte, com letras para entradas e saídas de título no mesmo plano. Na 02 o `scdet` em t=5 achou mais cortes que t=12, mas também falsos (mão passando na lente, pessoa andando, título borrando para nítido); confira todo candidato em par de quadros (0,06 s antes e 0,03 s depois) antes de aceitar.

## O que ainda falta testar

- Medir tamanho de rosto com o detector YuNet que o rea-video baixou (`~/.cache/rea-video/models/face_detection_yunet_2023mar.onnx`). Precisa de OpenCV (`cv2.FaceDetectorYN`), que não está instalado; opção: `uv run --with opencv-python-headless`. Ainda não testado.
- Folhas densas (10 quadros por segundo) nos momentos de gráfico, para registrar curva e duração de cada entrada animada.
- Um passo de escuta com quem aprova para trilha e efeitos.
