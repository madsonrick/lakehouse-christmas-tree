"""Arvore de Natal em letras, girando em 3D numa janela.

Instalar:  python -m pip install numpy pygame-ce
Rodar:     python arvore_natal.py
Teclas:    F = tela cheia | Espaco = pausa | setas esquerda/direita = velocidade | Esc = sair
"""
# ---------- Ajuste aqui ----------
MENSAGEM = "FELIZ NATAL"
SEGUNDOS = 8        # tempo de uma volta completa
FPS = 30
COLS, ROWS = 96, 62 # tamanho da tela, em letras
# ---------------------------------
import sys
try:
    import numpy as np
    import pygame
except ImportError as erro:
    sys.exit(f"Falta instalar: {erro.name}. Rode: python -m pip install numpy pygame-ce")

rng = np.random.default_rng(24)
TAU = 2 * np.pi
N = SEGUNDOS * FPS
RAMPA = " .:-~+*xvYo8&#$%@W"          # da letra mais "vazia" para a mais "cheia"
CORES = {"verde": (70, 235, 110), "ouro": (255, 205, 90), "vermelho": (255, 70, 80),
         "azul": (100, 150, 255), "branco": (245, 245, 255), "neve": (150, 165, 215),
         "tronco": (170, 110, 70)}
ID = {nome: i for i, nome in enumerate(CORES)}
NIVEIS = 8                             # tons por cor

pontos, normais, cores, brilhos, fases = [], [], [], [], []
def adicionar(p, n, cor, brilho=0.0, fase=0.0):
    """Guarda pontos 3D. brilho > 0 = luz propria, que pisca conforme a fase."""
    k = len(p)
    pontos.append(p); normais.append(np.broadcast_to(n, (k, 3)))
    cores.append(np.full(k, ID[cor])); brilhos.append(np.full(k, float(brilho)))
    fases.append(np.broadcast_to(fase, k).astype(float))

def polar(ang, raio, y):
    return np.stack([np.cos(ang) * raio, np.broadcast_to(y, np.shape(ang)), np.sin(ang) * raio], 1)

def esfera(k):
    v = rng.normal(size=(k, 3))
    return v / np.linalg.norm(v, axis=1, keepdims=True)

# Copa: 5 cones empilhados, com a borda ondulada
CAMADAS = [(0.30, 1.00, 0.86), (0.66, 1.32, 0.72), (1.00, 1.62, 0.57), (1.30, 1.90, 0.42), (1.58, 2.16, 0.27)]
def borda(ang, i):
    return 1 + 0.09 * np.cos(9 * ang + i * 1.7)
for i, (y0, y1, raio) in enumerate(CAMADAS):
    k = int(15000 * raio)
    t, a = np.sqrt(rng.uniform(0, 1, k)), rng.uniform(0, TAU, k)
    r = raio * t * borda(a, i)
    p = polar(a, r, y1 - (y1 - y0) * t)
    p[:, 1] += rng.normal(0, 0.012, k)
    n = polar(a, np.ones(k), 0.55) + rng.normal(0, 0.35, (k, 3))
    adicionar(p, n / np.linalg.norm(n, axis=1, keepdims=True), "verde")

def raio_da_copa(y, a):
    r = np.zeros_like(a)
    for i, (y0, y1, raio) in enumerate(CAMADAS):
        dentro = (y >= y0) & (y <= y1)
        r = np.where(dentro, np.maximum(r, raio * (y1 - y) / (y1 - y0) * borda(a, i)), r)
    return r

# Festao em espiral, com as luzes correndo por ele
k = 9000
s = np.sort(rng.uniform(0, 1, k)); a = s * TAU * 5.5; y = 0.40 + 1.62 * s
p = polar(a, raio_da_copa(y, a) + 0.035, y) + rng.normal(0, 0.010, (k, 3))
adicionar(p, polar(a, np.ones(k), 0.2), "ouro", 0.80, s * 40)

# Bolas penduradas na ponta dos galhos
seq = ["vermelho", "azul", "vermelho", "branco"]
j = 0
for i, (y0, y1, raio) in enumerate(CAMADAS[:4]):
    for a0 in np.arange(9 - i) * TAU / (9 - i) + i * 0.5:
        b = esfera(420); tam = 0.070 - 0.007 * i
        centro = polar(np.array([a0]), raio * borda(a0, i) + 0.01, y0 - 0.03)[0]
        adicionar(centro + b * tam, b, seq[j % 4], 0.62, j * 1.3); j += 1

# Tronco, estrela e presentes
a = rng.uniform(0, TAU, 2500)
adicionar(polar(a, np.full(2500, 0.11), rng.uniform(0, 0.36, 2500)), polar(a, np.ones(2500), 0), "tronco")
a = rng.uniform(0, TAU, 3500)
ponta = 0.07 + 0.15 * (np.abs(((a / TAU * 5) % 1) - 0.5) * 2) ** 1.3
r = ponta * np.sqrt(rng.uniform(0, 1, 3500))
adicionar(np.stack([np.sin(a) * r, 2.25 + np.cos(a) * r, rng.normal(0, 0.03, 3500)], 1),
          np.array([0, 0, 1.0]), "ouro", 1.0)

def presente(ang, dist, larg, alt, papel, fita):
    k = 3600
    u = rng.uniform(-1, 1, (k, 3)); face = rng.integers(0, 3, k); lado = rng.choice([-1, 1], k)
    u[np.arange(k), face] = lado
    n = np.zeros((k, 3)); n[np.arange(k), face] = lado
    e_fita = ((np.abs(u[:, 0]) < .2) & (face != 0)) | ((np.abs(u[:, 2]) < .2) & (face != 2))
    p = u * [larg / 2, alt / 2, larg / 2] + [0, alt / 2, 0]
    c, s_ = np.cos(ang), np.sin(ang); R = np.array([[c, 0, -s_], [0, 1, 0], [s_, 0, c]])
    p, n = p @ R.T + [np.cos(ang) * dist, 0, np.sin(ang) * dist], n @ R.T
    adicionar(p[~e_fita], n[~e_fita], papel, 0.18); adicionar(p[e_fita], n[e_fita], fita, 0.45)
for g in [(0.3, .74, .30, .22, "vermelho", "ouro"), (1.5, .80, .25, .28, "azul", "branco"),
          (2.7, .72, .32, .18, "branco", "vermelho"), (3.9, .78, .27, .25, "vermelho", "branco"),
          (5.1, .76, .29, .21, "azul", "ouro")]:
    presente(*g)

P, NM = np.concatenate(pontos), np.concatenate(normais)
C, B, F = np.concatenate(cores), np.concatenate(brilhos), np.concatenate(fases)

# Neve (3 profundidades) e estrelas: ciclos inteiros por volta, para o video emendar sem salto
flocos = [(rng.uniform(0, COLS, q), rng.uniform(0, ROWS, q), v, g, n) for q, v, g, n in
          [(110, 1, ".", 2), (60, 2, "+", 4), (26, 3, "*", 7)]]
LUZ = np.array([-0.45, 0.55, 0.70]); LUZ /= np.linalg.norm(LUZ)
ESC = 24.5; ASPECTO = 0.60; CHAO = ROWS - 9; INCL = 0.16

def quadro(f):
    t = f / N
    letra = np.zeros((ROWS, COLS), np.uint8); tom = np.zeros((ROWS, COLS), np.uint8)
    for x0, y0, v, g, nivel in flocos:
        y = ((y0 + v * ROWS * t) % ROWS).astype(int)
        x = (x0 + 1.5 * np.sin(TAU * (v * t + y0 / ROWS))).astype(int) % COLS
        letra[y, x] = RAMPA.index(g); tom[y, x] = ID["neve"] * NIVEIS + nivel
    letra[CHAO + 5, :] = np.where(np.arange(COLS) % 3, RAMPA.index("~"), RAMPA.index("-"))
    tom[CHAO + 5, :] = ID["neve"] * NIVEIS + 2

    c, s = np.cos(TAU * t), np.sin(TAU * t)
    R = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
    p, n = P @ R.T, NM @ R.T
    prof = p[:, 2] + INCL * p[:, 1]
    col = np.round(COLS / 2 + p[:, 0] * ESC / ASPECTO).astype(int)
    lin = np.round(CHAO - (p[:, 1] - INCL * p[:, 2]) * ESC * 0.86).astype(int)
    pisca = 0.72 + 0.28 * np.sin(F - TAU * 6 * t)
    luz = 0.10 + 0.75 * np.clip(n @ LUZ, 0, 1) + 0.13 * np.clip(prof, -1, 1)
    luz = np.clip(np.where(B > 0, B * pisca + 0.45 * luz, luz), 0.04, 1)
    ok = (col >= 0) & (col < COLS) & (lin >= 0) & (lin < ROWS)
    ordem = np.argsort(prof[ok], kind="stable")      # o mais perto e escrito por ultimo e vence
    L, K, V, Q = lin[ok][ordem], col[ok][ordem], luz[ok][ordem], C[ok][ordem]
    letra[L, K] = 1 + (V * (len(RAMPA) - 2)).astype(int)
    tom[L, K] = Q * NIVEIS + (V * (NIVEIS - 1)).round().astype(int)
    return letra, tom

LARG, ALT = 10, 15                     # tamanho de cada letra, em pixels
FONTES = "dejavusansmono,consolas,menlo,liberationmono,couriernew"

def criar_letras():
    """Desenha uma vez cada letra em cada tom; depois e so montar o quadro com numpy."""
    fonte = pygame.font.SysFont(FONTES, 14, bold=True)
    tabela = np.zeros((len(CORES) * NIVEIS, len(RAMPA), LARG, ALT, 3), np.uint8)
    for t in range(len(tabela)):
        forca = 0.28 + 0.72 * (t % NIVEIS) / (NIVEIS - 1)
        cor = [round(v * forca) for v in list(CORES.values())[t // NIVEIS]]
        for g in range(1, len(RAMPA)):
            bloco = pygame.Surface((LARG, ALT))
            img = fonte.render(RAMPA[g], True, cor)
            bloco.blit(img, img.get_rect(center=(LARG // 2, ALT // 2)))
            tabela[t, g] = pygame.surfarray.array3d(bloco)
    return tabela

def criar_ceu(tam):
    faixa = pygame.Surface((1, 3))
    for y, cor in enumerate([(11, 16, 48), (21, 28, 70), (7, 10, 24)]):
        faixa.set_at((0, y), cor)
    return pygame.transform.smoothscale(faixa, tam)

def main():
    pygame.display.init(); pygame.font.init()
    tam = (COLS * LARG, ROWS * ALT)
    monitor = pygame.display.Info()
    zoom = min(1.0, monitor.current_h * 0.85 / tam[1], monitor.current_w * 0.95 / tam[0])
    janela = (int(tam[0] * zoom), int(tam[1] * zoom))
    tela = pygame.display.set_mode(janela, pygame.RESIZABLE)
    pygame.display.set_caption(MENSAGEM)

    letras, ceu = criar_letras(), criar_ceu(tam)
    camada, quadro_final = pygame.Surface(tam), pygame.Surface(tam)
    texto = pygame.font.SysFont(FONTES, 28, bold=True).render(MENSAGEM, True, (255, 224, 138))
    relogio, prontos = pygame.time.Clock(), {}
    pos, veloc, pausa, cheia = 0.0, 1.0, False, False

    while True:
        dt = relogio.tick(FPS) / 1000
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                return pygame.quit()
            if ev.type == pygame.KEYDOWN:
                if ev.key == pygame.K_ESCAPE:
                    return pygame.quit()
                if ev.key == pygame.K_SPACE:
                    pausa = not pausa
                elif ev.key == pygame.K_RIGHT:
                    veloc = min(4.0, veloc + 0.25)
                elif ev.key == pygame.K_LEFT:
                    veloc = max(0.25, veloc - 0.25)
                elif ev.key == pygame.K_f:
                    cheia = not cheia
                    tela = pygame.display.set_mode((0, 0) if cheia else janela,
                                                   pygame.FULLSCREEN if cheia else pygame.RESIZABLE)
        if not pausa:
            pos = (pos + dt * FPS * veloc) % N
        f = int(pos) % N
        if f not in prontos:            # calcula cada quadro uma vez so; na volta seguinte reaproveita
            prontos[f] = quadro(f)
        letra, tom = prontos[f]

        blocos = letras[tom.T, letra.T]  # (coluna, linha, largura, altura, rgb)
        pygame.surfarray.blit_array(camada, blocos.transpose(0, 2, 1, 3, 4).reshape(*tam, 3))
        brilho = pygame.transform.smoothscale(pygame.transform.smoothscale(camada, (COLS, ROWS)), tam)
        quadro_final.blit(ceu, (0, 0))
        quadro_final.blit(brilho, (0, 0), special_flags=pygame.BLEND_RGB_ADD)
        quadro_final.blit(camada, (0, 0), special_flags=pygame.BLEND_RGB_ADD)
        quadro_final.blit(texto, texto.get_rect(midbottom=(tam[0] // 2, tam[1] - 8)))

        w, h = tela.get_size()
        z = min(w / tam[0], h / tam[1])
        alvo = (max(1, int(tam[0] * z)), max(1, int(tam[1] * z)))
        tela.fill((7, 10, 24))
        tela.blit(quadro_final if alvo == tam else pygame.transform.smoothscale(quadro_final, alvo),
                  ((w - alvo[0]) // 2, (h - alvo[1]) // 2))
        pygame.display.flip()

if __name__ == "__main__":
    main()
