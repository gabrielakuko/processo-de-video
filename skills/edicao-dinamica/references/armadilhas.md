# Armadilhas de montagem (leia ao construir e revisar)

## Tela

- No modo dividido, o painel de cima nunca fica vazio: algo visível do começo ao fim do beat, mesmo que o evento principal só dispare mais adiante.
- Legenda não cai sobre o queixo. Nos beats divididos, ela atravessa a linha da divisória e a ilustração termina acima dela. No quadro cheio, a base fica em y≈1290 (1080×1920). A troca de posição é corte seco na mudança de modo.
- A última cena precisa de cerca de 2 s de leitura depois da última palavra, antes do logo.
- Logo só no fundo em que ele funciona, sem recolorir nem esticar. Para animar letra a letra, peça o SVG completo.
- Sem flash branco de um quadro só nem alternância claro e escuro mais de 3 vezes por segundo.
- Pedido de "mais criativo, mais texturas": camadas (brilho, vinheta, grade, grão por `feTurbulence` em data URI, formas grandes, anéis) em vez de uma forma só.

## HyperFrames e GSAP

- O áudio precisa de `data-duration` com a duração real, senão o lint acusa `duplicate_audio_track` em massa.
- SFX que se sobrepõem na mesma `data-track-index` dão `duplicate_audio_track`: dê uma faixa própria ao som longo.
- `tl.set(...)` na posição 0 não renderiza com o playhead em 0: passe o estado inicial para CSS ou `fromTo`.
- O GSAP puro não tem `Easing.bezier`: escreva a curva como função pura do progresso.
- Regras CSS de mesma especificidade se sobrescrevem sem o `check` avisar. Só o snapshot mostra.
- Formas que começam invisíveis com `fromTo` aparecem antes da hora sem `immediateRender: false`.
- Em peças de SVG que montam um símbolo, `svgOrigin` pode quebrar o estado final: use `transformOrigin: "50% 50%"`.
- Vários `<img>` do mesmo arquivo dão `duplicate_media_discovery_risk`: use `div` com `background-image`.
- `scaleX` no CSS de um elemento animado pelo GSAP dá `gsap_css_transform_conflict`: use `tl.fromTo`.
- `hyperframes render` sem `--fps` vira 30 qps. Um master a 23,976 repete 1 quadro em 5: passe `--fps 24000/1001`.
- O `init` não aceita pasta com conteúdo: crie o scaffold numa pasta temporária e traga os arquivos. Deixe o GSAP em `assets/vendor/` para não depender de CDN.

## Corte e áudio

- O `mixar_voz_trilha_sfx.py` ignora o `data-duration` dos SFX: apare o som no ffmpeg antes de pôr no HTML.
- Troca de plano fora de uma emenda de áudio gera tranco de 1 a 3 quadros.
- O tempo por palavra do Whisper atrasa no fim da frase. Corrija por medida no envelope do som.
- Sugestão de agente que muda a fala nunca é aplicada sem aprovação. Peça uma seção `[ALTERA O CORTE]`.

Pronto quando: a ilustração corresponde à fala, o evento cai no momento certo, o texto é legível no celular, o rosto não está cortado, e não há áudio duplicado, reinício, flash nem máscara cobrindo o que não devia.
