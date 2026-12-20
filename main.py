import asyncio
import pygame
import random
import math

# ============================== Configuração ==============================
LARGURA, ALTURA = 960, 640
FPS = 60
PRETO_RETRO = (4, 6, 12)

# Cores neon
VERDE_NEON   = (40, 255, 20)
VERDE_ESCURO = (0, 60, 15)
MARGEM = 6
VERMELHO    = (255, 70, 70)     # d
AZUL        = (80, 140, 255)     # t
VERDE_V     = (0, 150, 60)       # v (verde escuro legível)
ROXO        = (180, 90, 255)     # OVNI
ROXO_ESCURO = (40, 10, 70)
COLINHA_COR = (130, 255, 180)
CONTROLO    = (90, 180, 110)     # texto de ajuda (mais apagado)

# Estados do jogo
ESTADO_MENU    = "menu"
ESTADO_RESUMO  = "resumo"
ESTADO_JOGO    = "jogo"
ESTADO_VITORIA = "vitoria"

# ============================== Questões ==================================
# Cada questão: text, 4 options, índice da certa (answer), e uma "colinha" curta.
QUESTIONS = [
    {"text": "Um carro percorre 120 m em 20 s. Qual a sua velocidade média?",
     "options": ["6 m/s", "5 m/s", "100 m/s", "2,4 m/s"], "answer": 0,
     "colinha": "v = d / t  (divide a distância pelo tempo)"},
    {"text": "Um carro a 15 m/s viaja durante 10 s. Qual a distância percorrida?",
     "options": ["1,5 m", "25 m", "150 m", "1.500 m"], "answer": 2,
     "colinha": "d = v * t  (velocidade vezes tempo)"},
    {"text": "Um trem percorre 300 m a 10 m/s. Quanto tempo ele levou?",
     "options": ["30 s", "3 s", "3.000 s", "290 s"], "answer": 0,
     "colinha": "t = d / v  (distância dividida pela velocidade)"},
    {"text": "Qual a fórmula da velocidade média?",
     "options": ["v = d * t", "v = d / t", "v = t / d", "v = d + t"], "answer": 1,
     "colinha": "velocidade = distância ÷ tempo"},
    {"text": "Um ciclista percorre 800 m em 200 s. Qual a velocidade dele?",
     "options": ["4 m/s", "0,25 m/s", "160.000 m/s", "1.000 m/s"], "answer": 0,
     "colinha": "v = d / t  (divide a distância pelo tempo)"},
]

# ============================== Estrelas ==================================
def criar_estrelas(n=120):
    lista = []
    for _ in range(n):
        lista.append([
            random.uniform(0, LARGURA),
            random.uniform(0, ALTURA),
            random.uniform(-0.15, 0.15),
            random.uniform(0.1, 0.5),
            random.choice([1, 1, 1, 2]),
        ])
    return lista

def atualizar_estrelas(estrelas):
    for e in estrelas:
        e[0] += e[2]
        e[1] += e[3]
        if e[1] > ALTURA:
            e[1] = 0
            e[0] = random.uniform(0, LARGURA)
        if e[0] < 0: e[0] = LARGURA
        if e[0] > LARGURA: e[0] = 0

def desenhar_estrelas(tela, estrelas):
    for e in estrelas:
        pygame.draw.circle(tela, (190, 255, 210), (int(e[0]), int(e[1])), e[4])

# ============================== Moldura ==================================
def desenhar_moldura(tela):
    rect = pygame.Rect(MARGEM, MARGEM, LARGURA - 2 * MARGEM, ALTURA - 2 * MARGEM)
    pygame.draw.rect(tela, VERDE_ESCURO, rect, width=6)
    pygame.draw.rect(tela, VERDE_NEON, rect, width=2)

# ============================== Texto neon ===============================
def texto_neon(texto, fonte, cor, pad=500):
    base = fonte.render(texto, True, cor)
    w, h = base.get_size()
    PW, PH = w + 2 * pad, h + 2 * pad
    out = pygame.Surface((PW, PH), pygame.SRCALPHA)
    glow = pygame.Surface((PW, PH), pygame.SRCALPHA)
    glow.fill((cor[0], cor[1], cor[2], 0))
    glow.blit(base, (pad, pad))
    def blur(frac, alfa):
        pequeno = pygame.transform.smoothscale(glow, (max(2, PW // frac), max(2, PH // frac)))
        grande = pygame.transform.smoothscale(pequeno, (PW, PH))
        grande.set_alpha(alfa)
        out.blit(grande, (0, 0))
    blur(16, 200)
    blur(8, 120)
    blur(4, 180)
    blur(2, 230)
    out.blit(base, (pad, pad))
    return out

def quebrar_texto(texto, fonte, max_w):
    palavras = texto.split(" ")
    linhas, cur = [], ""
    for p in palavras:
        t = (cur + " " + p).strip()
        if fonte.size(t)[0] <= max_w:
            cur = t
        else:
            if cur: linhas.append(cur)
            cur = p
    if cur: linhas.append(cur)
    return linhas

# ============================== Menu =====================================
def desenhar_menu(tela, titulo_neon, lema_neon, iniciar_neon, botao_iniciar, ticks):
    piscar = (ticks // 400) % 2 == 0
    if piscar:
        tela.blit(titulo_neon, titulo_neon.get_rect(center=(LARGURA // 2, 180)))
    tela.blit(lema_neon, lema_neon.get_rect(center=(LARGURA // 2, 240)))
    if piscar:
        tela.blit(iniciar_neon, iniciar_neon.get_rect(center=botao_iniciar.center))

# ============================== Resumo ===================================
def desenhar_resumo(tela, fonte_titulo, fonte_media, fonte_texto, botao_jogar):
    titulo = fonte_titulo.render("COMO CALCULAR", True, VERDE_NEON)
    tela.blit(titulo, titulo.get_rect(center=(LARGURA // 2, 70)))
    linhas = [
        ("d = DISTÂNCIA que o avião percorre  (metros, m)", VERMELHO),
        ("t = TEMPO que leva para se mover  (segundos, s)", AZUL),
        ("v = VELOCIDADE em que se move  (m/s, metros por segundo)", VERDE_V),
    ]
    y = 138
    for texto, cor in linhas:
        s = fonte_media.render(texto, True, cor)
        tela.blit(s, s.get_rect(center=(LARGURA // 2, y)))
        y += 46
    carta = pygame.Rect(0, 0, 540, 150)
    carta.center = (LARGURA // 2, 340)
    pygame.draw.rect(tela, VERDE_ESCURO, carta, border_radius=16)
    pygame.draw.rect(tela, VERDE_NEON, carta.inflate(16, 16), width=3, border_radius=22)
    pygame.draw.rect(tela, VERDE_NEON, carta, width=7, border_radius=16)
    seg = [("v ", VERDE_V), ("= ", VERDE_NEON), ("d ", VERMELHO), ("/ ", VERDE_NEON), ("t", AZUL)]
    renders = [fonte_titulo.render(t, True, c) for t, c in seg]
    total = sum(r.get_width() for r in renders)
    x = carta.centerx - total // 2
    for r in renders:
        tela.blit(r, (x, carta.centery - r.get_height() // 2 - 14))
        x += r.get_width()
    nota = fonte_media.render("e também:  d = v . t   |   t = d / v", True, VERDE_NEON)
    tela.blit(nota, nota.get_rect(center=(carta.centerx, carta.centery + 34)))
    dica = fonte_media.render("Dica: divide a distância pelo tempo", True, VERDE_NEON)
    tela.blit(dica, dica.get_rect(center=(LARGURA // 2, 455)))
    pygame.draw.rect(tela, VERDE_ESCURO, botao_jogar, border_radius=12)
    pygame.draw.rect(tela, VERDE_NEON, botao_jogar, width=3, border_radius=12)
    texto = fonte_texto.render("JOGAR", True, VERDE_NEON)
    tela.blit(texto, texto.get_rect(center=botao_jogar.center))
    ajuda = fonte_media.render("ou pressiona ESPAÇO", True, VERDE_NEON)
    tela.blit(ajuda, ajuda.get_rect(center=(LARGURA // 2, 575)))

# ============================== Avião / OVNI ============================
def desenhar_aviao(tela, x, y):
    pontos = [
        (x, y - 24), (x + 6, y - 8), (x + 22, y + 6), (x + 8, y + 8),
        (x + 8, y + 18), (x - 8, y + 18), (x - 8, y + 8),
        (x - 22, y + 6), (x - 6, y - 8),
    ]
    pygame.draw.polygon(tela, VERDE_ESCURO, pontos)
    pygame.draw.polygon(tela, VERDE_NEON, pontos, width=3)
    pygame.draw.circle(tela, VERDE_NEON, (x, y - 4), 4, width=2)

def desenhar_ovni(tela, x, y, s):
    corpo = pygame.Rect(0, 0, int(80 * s), int(22 * s))
    corpo.center = (x, y)
    pygame.draw.ellipse(tela, ROXO_ESCURO, corpo)
    pygame.draw.ellipse(tela, ROXO, corpo, width=3)
    raio = int(18 * s)
    pygame.draw.circle(tela, ROXO_ESCURO, (x, y - int(6 * s)), raio)
    pygame.draw.circle(tela, ROXO, (x, y - int(6 * s)), raio, width=3)
    for i in range(-2, 3):
        pygame.draw.circle(tela, ROXO, (x + i * int(18 * s), y + int(7 * s)), max(2, int(2.5 * s)))

def desenhar_explosao(tela, x, y, t, s):
    raio = int(s * 20 + t * s * 50)
    if raio > 0:
        pygame.draw.circle(tela, ROXO, (x, y), raio, width=max(1, int(6 * (1 - t))))
    for ang in range(0, 360, 45):
        rad = math.radians(ang)
        dist = t * s * 50
        px = x + math.cos(rad) * dist
        py = y + math.sin(rad) * dist
        pygame.draw.circle(tela, ROXO, (int(px), int(py)), max(1, int(3 * s * (1 - t))))

# ============================== Alternativas ============================
def retangulos_alternativas():
    rects = []
    w, h, gap = 216, 40, 8
    total = 4 * w + 3 * gap
    x0 = (LARGURA - total) // 2
    y = 108
    for i in range(4):
        rects.append(pygame.Rect(x0 + i * (w + gap), y, w, h))
    return rects

def desenhar_alt(tela, r, i, texto, status, fonte):
    if status == "certa":
        cor, fill = VERDE_NEON, VERDE_ESCURO
    elif status == "errada":
        cor, fill = VERMELHO, (60, 15, 15)
    else:
        cor, fill = VERDE_NEON, (6, 22, 12)
    pygame.draw.rect(tela, fill, r, border_radius=10)
    pygame.draw.rect(tela, cor, r, width=2, border_radius=10)
    s = fonte.render(f"{i+1}) {texto}", True, cor)
    tela.blit(s, s.get_rect(center=r.center))

# ============================== Lógica do jogo ==========================
def reiniciar_jogo(jogo):
    jogo["qi"] = 0
    jogo["erros"] = 0
    jogo["aviao_x"] = LARGURA // 2
    jogo["aviao_y"] = ALTURA - 80
    jogo["balas"] = []
    jogo["fasquess"] = []
    jogo["ufo_x"] = LARGURA // 2
    jogo["ufo_y"] = 250
    jogo["ufo_dir"] = 2
    jogo["fase"] = "pergunta"
    jogo["fb_correto"] = False
    jogo["fb_t"] = 0.0
    jogo["fb_sel"] = -1
    jogo["explo_t"] = 0.0
    jogo["bala_timer"] = 0

def responder(jogo, idx):
    if jogo["fase"] != "pergunta":
        return
    q = QUESTIONS[jogo["qi"]]
    jogo["fb_sel"] = idx
    jogo["fb_correto"] = (idx == q["answer"])
    if not jogo["fb_correto"]:
        jogo["erros"] += 1
    jogo["fase"] = "feedback"
    jogo["fb_t"] = 0.0

def atualizar_jogo(jogo, teclas, dt):
    # mover avião
    if teclas[pygame.K_LEFT] or teclas[pygame.K_a]:  jogo["aviao_x"] -= 6
    if teclas[pygame.K_RIGHT] or teclas[pygame.K_d]: jogo["aviao_x"] += 6
    if teclas[pygame.K_UP] or teclas[pygame.K_w]:    jogo["aviao_y"] -= 6
    if teclas[pygame.K_DOWN] or teclas[pygame.K_s]:  jogo["aviao_y"] += 6
    jogo["aviao_x"] = max(40, min(LARGURA - 40, jogo["aviao_x"]))
    jogo["aviao_y"] = max(420, min(580, jogo["aviao_y"]))

    # OVNI move-se (só enquanto espera resposta)
    if jogo["fase"] == "pergunta":
        jogo["ufo_x"] += jogo["ufo_dir"]
        if jogo["ufo_x"] > LARGURA - 80 or jogo["ufo_x"] < 80:
            jogo["ufo_dir"] *= -1

    # tiros automáticos
    jogo["bala_timer"] += 1
    if jogo["bala_timer"] >= 12:
        jogo["balas"].append([jogo["aviao_x"], jogo["aviao_y"] - 24])
        jogo["bala_timer"] = 0
    for b in jogo["balas"]:
        b[1] -= 12
    jogo["balas"] = [b for b in jogo["balas"] if b[1] > -10]

    # faíscas quando as balas batem no OVNI (só visual; não mata)
    if jogo["fase"] == "pergunta":
        s = 1 + jogo["qi"] * 0.35
        ufo_rect = pygame.Rect(0, 0, int(80 * s), int(40 * s))
        ufo_rect.center = (int(jogo["ufo_x"]), int(jogo["ufo_y"]))
        novas = []
        for b in jogo["balas"]:
            if ufo_rect.collidepoint(b[0], b[1]):
                jogo["fasquess"].append([b[0], b[1], 0])
            else:
                novas.append(b)
        jogo["balas"] = novas
    for f in jogo["fasquess"]:
        f[2] += 1
    jogo["fasquess"] = [f for f in jogo["fasquess"] if f[2] < 8]

    # avanço das fases (feedback -> explosão -> próxima)
    if jogo["fase"] == "feedback":
        jogo["fb_t"] += dt
        if jogo["fb_t"] > 1.5:
            if jogo["fb_correto"]:
                jogo["fase"] = "explosao"
                jogo["explo_t"] = 0.0
            else:
                jogo["fase"] = "pergunta"
                jogo["fb_sel"] = -1
    elif jogo["fase"] == "explosao":
        jogo["explo_t"] += dt
        if jogo["explo_t"] > 0.6:
            jogo["qi"] += 1
            if jogo["qi"] >= len(QUESTIONS):
                return "vitoria"
            jogo["fase"] = "pergunta"
            jogo["fb_sel"] = -1
            jogo["ufo_x"] = LARGURA // 2
    return None

# ============================== Desenho do jogo =========================
def desenhar_jogo(tela, jogo, fonte_texto, fonte_media, fonte_hud, alt_rects):
    qi = jogo["qi"]
    q = QUESTIONS[qi]

    # HUD topo
    esq = fonte_hud.render(f"OVNI {qi+1}/5", True, VERDE_NEON)
    tela.blit(esq, (20, 12))
    centro = fonte_hud.render("MATE O OVNI!", True, VERDE_NEON)
    tela.blit(centro, centro.get_rect(center=(LARGURA // 2, 20)))
    dirr = fonte_hud.render(f"ERROS: {jogo['erros']}", True, VERDE_NEON)
    tela.blit(dirr, (LARGURA - dirr.get_width() - 20, 12))

    # pergunta
    linhas = quebrar_texto(q["text"], fonte_media, LARGURA - 30)
    y = 52
    for ln in linhas[:2]:
        s = fonte_media.render(ln, True, VERDE_NEON)
        tela.blit(s, s.get_rect(center=(LARGURA // 2, y)))
        y += 24

    # colinha
    col = fonte_hud.render("colinha: " + q["colinha"], True, COLINHA_COR)
    tela.blit(col, col.get_rect(center=(LARGURA // 2, y + 4)))

    # alternativas
    for i, r in enumerate(alt_rects):
        status = None
        if jogo["fase"] == "feedback":
            if i == q["answer"]: status = "certa"
            elif i == jogo["fb_sel"]: status = "errada"
        desenhar_alt(tela, r, i, q["options"][i], status, fonte_hud)

    # OVNI ou explosão (cresce a cada questão: s = 1 + qi*0.35)
    s = 1 + qi * 0.35
    if jogo["fase"] == "explosao":
        t = min(1.0, jogo["explo_t"] / 0.6)
        desenhar_explosao(tela, int(jogo["ufo_x"]), int(jogo["ufo_y"]), t, s)
    else:
        desenhar_ovni(tela, int(jogo["ufo_x"]), int(jogo["ufo_y"]), s)

    # balas
    for b in jogo["balas"]:
        pygame.draw.circle(tela, VERDE_NEON, (int(b[0]), int(b[1])), 3)
    # faíscas
    for f in jogo["fasquess"]:
        pygame.draw.circle(tela, ROXO, (int(f[0]), int(f[1])), 2 + f[2], width=1)

    # avião
    desenhar_aviao(tela, int(jogo["aviao_x"]), int(jogo["aviao_y"]))

    # feedback
    if jogo["fase"] == "feedback":
        if jogo["fb_correto"]:
            txt, cor = "CERTO!  O OVNI VAI PELO AR!", VERDE_NEON
        else:
            txt, cor = "ERRADO! Tenta outra vez.", VERMELHO
        f = fonte_texto.render(txt, True, cor)
        tela.blit(f, f.get_rect(center=(LARGURA // 2, 172)))

    # dica de controlo
    dica = fonte_hud.render("setas/WASD: mover    1-4: responder    ESC: menu", True, CONTROLO)
    tela.blit(dica, dica.get_rect(center=(LARGURA // 2, 614)))

# ============================== Vitória =================================
def desenhar_vitoria(tela, jogo, fonte_texto, fonte_media, ticks):
    piscar = (ticks // 400) % 2 == 0
    msg = fonte_texto.render("DESTRUÍSTE TODOS OS OVNIS!", True, VERDE_NEON)
    tela.blit(msg, msg.get_rect(center=(LARGURA // 2, 220)))
    stats = fonte_media.render(f"Acertos: 5   |   Erros: {jogo['erros']}", True, VERDE_NEON)
    tela.blit(stats, stats.get_rect(center=(LARGURA // 2, 290)))
    if piscar:
        p = fonte_media.render("ESPAÇO = jogar de novo     -     ESC = menu", True, VERDE_NEON)
        tela.blit(p, p.get_rect(center=(LARGURA // 2, 380)))

# ============================== Main ===================================
async def main():
    pygame.init()
    tela = pygame.display.set_mode((LARGURA, ALTURA))
    pygame.display.set_caption("CLICK FÍSICA")
    relogio = pygame.time.Clock()

    fonte_titulo = pygame.font.SysFont("consolas,monospace", 64)
    fonte_texto  = pygame.font.SysFont("consolas,monospace", 30)
    fonte_media  = pygame.font.SysFont("consolas,monospace", 24)
    fonte_hud    = pygame.font.SysFont("consolas,monospace", 20)

    estrelas = criar_estrelas()
    titulo_neon  = texto_neon("CLICK FÍSICA", fonte_titulo, VERDE_NEON)
    lema_neon    = texto_neon("DESTRUA OS OVNIS COM O CLICK FÍSICA", fonte_texto, VERDE_NEON)
    iniciar_neon = texto_neon("INICIAR", fonte_texto, VERDE_NEON)

    botao_iniciar = pygame.Rect(0, 0, 260, 70)
    botao_iniciar.center = (LARGURA // 2, 400)
    botao_jogar = pygame.Rect(0, 0, 240, 70)
    botao_jogar.center = (LARGURA // 2, 510)
    alt_rects = retangulos_alternativas()

    jogo = {
        "qi": 0, "erros": 0,
        "aviao_x": LARGURA // 2, "aviao_y": ALTURA - 80,
        "balas": [], "fasquess": [],
        "ufo_x": LARGURA // 2, "ufo_y": 250, "ufo_dir": 2,
        "fase": "pergunta",
        "fb_correto": False, "fb_t": 0.0, "fb_sel": -1,
        "explo_t": 0.0, "bala_timer": 0,
    }

    estado = ESTADO_MENU
    rodando = True
    while rodando:
        dt = relogio.tick(FPS) / 1000.0
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                rodando = False
            elif evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
                if estado == ESTADO_MENU and botao_iniciar.collidepoint(evento.pos):
                    estado = ESTADO_RESUMO
                elif estado == ESTADO_RESUMO and botao_jogar.collidepoint(evento.pos):
                    reiniciar_jogo(jogo); estado = ESTADO_JOGO
                elif estado == ESTADO_JOGO and jogo["fase"] == "pergunta":
                    for i, r in enumerate(alt_rects):
                        if r.collidepoint(evento.pos):
                            responder(jogo, i); break
            elif evento.type == pygame.KEYDOWN:
                if estado == ESTADO_RESUMO and evento.key in (pygame.K_SPACE, pygame.K_RETURN):
                    reiniciar_jogo(jogo); estado = ESTADO_JOGO
                elif estado == ESTADO_JOGO:
                    if evento.key == pygame.K_ESCAPE:
                        estado = ESTADO_MENU
                    elif jogo["fase"] == "pergunta" and evento.key == pygame.K_1:
                        responder(jogo, 0)
                    elif jogo["fase"] == "pergunta" and evento.key == pygame.K_2:
                        responder(jogo, 1)
                    elif jogo["fase"] == "pergunta" and evento.key == pygame.K_3:
                        responder(jogo, 2)
                    elif jogo["fase"] == "pergunta" and evento.key == pygame.K_4:
                        responder(jogo, 3)
                elif estado == ESTADO_VITORIA:
                    if evento.key == pygame.K_SPACE:
                        reiniciar_jogo(jogo); estado = ESTADO_JOGO
                    elif evento.key == pygame.K_ESCAPE:
                        estado = ESTADO_MENU

        ticks = pygame.time.get_ticks()
        teclas = pygame.key.get_pressed()

        if estado == ESTADO_JOGO:
            sinal = atualizar_jogo(jogo, teclas, dt)
            if sinal == "vitoria":
                estado = ESTADO_VITORIA

        # fundo (estrelas em movimento em todos os ecrãs)
        tela.fill(PRETO_RETRO)
        atualizar_estrelas(estrelas)
        desenhar_estrelas(tela, estrelas)
        desenhar_moldura(tela)

        if estado == ESTADO_MENU:
            desenhar_menu(tela, titulo_neon, lema_neon, iniciar_neon, botao_iniciar, ticks)
        elif estado == ESTADO_RESUMO:
            desenhar_resumo(tela, fonte_titulo, fonte_media, fonte_texto, botao_jogar)
        elif estado == ESTADO_JOGO:
            desenhar_jogo(tela, jogo, fonte_texto, fonte_media, fonte_hud, alt_rects)
        elif estado == ESTADO_VITORIA:
            desenhar_vitoria(tela, jogo, fonte_texto, fonte_media, ticks)

        pygame.display.flip()
        await asyncio.sleep(0)

    pygame.quit()

if __name__ == "__main__":
    asyncio.run(main())
