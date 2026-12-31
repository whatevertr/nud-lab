# nud-lab

O caderno de laboratório da whatevertr: os logs, as ideias e o que eu vou aprendendo construindo com IA.

No ar em **https://whatevertr.github.io/nud-lab** (GitHub Pages, a partir da `main`).

> 🚧 **Em andamento** (*work in progress*): o blog está sendo construído em público e muda o tempo todo.

- **Diário de Bordo:** os posts dos meus tumblrs (o whatever-log e o NUD), reunidos aqui na ordem das datas. Os tumblrs ficam no ar, parados; os posts novos nascem aqui.
- **Publicações:** os textos que têm versão no LinkedIn (aqui, inteiros) e o bench com DOI no Zenodo.
- **Noa:** os ensaios moram no site da Noa; aqui ficam as capas que levam pra lá.
- **NUD.FM:** os discos.
- **Antenor:** o estudo de uma IA vivendo numa ilha em pixel art: as sessões (com o vídeo da live, os números e o que mudou) e os cards de colecionador.
- **Método humano-IA:** o Método Constelação, com o link do repositório aberto.
- **Sobre mim:** quem eu sou, o que tem aqui e a tese que eu estou testando.

## Como mexer
O site inteiro sai de uma página-modelo só, o `_modelo.html`. Cada capítulo vira uma pasta própria (`/diario/`, `/metodo/`, `/publicacoes/`, `/antenor/`, `/nudfm/`, `/noa/`, `/sobre/`), pro Google enxergar cada um, e o menu troca o conteúdo sem recarregar. Os posts moram em `_posts/`, um arquivo por post (o formato está no começo do `_ferramentas/gerar_paginas.py`). As sessões do Antenor moram em `_sessoes/` (`AAAA-MM-DD-sessao-NN.md`), um arquivo por sessão, com o cabeçalho `sessao`, `data`, `mundo` e, se quiser, `youtube` (o link do vídeo) e `card` (`002 | título`, com a imagem em `assets/antenor/card-002.webp`); o formato também está no começo do gerador, que recusa o arquivo que vier sem campo obrigatório ou com link de vídeo que ele não entende. A grade dos cards se monta sozinha pelas sessões. As publicações moram em `_publicacoes/`, um arquivo por publicação (o passo a passo está no começo do gerador). No menu, Antenor, NUD.FM e Noa ficam dentro de **Produções**. Pra postar ou mudar qualquer coisa: crie o post ou edite o `_modelo.html`, e rode `python _ferramentas/gerar_paginas.py`. Nunca edite os `index.html` gerados à mão. (Com o `.nojekyll`, o GitHub Pages publica tudo, inclusive o que começa com `_`: rascunho não mora aqui.)
