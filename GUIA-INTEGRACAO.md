# Muse + GitHub trabalhando juntos — ROBÔ CAUÃ

Caua, é assim que a gente trabalha junto agora: **eu preparo, o GitHub gera,
eu baixo e te entrego.** Você só manda o produto e aprova.

Repositório: https://github.com/ragnarmartinez31-ui/Robo-videos

## Quem faz o quê

**Você (Caua)**
- Manda o produto aqui no Muse: link, foto ou print do anúncio.
- Coloca seu link oficial de conversão na hora de postar.
- Aprova ou recusa o vídeo antes de postar.

**Eu (Muse)**
- Escrevo a **fala** humanizada (voz de amiga, sem inventar uso ou resultado).
- Escrevo a **legenda + hashtags** prontas pra copiar.
- Escrevo o **prompt** completo do vídeo (pra gerar a versão com modelo quando quiser).
- Salvo a **foto real** do produto na pasta `fotos/`.
- Monto o `produtos.json` com tudo isso e **subo pro GitHub**.
- Depois que o GitHub gera, **baixo os vídeos e te entrego** aqui.

**GitHub (robô)**
- Recebe `produtos.json` + `fotos/` e gera um MP4 por produto:
  vertical 9:16, 1080x1920, 15 segundos, 4 cenas
  (ACHADINHO → preço → nota/vendidos → COMENTA QUERO),
  com narração em português e texto grande na tela.
- Roda sozinho quando eu subo produto novo, todo dia de manhã
  (por volta das 8h) e quando você apertar **Run workflow** na aba Actions.
- Guarda os vídeos prontos em **Artifacts → videos-prontos** por 7 dias.

## O fluxo, passo a passo

1. Você manda o produto aqui (link/foto/print).
2. Eu preparo: foto em `fotos/`, fala, legenda, hashtags e prompt,
   tudo dentro do `produtos.json`.
3. Eu subo esses arquivos no repositório `Robo-videos`.
4. O GitHub Actions percebe os arquivos novos e gera os vídeos sozinho.
   Quantos produtos tiver no `produtos.json`, tantos vídeos saem —
   **sem depender do meu limite semanal de vídeo**.
5. Eu baixo o `videos-prontos`, confiro e te mando os MP4 aqui.
6. Você aprova, coloca seu link oficial e posta nas contas da Bela Monteiro.

## Formato do produtos.json (o que eu mando pro GitHub)

Cada produto é um bloco com estes campos:

| Campo | O que é |
|---|---|
| `nome` | Nome real do produto |
| `preco_anterior` | Preço riscado (vazio se não tiver) |
| `preco_atual` | Preço atual do anúncio |
| `nota` | Avaliação (vazio se não confirmada) |
| `vendidos` | Ex.: `"10 mil+"` (vazio se não confirmado) |
| `foto` | Caminho da foto, ex.: `"fotos/vestido-lenco-preto.jpg"` |
| `fala` | Narração humanizada pronta, escrita pelo Muse |
| `legenda` | Legenda pronta pra postar |
| `hashtags` | Hashtags do produto |
| `prompt` | Prompt completo do vídeo com modelo, pra outra ferramenta |

Regras que valem sempre:
- **Nada inventado.** Campo vazio fica fora do vídeo e da fala.
  Sem nota confirmada, o vídeo não fala nota. Sem vendido, não fala vendido.
- Se `fala`, `legenda` ou `prompt` vierem vazios, o robô gera automático
  só com os fatos do JSON. Se vierem prontos (o normal, eu mando prontos),
  ele usa exatamente o que eu escrevi.
- Um produto com erro não trava os outros: o robô pula e segue.
- Seu código de afiliado é 18348451149, mas link montado na mão com
  `?af_lid=` pode não creditar. Quem credita é o **link oficial**
  que você gera no app da Shopee e coloca manualmente.

## Limites honestos (pra não ter surpresa)

- **Não é ilimitado de verdade, mas é muito folgado.** O GitHub Actions
  grátis tem limite de minutos por mês em repositório **privado**
  (plano gratuito: 2.000 minutos/mês). Em repositório **público**, como o
  `Robo-videos` está hoje, os minutos são bem mais folgados.
  Cada rodada com vários produtos leva poucos minutos, então dá pra gerar
  muitos vídeos por dia sem chegar perto do teto. Se um dia o repositório
  virar privado, a conta muda — aí a gente controla a quantidade.
- **O vídeo do GitHub é foto com movimento** (zoom, tremidinha, texto e
  narração), não é a modelo loira se mexendo igual aos vídeos que eu gero
  aqui. A versão com modelo continua saindo daqui quando meu limite libera,
  usando o `prompt` que já vai pronto em cada produto.
- **Narração é voz do gTTS** (Google), em português, tom neutro de leitura —
  não é voz de pessoa gravando. Se a voz falhar numa rodada, o vídeo sai
  com trilha silenciosa e o texto vai no `narracao.txt` pra colar no CapCut
  (Texto pra Fala).
- **Música:** se subir um `musica.mp3` na raiz do repositório, ela entra
  baixinho atrás da voz em todos os vídeos.
- Os vídeos ficam guardados no GitHub por **7 dias**. Eu baixo e te entrego,
  então não precisa correr — mas não deixa pra baixar depois de uma semana.
- Nada é postado sozinho. Postagem continua só com sua aprovação,
  nas contas certas (Shopee Video, Instagram @belamonteiro.oficial,
  Facebook bellamonteiro.oficial).

## Pra começar

Me manda o próximo produto (link, foto ou print) que eu já preparo
fala, legenda, prompt e foto, subo no GitHub e te trago o vídeo pronto.
