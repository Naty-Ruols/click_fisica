# CLICK FÍSICA

Jogo educativo de física (cinemática básica: distância, tempo e velocidade) voltado
para adolescentes. Visual **retro neon**: fundo preto, quadrante (grade de eixos) em
neon, letras com brilho e um avião que avança na pista e **decola conforme o jogador
acerta as questões**.

Versão **web** (HTML + CSS + Canvas/JS puro), sem dependências de build — ideal para
hospedar em sites estáticos como o **Vercel**.

## Como jogar

- **Espaço / Enter**: começa o jogo (e reinicia no fim).
- **Mouse**: clica numa resposta.
- **Teclas 1–4**: escolhe a resposta correspondente.
- **Esc**: volta para a tela de introdução.

Cada acerto dá 20% de velocidade ao avião. Com **4 acertos (80%)** ele decola.

## Rodar localmente

Basta abrir o `index.html` no navegador. Ou, para evitar restrições de `file://`:

```bash
python3 -m http.server 8000
# abra http://localhost:8000
```

## Hospedar no Vercel

Este é um site estático (só `index.html`, `style.css` e `game.js`), então não precisa
de configuração de build.

**Opção A — pelo dashboard:**
1. Sobe o projeto para um repositório no GitHub.
2. Em [vercel.com](https://vercel.com), **Add New → Project** e importa o repositório.
3. Framework Preset: **Other**. Build Command e Output Directory vazios (Vercel
   serve os arquivos da raiz automaticamente).
4. **Deploy**. Pronto, o jogo fica num link público.

**Opção B — pela CLI:**
```bash
npm i -g vercel
vercel        # deploy de preview
vercel --prod  # produção
```

## Estrutura

```
click_fisica/
├── index.html   # carrega fontes, canvas e os arquivos
├── style.css    # fundo preto, centralização, vinheta CRT
├── game.js      # todo o jogo (Canvas)
└── README.md
```

## Personalizar

- **Mais questões / outras matérias:** edite o array `QUESTIONS` no topo do `game.js`.
- **Dificuldade para decolar:** mude a constante `THRESHOLD` (padrão: 4 de 5).
- **Cores neon:** ajuste o objeto `C` e as constantes `GRID_DIM` / `GRID_AXES`.
