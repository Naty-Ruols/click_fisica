# CLICK FÍSICA 🛸

Jogo educativo de física (cinemática: distância, tempo e velocidade) feito para adolescentes aprenderem de forma divertida.

Visual **retro neon arcade**: fundo galáxia preto, letras verde Matrix com brilho LED, OVNI roxo neon que cresce a cada questão acertada.

## Como jogar

1. **Menu** — clica em INICIAR (ou clica onde pisca).
2. **Resumo** — lê a colinha de como calcular (v = d / t) e clica JOGAR ou prime Espaço.
3. **Jogo** — move o avião e responde as questões para destruir o OVNI.

### Controlos
- `setas` ou `WASD` — mover o avião
- `1` `2` `3` `4` — responder a pergunta
- `rato` — clicar numa alternativa
- `ESC` — voltar ao menu

### Regras
- O avião dispara sozinho contra o OVNI.
- O OVNI só morre quando **acertas a questão**.
- Se errares, **repetes a mesma questão**.
- A cada questão acertada, o **próximo OVNI fica maior**.
- 5 questões = vitória!

## Como rodar

```bash
# instalar dependências
pip install pygame-ce

# correr o jogo
python3 main.py
```

## Estrutura

```
click_fisica/
├── main.py      # jogo completo (pygame)
├── README.md
└── .gitignore
```

## Feito com
- Python 3
- pygame-ce
