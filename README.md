# ROBÔ CAUÃ — Vídeos grátis no GitHub Actions

> **Integração Muse + GitHub:** o Muse prepara foto, fala, legenda,
> hashtags e prompt de cada produto, sobe no GitHub, o robô gera os vídeos
> e o Muse baixa e entrega. Leia o **GUIA-INTEGRACAO.md**.

Robô que monta vídeo vertical **9:16 (1080x1920), 15 segundos, 4 cenas**,
com foto do produto, zoom, tremidinha de celular, texto grande,
narração em português e legenda pronta. Roda **grátis** no GitHub Actions.

**Sendo honesto:** ele monta o vídeo com a **foto do produto e movimento**
(zoom/tremidinha) + narração. Ele **não** gera a modelo loira se mexendo
igual aos vídeos feitos no Muse. Em troca: é grátis, roda todo dia sozinho
e não depende de limite de ninguém.

## Como colocar pra rodar (pelo celular)

1. Crie uma conta grátis em **github.com** (se ainda não tiver).
2. Toque em **+ → New repository**. Dê um nome, por exemplo `robo-videos`.
   Pode deixar **Public** (repositório público tem Actions grátis sem limite
   prático pra esse uso). Toque em **Create repository**.
3. Na página do repositório, toque em **uploading an existing file**
   (ou **Add file → Upload files**).
4. Suba **todos os arquivos desta pasta**, incluindo a pasta escondida
   `.github` (é ela que faz o robô rodar sozinho). Se o celular não deixar
   subir pasta, crie o arquivo na mão: **Add file → Create new file**,
   nome `.github/workflows/gerar-videos.yml`, e cole o conteúdo dele.
5. Toque em **Commit changes**.
6. Abra a aba **Actions** do repositório. Se aparecer um aviso, toque em
   **I understand my workflows, enable them**.
7. Toque em **Gerar vídeos do ROBÔ CAUÃ → Run workflow → Run workflow**.
8. Espere terminar (bolinha verde ✔). Toque na rodada e baixe o
   **artifact `videos-prontos`** — dentro dele estão os MP4, legenda,
   narração e prompt de cada produto.
9. Pronto: poste o vídeo com a legenda do `legenda.txt` e o **seu link
   oficial** gerado no app da Shopee.

Depois disso ele também roda **sozinho todo dia por volta das 8h da manhã**
(horário do Brasil; o GitHub pode atrasar alguns minutos). É só abrir a aba
Actions e baixar o artifact do dia. Os artifacts ficam guardados por 7 dias.

## Como trocar pelos seus produtos reais

Edite o arquivo **`produtos.json`** no GitHub (toque no arquivo → lápis ✏️).
Cada produto é um bloco assim:

```json
{
  "nome": "Nome real do produto",
  "preco_anterior": 59.90,
  "preco_atual": 29.90,
  "nota": 4.9,
  "vendidos": "10 mil+",
  "foto": "https://link-da-foto-do-anuncio.jpg",
  "hashtags": "#achadinhosshopee #beleza"
}
```

- Copie nome, preço, nota e vendidos **do anúncio real**. Não invente:
  campo que você não sabe, deixe vazio (`""`) que o robô tira do vídeo.
- **foto**: cole o link da foto do anúncio, ou suba a foto na pasta
  `fotos/` do repositório e escreva `"foto": "fotos/nome-da-foto.jpg"`.
- Quer narração ou legenda do seu jeito? Adicione `"narracao": "..."` ou
  `"legenda": "..."` no bloco. Sem isso, o robô escreve sozinho, falando
  como amiga e só com os fatos que você colocou.
- Música de fundo (opcional): suba um arquivo chamado **`musica.mp3`** na
  raiz do repositório que ele entra baixinho atrás da narração.
- Pode colocar quantos produtos quiser na lista. Se um falhar, o robô pula
  pro próximo e avisa no `resumo.txt`.

## Avisos importantes

- Seu código de afiliado é **18348451149**, mas link montado na mão com
  `?af_lid=` pode **não creditar** comissão. Use sempre o **link oficial**
  gerado no app/portal da Shopee em cada postagem.
- A voz da narração é automática (gTTS, português do Brasil). Se um dia ela
  falhar, o vídeo sai com trilha silenciosa e o texto vai no `narracao.txt`
  pra você colar no CapCut (Texto pra Fala).
- Marque o conteúdo como gerado por IA ao postar, quando a plataforma pedir.
- Repositório **privado** também funciona, mas tem cota mensal grátis de
  minutos do Actions; público é o caminho sem preocupação pra esse robô.

## O que tem em cada pasta

- `.github/workflows/gerar-videos.yml` — o robô automático do GitHub
- `gerar_videos.py` — o programa que monta os vídeos
- `produtos.json` — seus produtos (começa com 2 exemplos, troque pelos reais)
- `requirements.txt` — lista do que o GitHub instala sozinho
- `saida/` — onde os vídeos prontos aparecem (no artifact pra baixar)
