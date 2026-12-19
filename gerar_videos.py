#!/usr/bin/env python3
"""
ROBÔ CAUÃ — Vídeos grátis no GitHub Actions
Monta MP4 vertical 9:16 (1080x1920), 15 segundos, 4 cenas:
  0-3s   ACHADINHO (zoom in)
  3-8s   preço      (zoom out)
  8-12s  nota/vendidos (tremidinha de celular)
  12-15s COMENTA QUERO (fundo laranja)

Os produtos vêm do produtos.json. Na integração Muse + GitHub, o Muse
prepara cada produto completo: nome, preços, nota, vendidos, foto (em fotos/),
fala (narração humanizada pronta), legenda, hashtags e prompt de vídeo.
Se fala/legenda/prompt vierem prontos, o robô usa exatamente eles; se
vierem vazios, gera automático só com os fatos do JSON.
O robô NÃO inventa produto, preço, nota nem vendido: campo vazio fica fora do vídeo.
Foto: pode ser link (https://...) ou arquivo na pasta fotos/.
Narração: voz em português (gTTS). Se a voz falhar, o vídeo sai com trilha
silenciosa e o texto da narração vai no narracao.txt pra colar no CapCut.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import unicodedata
import urllib.request
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

RAIZ = Path(__file__).resolve().parent
SAIDA = RAIZ / "saida"
LARGURA, ALTURA = 1080, 1920
FPS = 30
CODIGO_AFILIADO = "18348451149"

FONTES = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
]


def fonte(tamanho):
    for caminho in FONTES:
        if os.path.exists(caminho):
            return ImageFont.truetype(caminho, tamanho)
    return ImageFont.load_default()


def slug(texto):
    texto = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-zA-Z0-9]+", "-", texto).strip("-").lower()[:50] or "produto"


def preco_txt(valor):
    if valor in (None, "", 0):
        return ""
    if isinstance(valor, (int, float)):
        return "R$ " + f"{valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return str(valor)


# ---------------------------------------------------------------- foto
def baixar_foto(produto, pasta):
    """Retorna caminho da foto ou None (aí entra imagem simples com o nome)."""
    foto = (produto.get("foto") or "").strip()
    if not foto:
        return None
    if foto.startswith("http://") or foto.startswith("https://"):
        destino = pasta / "foto-original.jpg"
        try:
            req = urllib.request.Request(foto, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=30) as r, open(destino, "wb") as f:
                shutil.copyfileobj(r, f)
            Image.open(destino).verify()
            return destino
        except Exception as e:
            print(f"  ! não consegui baixar a foto ({e}); uso imagem simples")
            return None
    caminho = RAIZ / foto
    if caminho.exists():
        return caminho
    print(f"  ! foto não encontrada: {foto}; uso imagem simples")
    return None


def imagem_base(produto, foto_path):
    """Fundo 1080x1920: foto desfocada atrás + foto nítida no meio."""
    if foto_path:
        foto = Image.open(foto_path).convert("RGB")
        fundo = foto.copy()
        escala = max(LARGURA / fundo.width, ALTURA / fundo.height)
        fundo = fundo.resize((int(fundo.width * escala) + 1, int(fundo.height * escala) + 1))
        x = (fundo.width - LARGURA) // 2
        y = (fundo.height - ALTURA) // 2
        fundo = fundo.crop((x, y, x + LARGURA, y + ALTURA)).filter(ImageFilter.GaussianBlur(40))
        fundo = Image.blend(fundo, Image.new("RGB", fundo.size, (0, 0, 0)), 0.25)
        # foto nítida ocupando a largura, no centro
        escala = LARGURA / foto.width
        nova_altura = int(foto.height * escala)
        if nova_altura > 1300:
            escala = 1300 / foto.height
            foto = foto.resize((int(foto.width * escala), 1300))
        else:
            foto = foto.resize((LARGURA, nova_altura))
        fundo.paste(foto, ((LARGURA - foto.width) // 2, (ALTURA - foto.height) // 2 - 120))
        return fundo
    # Sem foto: fundo laranja Shopee com o nome do produto (nada inventado)
    img = Image.new("RGB", (LARGURA, ALTURA), (238, 77, 45))
    d = ImageDraw.Draw(img)
    escrever_centralizado(d, produto.get("nome", "Produto"), 90, 760, (255, 255, 255))
    escrever_centralizado(d, "(coloque a foto real no produtos.json)", 44, 1180, (255, 230, 220))
    return img


def quebrar_texto(d, texto, fnt, largura_max):
    linhas, atual = [], ""
    for palavra in texto.split():
        teste = (atual + " " + palavra).strip()
        if d.textlength(teste, font=fnt) <= largura_max or not atual:
            atual = teste
        else:
            linhas.append(atual)
            atual = palavra
    if atual:
        linhas.append(atual)
    return linhas


def escrever_centralizado(d, texto, tamanho, y, cor=(255, 255, 255), largura_max=960):
    fnt = fonte(tamanho)
    for linha in quebrar_texto(d, texto, fnt, largura_max):
        largura = d.textlength(linha, font=fnt)
        d.text(((LARGURA - largura) / 2, y), linha, font=fnt, fill=cor,
               stroke_width=max(2, tamanho // 18), stroke_fill=(0, 0, 0))
        y += int(tamanho * 1.25)
    return y


def cena_com_texto(base, texto_grande, texto_menor=""):
    img = base.copy()
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([0, ALTURA - 600, LARGURA, ALTURA], fill=(0, 0, 0, 110))
    # encolhe a fonte até o texto grande caber em no máximo 3 linhas
    tamanho = 96
    while tamanho > 56 and len(quebrar_texto(d, texto_grande, fonte(tamanho), 960)) > 3:
        tamanho -= 8
    y = escrever_centralizado(d, texto_grande, tamanho, ALTURA - 570)
    if texto_menor:
        tamanho_menor = 58
        while tamanho_menor > 40 and len(quebrar_texto(d, texto_menor, fonte(tamanho_menor), 960)) > 2:
            tamanho_menor -= 6
        escrever_centralizado(d, texto_menor, tamanho_menor, min(y + 8, ALTURA - 170),
                              (255, 220, 130))
    return img


def cena_final():
    img = Image.new("RGB", (LARGURA, ALTURA), (238, 77, 45))
    d = ImageDraw.Draw(img)
    escrever_centralizado(d, "COMENTA", 150, 700)
    escrever_centralizado(d, "QUERO!", 190, 900)
    escrever_centralizado(d, "que eu te mando o link", 58, 1180, (255, 235, 225))
    return img


# ---------------------------------------------------------------- textos
def montar_textos(p):
    nome = p.get("nome", "esse achadinho")
    preco = preco_txt(p.get("preco_atual"))
    anterior = preco_txt(p.get("preco_anterior"))
    nota = p.get("nota")
    vendidos = p.get("vendidos")

    # Fala pronta do Muse tem prioridade ("fala" é o nome novo;
    # "narracao" continua aceito por compatibilidade).
    # Sem fala pronta, gera humanizada só com fato do produtos.json,
    # sem inventar uso, compra ou resultado.
    fala_pronta = (p.get("fala") or p.get("narracao") or "").strip()
    if fala_pronta:
        narracao = fala_pronta
    else:
        partes = [f"Gente, olha esse achadinho: {nome}."]
        if anterior and preco:
            partes.append(f"Era {anterior}, agora tá {preco}.")
        elif preco:
            partes.append(f"Tá por {preco}, sério.")
        prova = []
        if nota:
            prova.append(f"nota {str(nota).replace('.', ',')}")
        if vendidos:
            prova.append(f"{vendidos} vendidos")
        if prova:
            partes.append("E olha: " + " e ".join(prova) + ".")
        partes.append("Comenta QUERO que eu te mando o link.")
        narracao = " ".join(partes)

    hashtags = (p.get("hashtags") or "").strip()
    if (p.get("legenda") or "").strip():
        legenda = p["legenda"].strip()
        # Se o Muse mandou hashtags separadas e elas ainda não estão
        # na legenda, junta no fim (sem duplicar).
        if hashtags and hashtags not in legenda:
            legenda = legenda + "\n" + hashtags
    else:
        hashtags = hashtags or "#achadinhosshopee #shopee #promocao"
        linha_preco = f" por {preco}" if preco else ""
        legenda = f"Gente, olha esse achadinho 😱 {nome}{linha_preco}. Comenta QUERO que eu te mando o link 👇\n{hashtags}"

    # Prompt pronto do Muse tem prioridade; senão monta o padrão humanizado.
    if (p.get("prompt") or "").strip():
        return narracao, legenda, p["prompt"].strip()

    prompt = (
        f"Vídeo vertical 9:16, 15 segundos, mulher adulta brasileira em casa real, "
        f"luz natural de janela, câmera de celular na mão com tremidinha leve, pele real, "
        f"mãos naturais sem dedo a mais. Ela mostra {nome} de perto, gira o produto "
        f"devagar e olha pra ele, não fica encarando a câmera. Produto fiel à foto de "
        f"referência, sem texto inventado na tela, sem marca d'água. "
        f"Narração em português brasileiro, voz de amiga falando no WhatsApp, com pausas "
        f"naturais: \"{narracao}\" "
        f"Sem promessa de resultado, sem dizer que comprou ou usou se não aconteceu."
    )
    return narracao, legenda, prompt


# ---------------------------------------------------------------- áudio
def gerar_narracao(texto, pasta):
    """Tenta gTTS (voz PT-BR). Se falhar, retorna None e o vídeo sai mudo."""
    destino = pasta / "narracao.mp3"
    try:
        from gtts import gTTS
        gTTS(texto, lang="pt", tld="com.br").save(str(destino))
        if destino.exists() and destino.stat().st_size > 1000:
            return destino
    except Exception as e:
        print(f"  ! voz falhou ({e}); vídeo sai com trilha silenciosa")
    return None


# ---------------------------------------------------------------- vídeo
def rodar(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(r.stderr[-1500:])


def montar_video(cenas, audio_path, destino, pasta):
    """cenas: lista de (png, segundos, efeito)"""
    entradas, filtros = [], []
    for i, (png, segundos, efeito) in enumerate(cenas):
        entradas += ["-loop", "1", "-t", str(segundos), "-i", str(png)]
        quadros = int(segundos * FPS)
        if efeito == "zoom_in":
            z = f"zoompan=z='min(zoom+0.0012,1.12)':d={quadros}:s={LARGURA}x{ALTURA}:fps={FPS}"
        elif efeito == "zoom_out":
            z = f"zoompan=z='if(eq(on,1),1.12,max(zoom-0.0012,1.0))':d={quadros}:s={LARGURA}x{ALTURA}:fps={FPS}"
        elif efeito == "tremidinha":
            z = (f"crop={LARGURA-24}:{ALTURA-24}:x='12+6*sin(2*PI*t*2)':y='12+6*cos(2*PI*t*1.7)',"
                 f"scale={LARGURA}:{ALTURA}")
        else:
            z = f"scale={LARGURA}:{ALTURA}"
        filtros.append(f"[{i}:v]{z},setsar=1[v{i}]")
    n = len(cenas)
    filtros.append("".join(f"[v{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=0[vout]")

    musica = RAIZ / "musica.mp3"
    cmd = ["ffmpeg", "-y", *entradas]
    if audio_path:
        cmd += ["-i", str(audio_path)]
        idx_audio = n
        if musica.exists():
            cmd += ["-stream_loop", "-1", "-i", str(musica)]
            filtros.append(f"[{idx_audio}:a]apad,atrim=0:15[voz]")
            filtros.append(f"[{idx_audio+1}:a]volume=0.12,atrim=0:15[trilha]")
            filtros.append("[voz][trilha]amix=inputs=2:duration=first[aout]")
        else:
            filtros.append(f"[{idx_audio}:a]apad,atrim=0:15[aout]")
    else:
        cmd += ["-f", "lavfi", "-t", "15", "-i", "anullsrc=channel_layout=stereo:sample_rate=44100"]
        filtros.append(f"[{n}:a]atrim=0:15[aout]")

    cmd += ["-filter_complex", ";".join(filtros),
            "-map", "[vout]", "-map", "[aout]",
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", str(FPS),
            "-c:a", "aac", "-b:a", "128k", "-t", "15",
            "-movflags", "+faststart", str(destino)]
    rodar(cmd)


def processar(produto, indice):
    nome = produto.get("nome") or f"produto-{indice}"
    pasta = SAIDA / f"{indice:02d}-{slug(nome)}"
    pasta.mkdir(parents=True, exist_ok=True)
    print(f"Produto {indice}: {nome}")

    foto = baixar_foto(produto, pasta)
    base = imagem_base(produto, foto)

    preco = preco_txt(produto.get("preco_atual"))
    anterior = preco_txt(produto.get("preco_anterior"))
    if anterior and preco:
        texto_preco, menor_preco = f"DE {anterior}", f"POR {preco}!"
    elif preco:
        texto_preco, menor_preco = preco, "confere lá"
    else:
        texto_preco, menor_preco = "OLHA O PREÇO", "no anúncio"

    prova = []
    if produto.get("nota"):
        prova.append(f"{str(produto['nota']).replace('.', ',')} ⭐")
    if produto.get("vendidos"):
        prova.append(f"{produto['vendidos']} vendidos")
    texto_prova = " | ".join(prova) if prova else "CONFERE AS AVALIAÇÕES"

    imagens = [
        (cena_com_texto(base, "GENTE, OLHA ESSE ACHADINHO!", nome[:70]), 3, "zoom_in"),
        (cena_com_texto(base, texto_preco, menor_preco), 5, "zoom_out"),
        (cena_com_texto(base, texto_prova, "corre pra conferir"), 4, "tremidinha"),
        (cena_final(), 3, "parado"),
    ]
    cenas = []
    for i, (img, segundos, efeito) in enumerate(imagens, 1):
        caminho = pasta / f"cena{i}.png"
        img.save(caminho)
        cenas.append((caminho, segundos, efeito))

    narracao, legenda, prompt = montar_textos(produto)
    (pasta / "narracao.txt").write_text(narracao + "\n", encoding="utf-8")
    (pasta / "legenda.txt").write_text(legenda + "\n", encoding="utf-8")
    (pasta / "prompt.txt").write_text(prompt + "\n", encoding="utf-8")

    audio = gerar_narracao(narracao, pasta)
    video = pasta / "video.mp4"
    montar_video(cenas, audio, video, pasta)
    print(f"  ✔ vídeo pronto: {video.relative_to(RAIZ)}"
          + ("" if audio else " (sem voz — cole o narracao.txt no CapCut)"))
    return video


def main():
    arquivo = RAIZ / "produtos.json"
    if not arquivo.exists():
        print("Não achei o produtos.json. Crie ele com seus produtos reais.")
        return 1
    produtos = json.loads(arquivo.read_text(encoding="utf-8"))
    if isinstance(produtos, dict):
        produtos = produtos.get("produtos", [])
    if not produtos:
        print("produtos.json está vazio. Coloque pelo menos 1 produto.")
        return 1

    SAIDA.mkdir(exist_ok=True)
    prontos, falhas = [], []
    for i, produto in enumerate(produtos, 1):
        try:
            prontos.append(str(processar(produto, i).relative_to(RAIZ)))
        except Exception as e:
            print(f"  ✘ produto {i} falhou, pulando pro próximo: {e}")
            falhas.append(f"produto {i}: {e}")

    resumo = [
        "ROBÔ CAUÃ — resumo da rodada",
        f"Vídeos prontos: {len(prontos)}",
        *[f"  - {v}" for v in prontos],
        f"Falhas: {len(falhas)}",
        *[f"  - {f}" for f in falhas],
        "",
        f"Código de afiliado do Cauã: {CODIGO_AFILIADO}",
        "Aviso: link montado na mão com ?af_lid= pode NÃO creditar comissão.",
        "Use o link oficial gerado no app/portal da Shopee em cada postagem.",
    ]
    (SAIDA / "resumo.txt").write_text("\n".join(resumo) + "\n", encoding="utf-8")
    print("\n".join(resumo))
    return 0 if prontos else 1


if __name__ == "__main__":
    sys.exit(main())
