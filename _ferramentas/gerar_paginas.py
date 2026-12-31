"""gerar_paginas.py · gera as páginas do nud-lab a partir de uma página-modelo só (`_modelo.html`)
dos posts da pasta `_posts/` (um arquivo por post), das sessões (`_sessoes/`) e das publicações (`_publicacoes/`).

Cada capítulo vira uma pasta com o seu index.html (/diario/, /metodo/, /publicacoes/, /antenor/, /nudfm/, /noa/, /sobre/),
pro Google enxergar cada um. Por fora o site continua igual: o menu troca o conteúdo sem recarregar, só que o
endereço é de verdade (sem #). Os links antigos com # são levados pro endereço novo.

Rodar (da raiz do repositório):  python _ferramentas/gerar_paginas.py
Muda o site? Mude o `_modelo.html` e rode de novo. Post novo? Crie um arquivo em `_posts/` e rode de novo.
Nunca edite os index.html gerados à mão. Só usa Python puro (nada pra instalar).

O formato de um post (`_posts/AAAA-MM-DD-titulo.md`):
    ---
    tipo: WHATEVER-LOG          (ou TARS-LOG, ou TEXTO)
    titulo: whatever-log 26/10/2026
    data: 2026-10-26            (ou com a hora, pra ordenar posts do mesmo dia: 2026-10-26 21:30)
    tags: wtr devlog
    origem:                     (opcional: o link do post original, se veio de outro lugar)
    ---
    o texto do post. parágrafo separado por linha em branco.
    **negrito**, *itálico*, [link](https://...), ![descrição da imagem](assets/posts/arquivo.webp)
    - item de lista

O formato de uma sessão do Antenor (`_sessoes/AAAA-MM-DD-sessao-NN.md`, lida como os posts):
    ---
    sessao: 02                  (obrigatório: o número da sessão)
    data: 2026-12-03            (obrigatório: AAAA-MM-DD)
    mundo: v12.2                (obrigatório: a versão do mundo)
    youtube: https://youtu.be/XXXXXXXXXXX   (opcional: o vídeo; aceita youtu.be/, watch?v=, live/, embed/;
                                 sem ele, a sessão mostra "a gravação entra aqui em breve")
    estreia: 2027-01-12         (opcional, só sem youtube: a data em que o vídeo sai; mostra "a gravação estreia em 12/01/2027")
    card: 002 | a casa por dentro           (opcional: número | título do card; a imagem é assets/antenor/card-002.webp)
    ---
    o corpo em markdown, igual ao dos posts (parágrafos, lista com '- ', **negrito**).
A página /antenor/ mostra as sessões da mais nova pra mais velha e, no fim, a grade dos cards (em ordem de número),
montada sozinha pelo campo `card` das sessões. Arquivo sem campo obrigatório, com link de vídeo que não é do
YouTube, ou com card sem imagem: o gerador RECUSA e diz o motivo.

COMO ACRESCENTAR UMA PUBLICAÇÃO (página /publicacoes/):
  1. crie o arquivo `_publicacoes/AAAA-MM-DD-nome-curto.md` (o nome-curto vira o endereço /publicacoes/#nome-curto):
    ---
    titulo: o título                    (obrigatório)
    data: 2026-09-17                    (obrigatório: a data original; a página ordena por ela, a mais nova em cima)
    tipo: texto                         (obrigatório: a etiqueta do bloco, ex.: texto, bench · DOI)
    resumo: uma ou duas frases.         (obrigatório)
    linkedin: https://lnkd.in/...       (opcional: vira "no LinkedIn")
    zenodo: https://zenodo.org/...      (opcional: vira "no Zenodo")
    doi: 10.5281/zenodo.000000          (opcional: aparece escrito)
    tags: devlog                        (opcional, só no texto aberto)
    origem: https://...                 (opcional: o post original, só no texto aberto)
    ---
    o texto inteiro (markdown ou HTML, como nos posts). Com texto, o bloco ganha o "ler aqui"; sem texto, só os links.
  2. rode o gerador. Arquivo sem campo obrigatório ou sem nada pra abrir: o gerador RECUSA e diz o motivo.

v0.5.1 · 30/12/2026 · o bloco das publicações é só texto (sai o campo imagem).
v0.5.0 · 30/12/2026 · o capítulo Publicações (os textos saem do diário) e o menu com o grupo Produções.
v0.4.1 · 30/12/2026 · o campo estreia: a data em que a gravação sai.
v0.4.0 · 30/12/2026 · o player do YouTube direto na sessão (sai o botão).
v0.3.0 · 07/12/2026 · o capítulo do Antenor, o "sobre mim" e o menu novo.
v0.2.0 · 25/10/2026 · tars (Claude), o thinker do NUD, com a autora.
"""
import glob, html, os, re

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ_REPO = os.path.dirname(AQUI)
SITE = "https://whatevertr.github.io/nud-lab/"
BASE_TITULO = "nud-lab · o caderno de laboratório da whatevertr"
PAGINAS = [  # (pasta, capítulo que abre, título)
    ("", "", BASE_TITULO),
    ("diario", "diario", "Diário de Bordo · nud-lab"),
    ("publicacoes", "publicacoes", "Publicações · nud-lab"),
    ("noa", "noa", "Noa · nud-lab"),
    ("nudfm", "nudfm", "NUD.FM · nud-lab"),
    ("antenor", "antenor", "Antenor · nud-lab"),
    ("metodo", "metodo", "Método humano-IA · nud-lab"),
    ("sobre", "sobre", "Sobre mim · nud-lab"),   # o endereço continua /sobre/ (o link antigo não quebra)
]


def inline(s):
    """O markdown de dentro da linha: imagem, link, negrito, itálico (o texto já vem escapado)."""
    s = re.sub(r"!\[([^\]]*)\]\(([^)\s]+)\)", r'<img src="\2" alt="\1" loading="lazy">', s)
    s = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", r'<a href="\2" target="_blank" rel="noopener noreferrer">\1</a>', s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"(?<![*\w])\*(?!\s)(.+?)(?<!\s)\*(?![*\w])", r"<i>\1</i>", s)
    return s


def markdown(texto):
    """Markdown simples: parágrafos, listas com '- ', e o que o inline() entende. HTML puro passa direto."""
    if texto.lstrip().startswith("<"):
        return texto.strip()
    saida = []
    for bloco in re.split(r"\n\s*\n", texto.strip()):
        linhas = [l.rstrip() for l in bloco.splitlines() if l.strip()]
        if linhas and all(l.lstrip().startswith("- ") for l in linhas):
            saida.append("<ul>" + "".join(f"<li>{inline(html.escape(l.lstrip()[2:]))}</li>" for l in linhas) + "</ul>")
        else:
            saida.append("<p>" + "<br>".join(inline(html.escape(l)) for l in linhas) + "</p>")
    return "".join(saida)


def ler_post(caminho):
    t = open(caminho, encoding="utf-8").read()
    m = re.match(r"---\n(.*?)\n---\n(.*)", t, re.S)
    if not m:
        raise SystemExit(f"RECUSADO: {os.path.basename(caminho)} não começa com o cabeçalho entre ---")
    cab = dict(l.split(":", 1) for l in m.group(1).splitlines() if ":" in l)
    cab = {k.strip(): v.strip() for k, v in cab.items()}
    for campo in ("tipo", "titulo", "data"):
        if not cab.get(campo):
            raise SystemExit(f"RECUSADO: {os.path.basename(caminho)} sem '{campo}' no cabeçalho")
    return cab, m.group(2)


def data_br(d):
    return f"{d[8:10]}/{d[5:7]}/{d[0:4]}"


def corpo_com_raiz(corpo):
    """O markdown do corpo, com o caminho das imagens de assets/ contado da raiz do site."""
    h = markdown(corpo).replace('src="assets/', 'src="__RAIZ__assets/')
    return re.sub(r'<img src="__RAIZ__assets/([^"]+)" alt="([^"]*)"(?! loading)', r'<img src="__RAIZ__assets/\1" alt="\2" loading="lazy"', h)


def nome_origem(origem):
    return "tumblr do NUD" if "nerdunitdescription" in origem else ("tumblr whatevertr" if "tumblr" in origem else "post original")


def link_fora(url, rotulo):
    return f'<a href="{html.escape(url)}" target="_blank" rel="noopener noreferrer">{rotulo} ↗</a>'


def cartao(cab, corpo):
    d = cab["data"][:10]   # a hora (se tiver) só serve pra ordenar
    corpo_html = corpo_com_raiz(corpo)
    tags = " ".join("#" + html.escape(x) for x in cab.get("tags", "").split()[:4])
    origem = cab.get("origem", "")
    pe_link = ""
    if origem:
        pe_link = link_fora(origem, "ver no " + nome_origem(origem))
    return (f'<article class="cartao" data-tipo="{html.escape(cab["tipo"])}"><div class="etq"><span>//{html.escape(cab["tipo"])}_</span><time datetime="{d}">{data_br(d)}</time></div>'
            f'<h3>{html.escape(cab["titulo"])}</h3><div class="post">{corpo_html}</div>'
            f'<div class="pe"><span class="tags">{tags}</span>{pe_link}</div></article>')


def video_embed(link, arquivo):
    """O link do YouTube (youtu.be, watch?v=, live/, embed/) vira o endereço do player sem cookies. Outro formato: recusa."""
    m = re.match(r"https?://(?:www\.|m\.)?(?:youtube\.com|youtube-nocookie\.com)/(?:watch\?(?:[^#\s]*&)?v=|live/|embed/)([A-Za-z0-9_-]{11})(?:[?&#][A-Za-z0-9_=&%.#-]*)?$", link) \
        or re.match(r"https?://youtu\.be/([A-Za-z0-9_-]{11})(?:[?&#][A-Za-z0-9_=&%.#-]*)?$", link)
    if not m:
        raise SystemExit(f"RECUSADO: {arquivo} tem um link de vídeo que não entendi: '{link}' (uso youtu.be/ID, youtube.com/watch?v=ID ou youtube.com/live/ID)")
    return "https://www.youtube-nocookie.com/embed/" + m.group(1)


def ler_sessao(caminho):
    arq = os.path.basename(caminho)
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}-sessao-\d{2,}\.md", arq):
        raise SystemExit(f"RECUSADO: {arq} não segue o nome AAAA-MM-DD-sessao-NN.md")
    t = open(caminho, encoding="utf-8").read()
    m = re.match(r"---\n(.*?)\n---\n(.*)", t, re.S)
    if not m:
        raise SystemExit(f"RECUSADO: {arq} não começa com o cabeçalho entre ---")
    cab = dict(l.split(":", 1) for l in m.group(1).splitlines() if ":" in l)
    cab = {k.strip(): v.strip() for k, v in cab.items()}
    for campo in ("sessao", "data", "mundo"):
        if not cab.get(campo):
            raise SystemExit(f"RECUSADO: {arq} sem '{campo}' no cabeçalho")
    if not re.fullmatch(r"\d{1,3}", cab["sessao"]):
        raise SystemExit(f"RECUSADO: {arq}: 'sessao' tem que ser um número (achei '{cab['sessao']}')")
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", cab["data"]):
        raise SystemExit(f"RECUSADO: {arq}: 'data' tem que ser AAAA-MM-DD (achei '{cab['data']}')")
    if not m.group(2).strip():
        raise SystemExit(f"RECUSADO: {arq} sem texto depois do cabeçalho")
    cab["sessao"] = f"{int(cab['sessao']):02d}"
    if cab.get("youtube"):
        cab["embed"] = video_embed(cab["youtube"], arq)
    if cab.get("estreia") and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", cab["estreia"]):
        raise SystemExit(f"RECUSADO: {arq}: 'estreia' tem que ser AAAA-MM-DD (achei '{cab['estreia']}')")
    if cab.get("card"):
        num, _, titulo = cab["card"].partition("|")
        num, titulo = num.strip(), titulo.strip()
        if not re.fullmatch(r"\d{3}", num):
            raise SystemExit(f"RECUSADO: {arq}: 'card' começa com o número de 3 dígitos (ex.: 002 | título); achei '{cab['card']}'")
        if not os.path.exists(os.path.join(RAIZ_REPO, "assets", "antenor", f"card-{num}.webp")):
            raise SystemExit(f"RECUSADO: {arq}: não existe assets/antenor/card-{num}.webp")
        cab["card_num"], cab["card_titulo"] = num, titulo
    return cab, m.group(2)


def sessao_html(cab, corpo):
    d = cab["data"]
    data_br = f"{d[8:10]}/{d[5:7]}/{d[0:4]}"
    n = cab["sessao"]
    if cab.get("embed"):
        # o player já na página, com a thumb do próprio YouTube. O endereço vai em data-src: o script do modelo o põe no src
        # quando o capítulo abre (com src direto, o navegador carrega o player mesmo escondido, em todas as páginas do site)
        video = (f'<div class="video"><iframe data-src="{html.escape(cab["embed"])}" title="gravação da sessão {n} do Antenor" loading="lazy" '
                 f'allow="accelerometer; encrypted-media; gyroscope; picture-in-picture; fullscreen" allowfullscreen '
                 f'referrerpolicy="strict-origin-when-cross-origin"></iframe></div>')
    elif cab.get("estreia"):
        e = cab["estreia"]
        video = f'<p class="emobra">a gravação estreia em {e[8:10]}/{e[5:7]}/{e[0:4]}</p>'
    else:
        video = '<p class="emobra">a gravação entra aqui em breve</p>'
    return (f'<article class="cartao sessao" id="sessao-{n}"><div class="etq"><span>//SESSÃO {n}_</span>'
            f'<span><time datetime="{d}">{data_br}</time> · mundo {html.escape(cab["mundo"])}</span></div>'
            f'{video}<div class="post">{markdown(corpo)}</div></article>')


def cards_html(sessoes):
    cards = sorted((c for c, _ in sessoes if c.get("card_num")), key=lambda c: c["card_num"])
    if not cards:
        return ""
    itens = []
    for c in cards:
        n, tit, s = c["card_num"], c["card_titulo"], c["sessao"]
        alt = f"Card de colecionador #{n} do Antenor, da sessão {s}" + (f": {tit}" if tit else "")
        itens.append(f'<li><a class="card" href="__RAIZ__assets/antenor/card-{n}.webp" data-card="{n}" aria-label="abrir o card #{n}, sessão {s}, em tamanho grande">'
                     f'<img src="__RAIZ__assets/antenor/card-{n}.webp" alt="{html.escape(alt)}" width="1080" height="1920" loading="lazy">'
                     f'<span class="leg">#{n} · sessão {s}</span></a></li>')
    return ('<section class="cards" aria-labelledby="cards-tit"><h3 id="cards-tit">cards de colecionador</h3>'
            '<ul class="grade-cards">' + "".join(itens) + "</ul></section>")


def ler_publicacao(caminho):
    arq = os.path.basename(caminho)
    nome = re.fullmatch(r"\d{4}-\d{2}-\d{2}-([a-z0-9]+(?:-[a-z0-9]+)*)\.md", arq)
    if not nome:
        raise SystemExit(f"RECUSADO: {arq} não segue o nome AAAA-MM-DD-nome-curto.md (minúsculas sem acento, com traço)")
    t = open(caminho, encoding="utf-8").read()
    m = re.match(r"---\n(.*?)\n---\n?(.*)", t, re.S)
    if not m:
        raise SystemExit(f"RECUSADO: {arq} não começa com o cabeçalho entre ---")
    cab = dict(l.split(":", 1) for l in m.group(1).splitlines() if ":" in l)
    cab = {k.strip(): v.strip() for k, v in cab.items()}
    corpo = m.group(2).strip()
    for campo in ("titulo", "data", "tipo", "resumo"):
        if not cab.get(campo):
            raise SystemExit(f"RECUSADO: {arq} sem '{campo}' no cabeçalho")
    if not re.match(r"\d{4}-\d{2}-\d{2}", cab["data"]):
        raise SystemExit(f"RECUSADO: {arq}: 'data' tem que ser AAAA-MM-DD (achei '{cab['data']}')")
    for campo in ("linkedin", "zenodo", "origem"):
        if cab.get(campo) and not cab[campo].startswith("https://"):
            raise SystemExit(f"RECUSADO: {arq}: '{campo}' tem que começar com https://")
    if not (corpo or cab.get("linkedin") or cab.get("zenodo")):
        raise SystemExit(f"RECUSADO: {arq} não tem texto nem link: o bloco não levaria a lugar nenhum")
    cab["slug"] = nome.group(1)
    return cab, corpo


def publicacao_html(cab, corpo):
    d, slug = cab["data"][:10], cab["slug"]
    links, texto = [], ""
    if corpo:
        links.append(f'<a class="ler" href="__RAIZ__publicacoes/#{slug}" data-pub="{slug}" aria-expanded="false" aria-controls="texto-{slug}">ler aqui</a>')
        tags = " ".join("#" + html.escape(x) for x in cab.get("tags", "").split()[:4])
        origem = cab.get("origem", "")
        pe = link_fora(origem, "ver no " + nome_origem(origem)) if origem else ""
        texto = (f'<div class="pub-texto" id="texto-{slug}" hidden><div class="post">{corpo_com_raiz(corpo)}</div>'
                 f'<div class="pe"><span class="tags">{tags}</span>{pe}</div></div>')
    if cab.get("linkedin"):
        links.append(link_fora(cab["linkedin"], "no LinkedIn"))
    if cab.get("zenodo"):
        links.append(link_fora(cab["zenodo"], "no Zenodo"))
    doi = f'<p class="pub-doi">DOI {html.escape(cab["doi"])}</p>' if cab.get("doi") else ""
    return (f'<article class="pub" id="{slug}">'
            f'<div class="pub-info"><div class="etq"><span>//{html.escape(cab["tipo"].upper())}_</span><time datetime="{d}">{data_br(d)}</time></div>'
            f'<h3>{html.escape(cab["titulo"])}</h3><p>{html.escape(cab["resumo"])}</p>{doi}'
            f'<div class="pub-links">{"".join(links)}</div></div>{texto}</article>')


posts = [ler_post(p) for p in glob.glob(os.path.join(RAIZ_REPO, "_posts", "*.md"))]
posts.sort(key=lambda x: x[0]["data"], reverse=True)
diario = "\n".join(cartao(c, b) for c, b in posts)

# o filtro do diário: //TUDO_ e uma aba por tipo; tipo novo entra no fim
ORDEM = ["TARS-LOG", "WHATEVER-LOG", "TEXTO"]
tipos = ORDEM + sorted({c["tipo"] for c, _ in posts} - set(ORDEM))
tipos = [t for t in tipos if any(c["tipo"] == t for c, _ in posts)]
def aba(rotulo, valor, ligada):
    # o // e o _ são enfeite: o leitor de tela lê só o nome
    return (f'<button type="button" data-tipo="{html.escape(valor)}" aria-pressed="{"true" if ligada else "false"}">'
            f'<span aria-hidden="true">//</span>{html.escape(rotulo)}<span aria-hidden="true">_</span></button>')
abas = [aba("TUDO", "", True)] + [aba(t, t, False) for t in tipos]
diario = '<div class="filtro" role="group" aria-label="filtrar o diário por tipo">' + "".join(abas) + "</div>\n" + diario

sessoes = [ler_sessao(p) for p in glob.glob(os.path.join(RAIZ_REPO, "_sessoes", "*.md"))]
sessoes.sort(key=lambda x: (x[0]["data"], x[0]["sessao"]), reverse=True)
numeros = [c["sessao"] for c, _ in sessoes]
if len(set(numeros)) != len(numeros):
    raise SystemExit("RECUSADO: dois arquivos em _sessoes/ com o mesmo número de sessão")
cards_usados = [c["card_num"] for c, _ in sessoes if c.get("card_num")]
if len(set(cards_usados)) != len(cards_usados):
    raise SystemExit("RECUSADO: dois arquivos em _sessoes/ com o mesmo número de card")
lista_sessoes = "\n".join(sessao_html(c, b) for c, b in sessoes)

publicacoes = [ler_publicacao(p) for p in glob.glob(os.path.join(RAIZ_REPO, "_publicacoes", "*.md"))]
publicacoes.sort(key=lambda x: (x[0]["data"], x[0]["slug"]), reverse=True)
slugs = [c["slug"] for c, _ in publicacoes]
reservados = {pasta for pasta, _, _ in PAGINAS}
if len(set(slugs)) != len(slugs) or reservados & set(slugs):
    raise SystemExit("RECUSADO: em _publicacoes/ o nome-curto não pode repetir nem ser o nome de um capítulo")
lista_publicacoes = "\n".join(publicacao_html(c, b) for c, b in publicacoes)

modelo = open(os.path.join(RAIZ_REPO, "_modelo.html"), encoding="utf-8").read()
for marcador in ("__DIARIO__", "__SESSOES__", "__CARDS__", "__PUBLICACOES__"):
    if marcador not in modelo:
        raise SystemExit(f"RECUSADO: o _modelo.html não tem o marcador {marcador}")
modelo = modelo.replace("__DIARIO__", diario).replace("__SESSOES__", lista_sessoes).replace("__CARDS__", cards_html(sessoes)).replace("__PUBLICACOES__", lista_publicacoes)
urls = []
for pasta, inicial, titulo in PAGINAS:
    raiz = "../" if pasta else ""
    url = SITE + (pasta + "/" if pasta else "")
    pagina = (modelo.replace("__RAIZ__", raiz).replace("__INICIAL__", inicial)
                    .replace("__URL__", url).replace("__TITULO__", titulo))
    destino = os.path.join(RAIZ_REPO, pasta, "index.html") if pasta else os.path.join(RAIZ_REPO, "index.html")
    os.makedirs(os.path.dirname(destino), exist_ok=True)
    with open(destino, "w", encoding="utf-8", newline="\n") as f:
        f.write(pagina)
    urls.append(url)
with open(os.path.join(RAIZ_REPO, "sitemap.xml"), "w", encoding="utf-8", newline="\n") as f:
    f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n')
    for u in urls:
        f.write(f"  <url><loc>{u}</loc></url>\n")
    f.write("</urlset>\n")
print(f"{len(posts)} posts · {len(publicacoes)} publicações · {len(sessoes)} sessões · {len(urls)} páginas geradas · sitemap ok")
