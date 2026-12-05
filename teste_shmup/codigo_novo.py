import os
import pygame
import random
import math
from datetime import datetime

pygame.init()

# Janela
LARGURA, ALTURA = 1200, 800
tela = pygame.display.set_mode((LARGURA, ALTURA))
pygame.display.set_caption("teste")

clock = pygame.time.Clock()
#fontes
fonte = pygame.font.Font(None, 20)
fonteG = pygame.font.Font(None, 50)
fonteGG = pygame.font.Font(None, 100)
fonte_titulo = pygame.font.SysFont('arial', 32, bold=True)
fonte_card = pygame.font.SysFont('arial', 20, bold=True)
fonte_pequena = pygame.font.SysFont('arial', 16)
#pasta
pasta = os.path.dirname(os.path.abspath(__file__))

# Carregamento do fundo rolante infinito
caminho_fundo = os.path.join(pasta, "rocky_terrain_02_diff_4k.png")
imag_fundo = pygame.image.load(caminho_fundo).convert()
imag_fundo = pygame.transform.scale(imag_fundo, (LARGURA, ALTURA))
y_fundo = 0
v_fundo = 2

# Carregamento da imagem do rio
caminho_rio = os.path.join(pasta, "rio_fade_v2.png")
imag_rio_base = pygame.image.load(caminho_rio).convert_alpha()
imag_rio_base = pygame.transform.scale(imag_rio_base, (280, 210))

# Carregamento da imagem do fogo (fogo_sem_fundo.png)
caminho_fogo = os.path.join(pasta, "fogo_sem_fundo.png")
imag_fogo_base = pygame.image.load(caminho_fogo).convert_alpha()
imag_fogo_base = pygame.transform.smoothscale(imag_fogo_base, (200, 290))

# Carregamento da imagem da fumaça (nuvem_principal_sem_fundo.png)
caminho_fumaca = os.path.join(pasta, "nuvem_principal_sem_fundo.png")
imag_fumaca_base = pygame.image.load(caminho_fumaca).convert_alpha()

# Carregamento das imagens dos 4 aviões
dados_avioes = [
    ("Gripen", "Gripen_sem_fundo.png"),
    ("Super Tucano", "Super_Tucano_sem_fundo.png"),
    ("AMX", "AMX_sem_fundo.png"),
    ("E2", "E2_sem_fundo.png")
]

nomes_avioes = []
imagens_jogo = []
imagens_menu = []

for nome, arquivo in dados_avioes:
    caminho = os.path.join(pasta, arquivo)
    img_original = pygame.image.load(caminho).convert_alpha()
    nomes_avioes.append(nome)
    imagens_jogo.append(pygame.transform.scale(img_original, (50, 50)))
    imagens_menu.append(pygame.transform.scale(img_original, (120, 120)))

# Função auxiliar para escalar o sprite no tamanho máximo que cabe na caixinha (lar, comp) mantendo proporção
def escalar_maximo_caixa(img, lar_box, comp_box):
    w_orig, h_orig = img.get_size()
    escala = min(lar_box / max(1, w_orig), comp_box / max(1, h_orig))
    nova_lar = max(1, int(round(w_orig * escala)))
    nova_comp = max(1, int(round(h_orig * escala)))
    return pygame.transform.smoothscale(img, (nova_lar, nova_comp))

# Carregamento das imagens dos inimigos e do chefão final
# tipo 0: F-117 (80x60) | tipo 1: SR-71 (40x50 - o do meio, maior velocidade) | tipo 2: B-2 (160x100)
imagens_inimigos_base = [
    pygame.image.load(os.path.join(pasta, "f117_sem_fundo.png")).convert_alpha(),
    pygame.image.load(os.path.join(pasta, "sr71_sem_fundo.png")).convert_alpha(),
    pygame.image.load(os.path.join(pasta, "b2_sem_fundo (1).png")).convert_alpha(),
]
imag_ovni_base = pygame.image.load(os.path.join(pasta, "ovni_sem_fundo.png")).convert_alpha()

# Carregamento da sprite sheet do laser limpa (texture_laser_clean.png - grade 4x3)
caminho_laser = os.path.join(pasta, "texture_laser_clean.png")
sheet_laser = pygame.image.load(caminho_laser).convert_alpha()

COLUNAS_LASER = 4
LINHAS_LASER = 3
largura_frame = sheet_laser.get_width() // COLUNAS_LASER
altura_frame = sheet_laser.get_height() // LINHAS_LASER

frames_laser = []
for linha in range(LINHAS_LASER):
    for coluna in range(COLUNAS_LASER):
        retangulo = pygame.Rect(
            coluna * largura_frame,
            linha * altura_frame,
            largura_frame,
            altura_frame
        )
        frame = sheet_laser.subsurface(retangulo)
        frames_laser.append(frame)

LARGURA_LASER = 110

# Jogador
atk_lv = 0
mult_lv = 0
as_lv = 0
agua = 0
n_bomba = 1
score = 0
moeda = 0
x, y = 400, 300
v_bala_jog = 5
HP_jog = 20
cooldown = 0
AS = 30
bomba_jog_cd = 200
laser_timer = 0

#power ups
powerup_v_y=3
powerup_lar=100
powerup_comp=100
powerup=0
power_up_cost=999
skill_1=0
skill_2=0
skill_3=0
skill_4=0
skill_1_duracao=300
skill_2_duracao=300
skill_3_duracao=300
skill_4_duracao=300
power_up_texto=0

# Inimigo
inimigo_lar = 50
inimigo_comp = 50
v_bala_ini = 4
EClista = [(45, 120), (40, 100), (40, 70)]
EC = 120
n_abate = 0
n_ini_tot = 0
n_ini_spawn = 0
fase = 0
TEMPO_DETONACAO_BOMBA = 120
bomba_cd = 180
bomba_cd_0 = 180
#agua
VAZAO_AGUA = 30     
PONTOS_FOGO = 40 
v_rio = v_fundo
rio_cd = 150
GANHO_AGUA = 12
VEL_MAX = 100     
x_ant, y_ant = pygame.mouse.get_pos()
#fogo
fogo_lar = 200
fogo_comp = 290
fogo_n = 30
RAIO_AGUA = 38     
CUSTO_FOGO = 100  
v_fogo = v_fundo
fogo_cd = 150

end = None

CAMINHO_HISTORICO = os.path.join(pasta, "historico.txt")
aviao_escolhido = ""
tempo_jogo = 0          # em frames (60 = 1 s)
agua_coletada = 0
fogos_apagados = 0
powerups_pegos = 0
historico_salvo = False

# === [MUDANCA BOSS] Variaveis e grupos exclusivos do chefao ===
boss = None
aviso_texto = ""
aviso_timer = 0
grupo_boss = pygame.sprite.Group()
grupo_laser_boss = pygame.sprite.Group()
# === [FIM MUDANCA BOSS] ===

grupo_inter_selecao = pygame.sprite.Group()
grupo_inter_restart = pygame.sprite.Group()
grupo_inter_up = pygame.sprite.Group()
grupo_ini = pygame.sprite.Group()
grupo_bala_jog = pygame.sprite.Group()
grupo_bala_ini = pygame.sprite.Group()
grupo_hit_jog = pygame.sprite.Group()
grupo_hit_ini = pygame.sprite.Group()
grupo_rio = pygame.sprite.Group()
grupo_fogo = pygame.sprite.Group()
grupo_fumaca = pygame.sprite.Group()
grupo_bomba = pygame.sprite.Group()
grupo_bomba_jog = pygame.sprite.Group()
grupo_power_up = pygame.sprite.Group()


# Funções
def recomecar():#marcelo
    # [MUDANCA BOSS] Adicionados boss, aviso_texto e aviso_timer no global
    global moeda, n_abate, n_ini_tot, n_ini_spawn, fase, atk_lv, mult_lv, as_lv, score, agua, jogador, pausado, shop, selecao, end, fogo_cd, rio_cd, EC, n_bomba, laser_timer, y_fundo, boss, aviso_texto, aviso_timer

    moeda = 0
    EC = 120
    powerup=0
    n_abate = 0
    n_ini_tot = 0
    n_ini_spawn = 0
    fase = 0
    atk_lv = 0
    mult_lv = 0
    as_lv = 0
    score = 0
    agua = 0
    powerup=0
    skill_1=0
    skill_2=0
    skill_3=0
    skill_4=0
    n_bomba = 1
    laser_timer = 0
    y_fundo = 0
    rio_cd = 300
    fogo_cd = 420
    jogador.hp = HP_jog
    # === [MUDANCA BOSS] Limpeza do estado e grupos do chefao ===
    boss = None
    aviso_texto = ""
    aviso_timer = 0
    grupo_boss.empty()
    grupo_laser_boss.empty()
    # === [FIM MUDANCA BOSS] ===
    grupo_ini.empty()
    grupo_hit_ini.empty()
    grupo_bala_ini.empty()
    grupo_bala_jog.empty()
    grupo_rio.empty()
    grupo_fogo.empty()
    grupo_fumaca.empty()
    grupo_bomba.empty()
    grupo_bomba_jog.empty()
    grupo_power_up.empty()
    shop = False
    selecao = True
    pausado = True
    end = None
    global aviao_escolhido, tempo_jogo, agua_coletada, fogos_apagados, powerups_pegos, historico_salvo
    aviao_escolhido = ""
    tempo_jogo = 0
    agua_coletada = 0
    fogos_apagados = 0
    powerups_pegos = 0
    historico_salvo = False

def salvar_historico(resultado):#marcelo
    n_partida = 1
    if os.path.exists(CAMINHO_HISTORICO):
        with open(CAMINHO_HISTORICO, "r", encoding="utf-8") as arq:
            n_partida = arq.read().count("=== Partida") + 1

    etapa = "Chefao" if fase >= 4 else str(fase + 1)
    seg = tempo_jogo // 60
    linhas = [
        f"=== Partida {n_partida} - {datetime.now():%d/%m/%Y %H:%M} ===",
        f"Resultado: {resultado}",
        f"Aviao: {aviao_escolhido}",
        f"Fase alcancada: {etapa}",
        f"Tempo de jogo: {seg // 60}min {seg % 60:02d}s",
        f"Inimigos abatidos: {n_abate}",
        f"HP final: {max(0, jogador.hp)}",
        f"Moedas: {moeda}   Score atual: {score}   Score total ganho: {fogos_apagados * PONTOS_FOGO}",
        f"Lv ataque: {atk_lv}   Lv multitiro: {mult_lv}   Lv vel. ataque: {as_lv}",
        f"Bombas restantes: {n_bomba}",
        f"Agua coletada: {agua_coletada}   Fogos apagados: {fogos_apagados}",
        f"Power-ups pegos: {powerups_pegos}",
    ]
    if boss is not None and boss.alive():
        linhas.append(f"HP do chefao: {int(max(0, boss.hp))}/{int(boss.hp_max)}")

    with open(CAMINHO_HISTORICO, "a", encoding="utf-8") as arq:
        arq.write("\n".join(linhas) + "\n\n")

# Classes
class Interface(pygame.sprite.Sprite):#marcelo
    def __init__(self, x, y, lar, comp, *grupos):
        super().__init__(*grupos)
        self.x = x
        self.y = y
        self.lar = lar
        self.comp = comp
        self.image = pygame.Surface((self.lar, self.comp))
        self.image.fill((0, 200, 255))
        self.rect = self.image.get_rect(center=(self.x, self.y))

    def check(self):
        global x_cursor
        global y_cursor
        return (self.x - self.lar / 2 <= x_cursor <= self.x + self.lar / 2 and self.y - self.comp / 2 <= y_cursor <= self.y + self.comp / 2)

class Powerup(pygame.sprite.Sprite):#miguel
    CONFIG = {
        1: ("LASER [T]",   (0, 225, 255),   (12, 42, 62)),
        2: ("MULTITIRO",   (205, 115, 255), (40, 18, 58)),
        3: ("ESCUDO",      (75, 235, 140),  (16, 48, 34)),
        4: ("TIRO RAPIDO", (255, 205, 55),  (58, 42, 12)),
    }

    def __init__(self, x, y, v_x, v_y, lar, comp, tipo, *grupos):
        super().__init__(*grupos)
        self.x_base = float(x)
        self.x = float(x)
        self.y = float(y)
        self.velx = v_x
        self.vely = v_y
        self.lar = lar
        self.comp = comp
        self.tipo = tipo
        self.tick = 0

        self.nome, self.cor, self.cor_fundo = self.CONFIG.get(
            tipo, ("PODER", (200, 120, 200), (40, 25, 45))
        )

        self.tam = min(self.lar, self.comp)
        self.raio = int(self.tam * 0.27)
        self.icone_base = self._criar_icone()

        self.image = pygame.Surface((self.lar, self.comp), pygame.SRCALPHA)
        self.rect = self.image.get_rect(topleft=(int(self.x), int(self.y)))
        self._desenhar_frame()

    def _criar_icone(self):
        tam = self.tam
        cx, cy = tam // 2, tam // 2
        r = self.raio
        surf = pygame.Surface((tam, tam), pygame.SRCALPHA)
        cor_clara = (240, 250, 255)

        if self.tipo == 1:
            # Orbe ciano + feixe de laser
            pygame.draw.circle(surf, self.cor_fundo, (cx, cy), r)
            pygame.draw.circle(surf, self.cor, (cx, cy), r, 3)
            pygame.draw.rect(surf, self.cor, (cx - 5, int(cy - r * 0.65), 10, int(r * 1.3)), border_radius=3)
            pygame.draw.rect(surf, cor_clara, (cx - 2, int(cy - r * 0.65), 4, int(r * 1.3)), border_radius=2)
            pygame.draw.circle(surf, cor_clara, (cx, cy), 4)

        elif self.tipo == 2:
            # Hexagono roxo + 3 disparos em leque
            pts = [
                (cx + r * math.cos(math.radians(60 * i - 30)),
                 cy + r * math.sin(math.radians(60 * i - 30)))
                for i in range(6)
            ]
            pygame.draw.polygon(surf, self.cor_fundo, pts)
            pygame.draw.polygon(surf, self.cor, pts, 3)
            for dx in (-r * 0.44, 0, r * 0.44):
                p_ini = (int(cx + dx * 0.35), int(cy + r * 0.45))
                p_fim = (int(cx + dx), int(cy - r * 0.35))
                pygame.draw.line(surf, self.cor, p_ini, p_fim, 3)
                pygame.draw.circle(surf, cor_clara, p_fim, 3)

        elif self.tipo == 3:
            # Escudo verde + cruz protetora
            pts = [
                (cx, cy - r),
                (cx + r * 0.88, cy - r * 0.60),
                (cx + r * 0.72, cy + r * 0.35),
                (cx, cy + r),
                (cx - r * 0.72, cy + r * 0.35),
                (cx - r * 0.88, cy - r * 0.60),
            ]
            pygame.draw.polygon(surf, self.cor_fundo, pts)
            pygame.draw.polygon(surf, self.cor, pts, 3)
            pygame.draw.rect(surf, cor_clara, (cx - 3, int(cy - r * 0.42), 6, int(r * 0.84)), border_radius=2)
            pygame.draw.rect(surf, cor_clara, (int(cx - r * 0.42), cy - 3, int(r * 0.84), 6), border_radius=2)

        else:
            # Losango dourado + raio de velocidade
            pts = [
                (cx, cy - r * 1.05),
                (cx + r * 0.95, cy),
                (cx, cy + r * 1.05),
                (cx - r * 0.95, cy),
            ]
            pygame.draw.polygon(surf, self.cor_fundo, pts)
            pygame.draw.polygon(surf, self.cor, pts, 3)
            raio_pts = [
                (cx + r * 0.12, cy - r * 0.56),
                (cx - r * 0.36, cy + r * 0.05),
                (cx - r * 0.02, cy + r * 0.05),
                (cx - r * 0.14, cy + r * 0.56),
                (cx + r * 0.36, cy - r * 0.05),
                (cx + r * 0.02, cy - r * 0.05),
            ]
            pygame.draw.polygon(surf, cor_clara, raio_pts)

        return surf

    def _desenhar_frame(self):
        self.image.fill((0, 0, 0, 0))
        cx, cy = self.lar // 2, self.comp // 2

        # Aura externa pulsando
        pulso = math.sin(self.tick * 0.12)
        raio_aura = int(self.raio + 7 + pulso * 4)
        alpha_aura = int(90 + pulso * 45)
        pygame.draw.circle(self.image, (*self.cor, alpha_aura), (cx, cy), raio_aura, 3)

        # Dois brilhos orbitando enquanto cai
        for i in range(2):
            ang_orb = self.tick * 0.09 + i * math.pi
            ox = int(cx + math.cos(ang_orb) * (self.raio + 9))
            oy = int(cy + math.sin(ang_orb) * (self.raio + 9))
            pygame.draw.circle(self.image, (240, 250, 255, 220), (ox, oy), 3)

        # Balanco suave e leve pulsacao de escala
        angulo = math.sin(self.tick * 0.08) * 12
        escala = 1.0 + 0.06 * math.sin(self.tick * 0.14)
        icone_anim = pygame.transform.rotozoom(self.icone_base, angulo, escala)
        self.image.blit(icone_anim, icone_anim.get_rect(center=(cx, cy)))

    def update(self):
        global jogador, powerup, power_up_texto, t_power_up
        self.tick += 1

        # Queda com balanco lateral suave e rebate nas bordas
        self.y += self.vely
        self.x_base += self.velx
        if self.x_base <= 20 or self.x_base >= LARGURA - self.lar - 20:
            self.velx *= -1
        self.x = self.x_base + math.sin(self.tick * 0.08) * 18

        self.rect.x = int(self.x)
        self.rect.y = int(self.y)
        self._desenhar_frame()

        if pygame.sprite.collide_rect(self, jogador):
            powerup = self.tipo
            self.kill()
            t_power_up = fonteG.render(f'{self.nome}!', True, self.cor)
            power_up_texto = 180
        if self.y >= ALTURA:
            self.kill()

class Laser(pygame.sprite.Sprite):#murilo
    def __init__(self, frames, largura=110):
        super().__init__()
        self.frames = frames
        self.largura = largura
        self.frame_atual = 0
        self.vel_anim = 0.5
        self.dano = 0.5
        self.image = self.frames[0]
        self.rect = self.image.get_rect()
        self.hitbox = pygame.Rect(0, 0, 26, 10)

    def update(self, jogador):
        self.frame_atual += self.vel_anim
        if self.frame_atual >= len(self.frames):
            self.frame_atual = 0

        altura_feixe = max(10, jogador.rect.top + 10)
        frame_base = self.frames[int(self.frame_atual)]
        self.image = pygame.transform.scale(frame_base, (self.largura, altura_feixe))
        self.rect = self.image.get_rect(midbottom=(jogador.rect.centerx, jogador.rect.top + 10))

        self.hitbox.width = 26
        self.hitbox.height = altura_feixe
        self.hitbox.midbottom = (jogador.rect.centerx, jogador.rect.top + 10)

        dano_final = self.dano + atk_lv * 0.2
        for ini in list(grupo_ini):
            if self.hitbox.colliderect(ini.rect):
                if isinstance(ini, Boss):
                    if ini.escudo == True:
                        ini.hp -= dano_final / 10
                    else:
                        ini.hp -= dano_final
                else:
                    ini.hp -= dano_final


class Rio(pygame.sprite.Sprite):#murilo
    def __init__(self, x, y, v, *grupos):
        super().__init__(*grupos)
        self.v = v
        angulo = random.randint(0, 360)
        self.image = pygame.transform.rotate(imag_rio_base, angulo)
        self.rect = self.image.get_rect(center=(x, y))
        self.mask = pygame.mask.from_surface(self.image)

    def update(self):
        self.rect.y += self.v
        if self.rect.top >= ALTURA:
            self.kill()

    def esta_sobre_agua(self, px, py):
        if self.rect.collidepoint(px, py):
            rel_x = int(px - self.rect.x)
            rel_y = int(py - self.rect.y)
            return self.mask.get_at((rel_x, rel_y)) == 1
        return False


class Fogo(pygame.sprite.Sprite):#murilo
    def __init__(self, x, y, v, *grupos):
        super().__init__(*grupos)
        self.v = v
        img = imag_fogo_base.copy()
        if random.choice([True, False]):
            img = pygame.transform.flip(img, True, False)
        angulo = random.randint(-20, 20)
        self.image = pygame.transform.rotate(img, angulo)
        self.rect = self.image.get_rect(center=(int(x), int(y)))
        self.y = float(self.rect.y)
        self.x = float(self.rect.x)
        self.mask = pygame.mask.from_surface(self.image)
        self.pixels_iniciais = max(1, self.mask.count())

    def update(self):
        self.y += self.v
        self.rect.y = int(self.y)
        if self.rect.top >= ALTURA:
            self.kill()

    def apagar_trecho(self, p1, p2, raio):
        area_busca = self.rect.inflate(raio * 2, raio * 2)
        if not (area_busca.collidepoint(p1) or area_busca.collidepoint(p2) or area_busca.clipline(p1, p2)):
            return 0

        antes = self.mask.count()
        if antes == 0:
            self.kill()
            return 0

        camada_borracha = pygame.Surface(self.image.get_size(), pygame.SRCALPHA)
        loc1 = (int(p1[0] - self.rect.x), int(p1[1] - self.rect.y))
        loc2 = (int(p2[0] - self.rect.x), int(p2[1] - self.rect.y))

        dist = math.hypot(loc2[0] - loc1[0], loc2[1] - loc1[1])
        passos = max(1, int(dist // max(2, raio // 3)))
        for i in range(passos + 1):
            t = i / passos
            cx = int(loc1[0] + (loc2[0] - loc1[0]) * t)
            cy = int(loc1[1] + (loc2[1] - loc1[1]) * t)
            pygame.draw.circle(camada_borracha, (0, 0, 0, 255), (cx, cy), raio)

        self.image.blit(camada_borracha, (0, 0), special_flags=pygame.BLEND_RGBA_SUB)
        self.mask = pygame.mask.from_surface(self.image)
        depois = self.mask.count()

        removidos = antes - depois
        if removidos > 0:
            # Gera nuvens de fumaca proporcionais ao circulo apagado ao longo do trecho
            qtd_nuvens = min(4, max(1, passos // 2))
            for i in range(qtd_nuvens):
                t = i / max(1, qtd_nuvens - 1) if qtd_nuvens > 1 else 0.5
                sx = p1[0] + (p2[0] - p1[0]) * t + random.uniform(-raio * 0.25, raio * 0.25)
                sy = p1[1] + (p2[1] - p1[1]) * t + random.uniform(-raio * 0.25, raio * 0.25)
                Fumaca(sx, sy, raio, self.v, grupo_fumaca)

        if depois < 120 or depois < self.pixels_iniciais * 0.04:
            self.kill()
            return max(removidos, 1)
        return removidos


class Fumaca(pygame.sprite.Sprite):#murilo
    def __init__(self, x, y, raio_apagado, v_cenario, *grupos):
        super().__init__(*grupos)
        self.x = float(x)
        self.y = float(y)
        # Acompanha o cenario enquanto sobe/deriva levemente como fumaca dissipando
        self.vely = v_cenario - random.uniform(0.6, 1.3)
        self.velx = random.uniform(-0.5, 0.5)

        # Tamanho aproximado do diametro do circulo apagado (2 * raio)
        diametro = int(raio_apagado * random.uniform(1.9, 2.3))
        proporcao = imag_fumaca_base.get_height() / max(1, imag_fumaca_base.get_width())
        largura = max(24, int(diametro * 1.15))
        altura = max(20, int(largura * proporcao * 1.15))

        img = pygame.transform.smoothscale(imag_fumaca_base, (largura, altura))
        if random.choice([True, False]):
            img = pygame.transform.flip(img, True, False)
        angulo = random.randint(-25, 25)
        self.image_base = pygame.transform.rotate(img, angulo)
        self.image = self.image_base.copy()
        self.rect = self.image.get_rect(center=(int(self.x), int(self.y)))

        self.alpha = random.randint(185, 220)
        self.fade_vel = random.uniform(3.2, 4.8)
        self.image.set_alpha(int(self.alpha))

    def update(self):
        self.x += self.velx
        self.y += self.vely
        self.rect.center = (int(self.x), int(self.y))

        self.alpha -= self.fade_vel
        if self.alpha <= 0:
            self.kill()
        else:
            self.image.set_alpha(int(self.alpha))



class BombaArea(pygame.sprite.Sprite):#miguel
    def __init__(self, x, y, raio=100, tempo=TEMPO_DETONACAO_BOMBA, *grupos):
        super().__init__(*grupos)
        self.x = x
        self.y = float(y)
        self.raio = raio
        self.tempo_max = tempo
        self.tempo = tempo
        self.image = pygame.Surface((raio * 2, raio * 2), pygame.SRCALPHA)
        self.rect = self.image.get_rect(center=(int(self.x), int(self.y)))

    def update(self, jogador):
        self.tempo -= 1
        self.image.fill((255, 0, 0, 0))
        progresso = 1 - (self.tempo / self.tempo_max)
        raio_interno = int(self.raio * progresso)
        pygame.draw.circle(self.image, (255, 60, 60, 45), (self.raio, self.raio), self.raio)
        pygame.draw.circle(self.image, (255, 80, 80, 185), (self.raio, self.raio), self.raio, 2)
        pygame.draw.circle(self.image, (255, 180, 0, 120), (self.raio, self.raio), raio_interno)

        if self.tempo <= 0:
            dist = math.hypot(jogador.rect.centerx - self.x, jogador.rect.centery - self.y)
            if dist <= self.raio:
                jogador.hp -= 1
            self.kill()


class BombaJogador(pygame.sprite.Sprite):#miguel
    def __init__(self, x, y, raio=180, tempo=45, *grupos):
        super().__init__(*grupos)
        self.x = float(x)
        self.y = float(y)
        self.vely = 6.5
        self.raio = raio
        self.tempo = tempo
        self.image = pygame.Surface((raio * 2, raio * 2), pygame.SRCALPHA)
        self.rect = self.image.get_rect(center=(int(self.x), int(self.y)))

    def explodir(self):
        global aviso_texto, aviso_timer, boss
        for bala in list(grupo_bala_ini):
            if math.hypot(bala.rect.centerx - self.x, bala.rect.centery - self.y) <= self.raio:
                bala.kill()

        for ini in list(grupo_ini):
            dist = math.hypot(ini.rect.centerx - self.x, ini.rect.centery - self.y)
            if dist <= self.raio + ini.rect.width / 2:
                if isinstance(ini, Boss):
                    if boss.escudo == True:
                        boss.escudo = False
                        aviso_texto = "ESCUDO DO CHEFAO QUEBRADO!"
                        aviso_timer = 120
                    else:
                        ini.hp -= 45
                else:
                    ini.hp -= 999

    def update(self):
        self.y -= self.vely
        self.rect.center = (int(self.x), int(self.y))
        self.tempo -= 1

        self.image.fill((0, 0, 0, 0))
        pygame.draw.circle(self.image, (0, 220, 255, 45), (self.raio, self.raio), self.raio)
        pygame.draw.circle(self.image, (0, 220, 255, 180), (self.raio, self.raio), self.raio, 2)
        pygame.draw.rect(self.image, (255, 180, 50), (self.raio - 6, self.raio - 14, 12, 28))

        atingiu_boss = any(
            isinstance(ini, Boss) and ini.rect.collidepoint(self.x, self.y)
            for ini in grupo_ini
        )
        if self.tempo <= 0 or self.y <= 70 or atingiu_boss:
            self.explodir()
            self.kill()


class Jogador(pygame.sprite.Sprite):#jogador
    def __init__(self, x, y, hp, lar, comp, grupo_hit_ini):
        super().__init__()
        self.hp = int(hp)
        self.lar = lar
        self.comp = comp
        self.grupo_hit_ini = grupo_hit_ini
        self.x = x
        self.y = y
        self.image = pygame.Surface((self.lar, self.comp))
        self.image.fill((0, 200, 255))
        self.rect = self.image.get_rect(center=(self.x, self.y))

    def update(self, x, y):
        global moeda
        global end
        global n_ini_tot
        self.rect.centerx = x
        self.rect.centery = y
        for hit in pygame.sprite.spritecollide(self, self.grupo_hit_ini, True):
            if skill_3==0:
                self.hp -= hit.dano
            if isinstance(hit,Inimigo):
                n_ini_tot += 1
                moeda+=hit.value
        if self.hp < 1:
            end = 'DERROTA'


class Balas(pygame.sprite.Sprite):#marcelo
    def __init__(self, x, y, velx, vely, lar, comp, dano, r, g, b, *grupos):
        super().__init__(*grupos)
        self.dano = dano
        self.velx = velx
        self.vely = vely
        self.lar = lar
        self.comp = comp
        self.x = x
        self.y = y
        self.image = pygame.Surface((self.lar, self.comp))
        self.image.fill((r, g, b))
        self.rect = self.image.get_rect(center=(self.x, self.y))

    def update(self):
        self.y -= self.vely
        self.x += self.velx
        self.rect.x = self.x
        self.rect.y = self.y
        # [MUDANCA BOSS] Limpeza de balas em todas as bordas (antes era apenas self.y <= 0)
        if self.y <= -self.comp or self.y >= ALTURA + self.comp or self.x <= -self.lar or self.x >= LARGURA + self.lar:
            self.kill()


class Inimigo(pygame.sprite.Sprite):#marcelo
    def __init__(self, hp, velx, vely, lar, comp, value, dano, cd, grupo_bala_jog, r, g, b, *grupos, sprite_base=None):
        super().__init__(*grupos)
        self.cd = cd
        self.cd_atual = cd
        self.dano = dano
        self.value = value
        self.hp = float(hp)
        self.velx = velx
        self.vely = vely
        self.lar = lar
        self.comp = comp
        self.grupo_bala_jog = grupo_bala_jog
        self.x = random.randint(0, LARGURA - lar)
        self.y = -comp
        if sprite_base is not None:
            self.image = escalar_maximo_caixa(sprite_base, self.lar, self.comp)
        else:
            self.image = pygame.Surface((self.lar, self.comp))
            self.image.fill((r, g, b))
        self.rect = self.image.get_rect(topleft=(self.x, self.y))

    def update(self):
        global n_ini_tot
        global n_abate
        global moeda
        global jogador
        self.y += self.vely
        self.x += self.velx
        self.rect.x = self.x
        self.rect.y = self.y
        for acerto in pygame.sprite.spritecollide(self, self.grupo_bala_jog, True):
            self.hp -= acerto.dano
        if self.hp <= 0:
            self.kill()
            n_abate += 1
            moeda += self.value
            n_ini_tot += 1
        if self.y >= 800:
            n_ini_tot += 1
            jogador.hp -= 1
            self.kill()
        if self.cd_atual == 0:
            bala_ini = Balas(self.rect.centerx, self.rect.bottom, 0, -v_bala_ini - fase, 5, 10, self.dano, 255, 100, 100, grupo_hit_ini, grupo_bala_ini)
            self.cd_atual = self.cd
        else:
            self.cd_atual -= 1


# === [MUDANCA BOSS] Nova classe LaserBoss e classe Boss reformulada ===
class LaserBoss(pygame.sprite.Sprite):#miguel
    def __init__(self, x_centro, largura=56, tempo_aviso=60, tempo_ativo=70, dano=3, *grupos):
        super().__init__(*grupos)
        self.x_centro = int(x_centro)
        self.largura = largura
        self.tempo_aviso = tempo_aviso
        self.tempo_ativo = tempo_ativo
        self.dano = dano
        self.ativo = False
        self.cd_dano = 0
        self.tick = 0
        self.image = pygame.Surface((self.largura, ALTURA), pygame.SRCALPHA)
        self.rect = self.image.get_rect(midtop=(self.x_centro, 0))
        self.hitbox = pygame.Rect(0, 0, max(16, self.largura - 18), ALTURA)
        self.hitbox.midtop = (self.x_centro, 0)

    def update(self, jogador):
        self.tick += 1
        self.image.fill((0, 0, 0, 0))

        if not self.ativo:
            self.tempo_aviso -= 1
            alpha_faixa = 45 if (self.tick // 6) % 2 == 0 else 85
            pygame.draw.rect(self.image, (255, 60, 60, alpha_faixa), (0, 0, self.largura, ALTURA))
            pygame.draw.line(self.image, (255, 220, 80, 220), (self.largura // 2, 0), (self.largura // 2, ALTURA), 3)
            pygame.draw.line(self.image, (255, 80, 80, 180), (0, 0), (0, ALTURA), 2)
            pygame.draw.line(self.image, (255, 80, 80, 180), (self.largura - 1, 0), (self.largura - 1, ALTURA), 2)
            if self.tempo_aviso <= 0:
                self.ativo = True
        else:
            self.tempo_ativo -= 1
            pulso = (self.tick % 4) * 2
            pygame.draw.rect(self.image, (255, 40, 40, 180), (0, 0, self.largura, ALTURA))
            pygame.draw.rect(
                self.image,
                (255, 160, 60, 220),
                (8 + pulso // 2, 0, max(8, self.largura - 16 - pulso), ALTURA)
            )
            pygame.draw.rect(
                self.image,
                (255, 255, 230, 255),
                (self.largura // 2 - 6, 0, 12, ALTURA)
            )

            if self.cd_dano > 0:
                self.cd_dano -= 1
            elif self.hitbox.colliderect(jogador.rect):
                jogador.hp -= self.dano
                self.cd_dano = 15

            if self.tempo_ativo <= 0:
                self.kill()


class Boss(pygame.sprite.Sprite):#miguel
    def __init__(self, hp, lar, comp, value, dano, cd, grupo_bala_jog, *grupos):
        super().__init__(*grupos)
        self.cd = cd
        self.cd_atual = cd
        self.dano = dano
        self.value = value
        self.hp_max = float(hp)
        self.hp = float(hp)
        self.lar = lar
        self.comp = comp
        self.x = (LARGURA - lar) / 2
        self.y = -comp
        self.y_alvo = 35
        self.entrando = True
        self.velx = 2.5
        self.grupo_bala_jog = grupo_bala_jog
        self.escudo = True
        self.escudo_regenerado = False
        self.fase2 = False

        # Controle do ciclo de ataques e colisao com o jogador
        self.cd_ataque = 90
        self.ultimo_ataque = None
        self.ondas_chuva = 0
        self.cd_onda_chuva = 0
        self.tipo_onda_chuva = 0
        self.cd_colisao_jog = 0
        self.estado_visual = None

        self.image = pygame.Surface((self.lar, self.comp), pygame.SRCALPHA)
        self.rect = self.image.get_rect(topleft=(int(self.x), int(self.y)))
        self.atualizar_visual()

    def atualizar_visual(self):
        self.image.fill((0, 0, 0, 0))
        w, h = self.lar, self.comp

        # Sprite do OVNI escalado no tamanho máximo que cabe na caixa (w x h)
        sprite_ovni = escalar_maximo_caixa(imag_ovni_base, w, h)
        if self.fase2:
            # Realce avermelhado sutil na fase 2
            tint = pygame.Surface(sprite_ovni.get_size(), pygame.SRCALPHA)
            tint.fill((255, 190, 190, 255))
            sprite_ovni = sprite_ovni.copy()
            sprite_ovni.blit(tint, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
        self.image.blit(sprite_ovni, sprite_ovni.get_rect(center=(w // 2, h // 2)))

        # Escudo em uma camada separada (blit preserva o desenho do boss embaixo)
        if self.escudo:
            camada_escudo = pygame.Surface((w, h), pygame.SRCALPHA)
            # Preenchimento sutil sem esconder o chefao
            pygame.draw.ellipse(camada_escudo, (0, 220, 255, 40), (4, 4, w - 8, h - 8))
            # Brilho externo suave + contorno nitido
            pygame.draw.ellipse(camada_escudo, (0, 200, 255, 110), (2, 2, w - 4, h - 4), 7)
            pygame.draw.ellipse(camada_escudo, (120, 250, 255, 235), (4, 4, w - 8, h - 8), 3)
            self.image.blit(camada_escudo, (0, 0))

        self.estado_visual = (self.escudo, self.fase2)

    def disparar_chuva_tiros(self):
        cx = self.x + self.lar / 2
        cy = self.y + self.comp - 10
        vel_y = -(v_bala_ini + (2 if self.fase2 else 1))

        if self.tipo_onda_chuva % 2 == 0:
            # Padrao 1: Leque aberto de projeteis
            qtd = 9 if self.fase2 else 7
            meio = qtd // 2
            for i in range(qtd):
                vel_x = (i - meio) * 1.1
                Balas(cx, cy, vel_x, vel_y, 7, 12, self.dano, 255, 110, 60, grupo_hit_ini, grupo_bala_ini)
        else:
            # Padrao 2: Cortina de tiros pela largura da tela
            qtd = 10 if self.fase2 else 8
            espacamento = LARGURA / qtd
            deslocamento = random.randint(25, int(espacamento) - 25)
            for i in range(qtd):
                px = i * espacamento + deslocamento
                Balas(px, cy - 20, 0, vel_y - 0.5, 7, 14, self.dano, 255, 70, 120, grupo_hit_ini, grupo_bala_ini)

        self.tipo_onda_chuva += 1

    def disparar_lasers(self, jogador):
        qtd = 3 if self.fase2 else 2
        posicoes = [max(60, min(LARGURA - 60, jogador.rect.centerx))]
        tentativas = 0
        while len(posicoes) < qtd and tentativas < 30:
            tentativas += 1
            cand = random.randint(80, LARGURA - 80)
            if all(abs(cand - p) >= 180 for p in posicoes):
                posicoes.append(cand)
        tempo_aviso = 50 if self.fase2 else 65
        for px in posicoes:
            LaserBoss(px, 56, tempo_aviso, 70, 3, grupo_laser_boss)

    def invocar_inimigos(self):
        qtd = 3 if self.fase2 else 2
        for _ in range(qtd):
            tipo = random.randint(0, 2)
            if tipo == 0:
                Inimigo(7, 0, 5, 160, 120, 25, 2, 60, grupo_bala_jog, 150, 150, 150, grupo_ini, grupo_hit_ini, sprite_base=imagens_inimigos_base[0])
            elif tipo == 1:
                Inimigo(2, 0, 6, 40, 50, 15, 3, 900, grupo_bala_jog, 150, 250, 150, grupo_ini, grupo_hit_ini, sprite_base=imagens_inimigos_base[1])
            elif tipo == 2:
                Inimigo(14, 0, 4, 160, 100, 55, 5, 120, grupo_bala_jog, 150, 150, 250, grupo_ini, grupo_hit_ini, sprite_base=imagens_inimigos_base[2])

    def desenhar_barra_vida(self, superficie):
        largura_barra = 520
        altura_barra = 20
        bx = (LARGURA - largura_barra) // 2
        by = 12
        proporcao = max(0.0, self.hp / self.hp_max)

        pygame.draw.rect(superficie, (40, 40, 40), (bx - 2, by - 2, largura_barra + 4, altura_barra + 4))
        cor_barra = (0, 190, 255) if self.escudo else (220, 50, 50)
        pygame.draw.rect(superficie, cor_barra, (bx, by, int(largura_barra * proporcao), altura_barra))
        cor_borda = (100, 240, 255) if self.escudo else (255, 255, 255)
        pygame.draw.rect(superficie, cor_borda, (bx - 2, by - 2, largura_barra + 4, altura_barra + 4), 2)

        status = "CHEFAO - ESCUDO ATIVO (10% DANO)" if self.escudo else "CHEFAO - ESCUDO QUEBRADO"
        texto = fonte.render(f"{status} | HP: {int(max(0, math.ceil(self.hp)))}/{int(self.hp_max)}", True, (240, 240, 240))
        superficie.blit(texto, (bx + (largura_barra - texto.get_width()) // 2, by + 26))

    def update(self, jogador):
        global end, n_ini_tot, n_abate, moeda, aviso_texto, aviso_timer

        # 1. Entrada suave e movimentacao horizontal
        if self.entrando:
            self.y += 2.5
            if self.y >= self.y_alvo:
                self.y = self.y_alvo
                self.entrando = False
                aviso_texto = "CHEFAO FINAL! QUEBRE O ESCUDO!"
                aviso_timer = 150
        else:
            velocidade = 3.8 if self.fase2 else 2.5
            self.x += velocidade if self.velx > 0 else -velocidade
            if self.x <= 40:
                self.x = 40
                self.velx = abs(self.velx)
            elif self.x >= LARGURA - self.lar - 40:
                self.x = LARGURA - self.lar - 40
                self.velx = -abs(self.velx)

        self.rect.x = int(self.x)
        self.rect.y = int(self.y)

        # 2. Dano das balas do jogador (10% quando o escudo esta ativo)
        for acerto in pygame.sprite.spritecollide(self, self.grupo_bala_jog, True):
            if self.escudo:
                self.hp -= acerto.dano * 0.1
            else:
                self.hp -= acerto.dano

        # 3. Regeneracao unica do escudo ao chegar em 50% de vida (se ja tiver sido quebrado)
        if not self.escudo_regenerado and self.hp <= self.hp_max * 0.5:
            self.escudo_regenerado = True
            self.fase2 = True
            if not self.escudo:
                self.escudo = True
                aviso_texto = "50% HP: ESCUDO REGENERADO!"
                aviso_timer = 150
            else:
                aviso_texto = "50% HP: CHEFAO NA FASE 2!"
                aviso_timer = 150

        if self.estado_visual != (self.escudo, self.fase2):
            self.atualizar_visual()

        # 4. Colisao direta com o jogador sem deletar o chefao
        if self.cd_colisao_jog > 0:
            self.cd_colisao_jog -= 1
        elif self.rect.colliderect(jogador.rect):
            jogador.hp -= self.dano * 2
            self.cd_colisao_jog = 45

        # 5. Derrota do chefao
        if self.hp <= 0:
            end = 'VITORIA'
            grupo_laser_boss.empty()
            self.kill()
            n_abate += 1
            moeda += self.value
            n_ini_tot += 1
            return

        # 6. Ciclo organizado de ataques
        if not self.entrando:
            if self.ondas_chuva > 0:
                if self.cd_onda_chuva <= 0:
                    self.disparar_chuva_tiros()
                    self.ondas_chuva -= 1
                    self.cd_onda_chuva = 20 if self.fase2 else 26
                else:
                    self.cd_onda_chuva -= 1
            else:
                if self.cd_ataque <= 0:
                    opcoes = ['chuva', 'laser', 'summon']
                    qtd_minions = sum(1 for ini in grupo_ini if not isinstance(ini, Boss))
                    if qtd_minions >= 6:
                        opcoes.remove('summon')
                    if self.ultimo_ataque in opcoes and len(opcoes) > 1:
                        opcoes.remove(self.ultimo_ataque)

                    escolha = random.choice(opcoes)
                    self.ultimo_ataque = escolha

                    if escolha == 'chuva':
                        self.ondas_chuva = 4 if self.fase2 else 3
                        self.cd_onda_chuva = 0
                        self.cd_ataque = 95 if self.fase2 else 125
                    elif escolha == 'laser':
                        self.disparar_lasers(jogador)
                        self.cd_ataque = 120 if self.fase2 else 145
                    elif escolha == 'summon':
                        self.invocar_inimigos()
                        self.cd_ataque = 110 if self.fase2 else 140
                else:
                    self.cd_ataque -= 1
# === [FIM MUDANCA BOSS] ===


# Botões da loja, restart e seleção de avião#murilo
botoes_avioes = [Interface(225 + 250 * i, 420, 200, 220, grupo_inter_selecao) for i in range(4)]
up1, up2, up3, up4, up5 = [Interface(120 + 240 * i, 400, 200, 200, grupo_inter_up) for i in range(5)]
restart = Interface(600, 600, 200, 100, grupo_inter_restart)

#custos de upgrade#marcelo
up1_c = 50
up2_c = 100
up3_c = 75
up4_c = 60     
up5_c = 80     
HP_COMPRA = 5  

skip = Interface(1150, 750, 100, 100, grupo_inter_up)

jogador = Jogador(600, 400, HP_jog, 50, 50, grupo_hit_ini)
laser = Laser(frames_laser, LARGURA_LASER)

selecao = True
shop = False
pausado = True
rodando = True
dor(600, 400, HP_jog, 50, 50, grupo_hit_ini)
laser = Laser(frames_laser, LARGURA_LASER)

selecao = True
while rodando:
    esq, meio, dir = pygame.mouse.get_pressed()
    x_cursor, y_cursor = pygame.mouse.get_pos()

    if end != None:
        if not historico_salvo:
            salvar_historico(end)
            historico_salvo = True
        shop = False
        pausado = True
        t_ending = fonteGG.render(f'{end}', True, (100, 200, 200))
        tela.blit(t_ending, (450, 350))
        grupo_inter_restart.draw(tela)
        t_restart = fonteG.render('Restart', True, (20, 20, 20))
        tela.blit(t_restart, (535, 580))
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                rodando = False
            elif evento.type == pygame.MOUSEBUTTONUP and evento.button == 1:
                if restart.check():
                    recomecar()

    for evento in pygame.event.get():
        if evento.type == pygame.QUIT:
            rodando = False
        elif evento.type == pygame.KEYDOWN:
            if evento.key == pygame.K_t and selecao == False and pausado == False and skill_1!=0:
                skill_1=0
                laser_timer = 180
        elif evento.type == pygame.MOUSEBUTTONUP and evento.button == 1:
            if selecao == True:
                for i in range(4):
                    if botoes_avioes[i].check():
                        aviao_escolhido = nomes_avioes[i]
                        jogador.image = imagens_jogo[i]
                        selecao = False
                        pausado = False
            elif shop == True:
                if up1.check():
                    if moeda >= up1_c * 2**atk_lv:
                        moeda -= up1_c * 2**atk_lv
                        atk_lv += 1
                elif up2.check():
                    if moeda >= up2_c * 2**mult_lv:
                        moeda -= up2_c * 2**mult_lv
                        mult_lv += 1
                elif up3.check():
                    if moeda >= up3_c * 2**as_lv:
                        moeda -= up3_c * 2**as_lv
                        as_lv += 1
                elif up4.check():
                    if moeda >= up4_c:
                        moeda -= up4_c
                        jogador.hp += HP_COMPRA
                elif up5.check():
                    if moeda >= up5_c:
                        moeda -= up5_c
                        n_bomba += 1
                elif skip.check():
                    shop = False
                    pausado = False
    if pausado == False:
        # Atualiza a posição do fundo rolante infinito
        tempo_jogo += 1
        y_fundo += v_fundo
        teclas = pygame.key.get_pressed()
        if y_fundo >= ALTURA:
            y_fundo = 0

        if fase < 3:
            if EC <= 0 and n_ini_spawn < 15 + 20 * fase:
                tipo = random.randint(0, 2)
                if tipo == 0:
                    inimigo = Inimigo(1 + 2 * fase, 0, 3 + fase, 160, 120, 20 + 2 * fase, 2, 60, grupo_bala_jog, 150, 150, 150, grupo_ini, grupo_hit_ini, sprite_base=imagens_inimigos_base[0])
                elif tipo == 1:
                    inimigo = Inimigo(1, 0, 4 + fase, 40, 50, 10 + 2 * fase, 3, 900, grupo_bala_jog, 150, 250, 150, grupo_ini, grupo_hit_ini, sprite_base=imagens_inimigos_base[1])
                elif tipo == 2:
                    inimigo = Inimigo(5 + 3 * fase, 0, 2 + fase, 160, 100, 50 + 2 * fase, 5, 120, grupo_bala_jog, 150, 150, 250, grupo_ini, grupo_hit_ini, sprite_base=imagens_inimigos_base[2])
                EC = random.randint(*EClista[fase])
                n_ini_spawn += 1
            else:
                EC -= 1
        elif fase == 3:
            fase = 4
            # [MUDANCA BOSS] Boss em grupo_boss e grupo_ini (fora de grupo_hit_ini para nao sumir ao encostar)
            boss = Boss(600, 200, 150, 300, 4, 30, grupo_bala_jog, grupo_boss, grupo_ini)

        if bomba_cd <= 0:
            bomba = BombaArea(x_cursor, y_cursor, 100, TEMPO_DETONACAO_BOMBA, grupo_bomba)
            bomba_cd = bomba_cd_0
        else:
            bomba_cd -= 1

        if cooldown <= 0:
            if esq:
                if skill_2!=0:
                    for mult in range(2*mult_lv + 3):
                        bala_jog = Balas(x_cursor - 3 * mult_lv + 6 * mult, y_cursor, 0, v_bala_jog, 5, 10, 1 + atk_lv, 0, 120, 120, grupo_bala_jog, grupo_hit_jog)
                    cooldown = AS / (2 + as_lv)
                for mult in range(mult_lv + 1):
                    bala_jog = Balas(x_cursor - 3 * mult_lv + 6 * mult, y_cursor, 0, v_bala_jog, 5, 10, 1 + atk_lv, 0, 120, 120, grupo_bala_jog, grupo_hit_jog)
                if skill_4==0:
                    cooldown = AS / (2 + as_lv)
                else:
                    cooldown = AS / (7 + 3*as_lv)
        else:
            cooldown -= 1

        if bomba_jog_cd <= 0:
            if n_bomba > 0:
                if teclas[pygame.K_SPACE]:
                    bomba_jog = BombaJogador(x_cursor, y_cursor, 180, 45, grupo_bomba_jog)
                    bomba_jog_cd = 200
                    n_bomba -= 1
        else:
            bomba_jog_cd -= 1

        # Gera um novo rio com rotação aleatória
        if rio_cd <= 0:#murilo
            x_rio = random.randint(200, 1000)
            rio = Rio(x_rio, -150, v_rio, grupo_rio)
            rio_cd = 360
        else:
            rio_cd -= 1

        grupo_rio.update()
        dx = x_cursor - x_ant
        dy = y_cursor - y_ant
        v_frente = min(v_rio - dy, VEL_MAX)
        sobre_rio = any(r.esta_sobre_agua(x_cursor, y_cursor) for r in grupo_rio)

        if fogo_cd <= 0:
            x_fogo = random.randint(180, LARGURA - 180)
            Fogo(x_fogo, -fogo_comp // 2, v_fogo, grupo_fogo)
            fogo_cd = 420
        else:
            fogo_cd -= 1

        grupo_fogo.update()
        grupo_fumaca.update()

        if dir:#marcelo
            if sobre_rio:
                v_frente = min(v_rio - dy, VEL_MAX)
                if agua < 10000 and v_frente > 0:
                    passos = max(1, int(math.hypot(dx, dy) // 5))
                    sobre = 0
                    for t in range(1, passos + 1):
                        px = x_ant + dx * t / passos
                        py = y_ant + dy * t / passos
                        if any(r.esta_sobre_agua(px, py) for r in grupo_rio):
                            sobre += 1
                    ganho = min(int(GANHO_AGUA * v_frente * sobre / passos), 10000 - agua)
                    agua += ganho
                    agua_coletada += ganho

            elif agua > 0:
                agua = max(0, agua - VAZAO_AGUA)
                ini = (x_ant, y_ant + v_fogo)
                fim = (x_cursor, y_cursor)
                for f in list(grupo_fogo):
                    pixels_apagados = f.apagar_trecho(ini, fim, RAIO_AGUA)
                    if pixels_apagados > 0:
                        score += max(1, int(pixels_apagados * 0.05))
                        fogos_apagados += 1

        agua = min(agua, 10000)
        x_ant, y_ant = x_cursor, y_cursor

        if score>power_up_cost:
            score-=power_up_cost
            power_up=Powerup(random.randint(int(LARGURA/2-100),int(LARGURA/2+100)),0,random.randint(-2,2),powerup_v_y,powerup_lar,powerup_comp,random.randint(1,4),grupo_power_up)
        grupo_power_up.update()

        if powerup!=0:
            powerups_pegos += 1
            if powerup==1:
                skill_1=skill_1_duracao
            elif powerup==2:
                skill_2=skill_2_duracao
            elif powerup==3:
                skill_3=skill_3_duracao
            elif powerup==4:
                skill_4=skill_4_duracao
            powerup=0
        skill_1=max(0,skill_1-1)
        skill_2=max(0,skill_2-1)
        skill_3=max(0,skill_3-1)
        skill_4=max(0,skill_4-1)

        grupo_bomba_jog.update()
        grupo_bala_jog.update()
        grupo_hit_ini.update()
        # === [MUDANCA BOSS] Atualizacao do chefao e seus lasers ===
        grupo_boss.update(jogador)
        grupo_laser_boss.update(jogador)
        # === [FIM MUDANCA BOSS] ===
        jogador.update(x_cursor, y_cursor)

        # Desenha as duas cópias do fundo rolante antes de todos os objetos
        tela.blit(imag_fundo, (0, y_fundo))
        tela.blit(imag_fundo, (0, y_fundo - ALTURA))

        grupo_power_up.draw(tela)
        grupo_rio.draw(tela)
        grupo_fogo.draw(tela)
        grupo_fumaca.draw(tela)
        grupo_bomba.update(jogador)
        grupo_bomba.draw(tela)
        grupo_hit_ini.draw(tela)
        # === [MUDANCA BOSS] Desenho do chefao e seus lasers ===
        grupo_boss.draw(tela)
        grupo_laser_boss.draw(tela)
        # === [FIM MUDANCA BOSS] ===
        grupo_bala_jog.draw(tela)
        grupo_bomba_jog.draw(tela)

        if power_up_texto!=0:
            tela.blit(t_power_up, (LARGURA/2-100, 50))
            power_up_texto-=1

        if laser_timer > 0:#murilo
            laser_timer -= 1
            laser.update(jogador)
            tela.blit(laser.image, laser.rect)

        tela.blit(jogador.image, jogador.rect)

        # === [MUDANCA BOSS] Barra de vida do chefao e avisos na tela ===
        if boss is not None and boss.alive():
            boss.desenhar_barra_vida(tela)
        if aviso_timer > 0:
            aviso_timer -= 1
            t_aviso = fonteG.render(aviso_texto, True, (255, 220, 80))
            tela.blit(t_aviso, ((LARGURA - t_aviso.get_width()) // 2, 220))
        # === [FIM MUDANCA BOSS] ===

        # [MUDANCA BOSS] Adicionado 'fase < 3' para nao abrir a loja durante a batalha contra o chefao
        if fase < 3 and n_ini_tot > 14 + 20 * fase:
            pausado = True
            shop = True
            fase += 1
            EC = 240

    if selecao == True:#murilo
        tela.fill((30, 30, 30))
        t_titulo = fonteG.render('Escolha o seu aviao:', True, (200, 200, 200))
        tela.blit(t_titulo, (430, 180))
        grupo_inter_selecao.draw(tela)
        for i in range(4):
            bx = botoes_avioes[i].x
            by = botoes_avioes[i].y
            tela.blit(imagens_menu[i], (bx - 60, by - 80))
            t_nome = fonte.render(nomes_avioes[i], True, (20, 20, 20))
            tela.blit(t_nome, (bx - 40, by + 70))

    if shop == True:
        saldo = moeda

        w_tela, h_tela = tela.get_size()
        mouse_pos = pygame.mouse.get_pos()
        mouse_click = pygame.mouse.get_pressed()[0]

        # 1. Fundo escuro estilo hangar com grade sutil
        tela.fill((12, 16, 28))
        for gx in range(0, w_tela, 48):
            pygame.draw.line(tela, (20, 28, 46), (gx, 0), (gx, h_tela), 1)
        for gy in range(0, h_tela, 48):
            pygame.draw.line(tela, (20, 28, 46), (0, gy), (w_tela, gy), 1)

        # 2. Cabeçalho com título e status do jogador
        pygame.draw.rect(tela, (18, 24, 42), (0, 0, w_tela, 84))
        pygame.draw.line(tela, (0, 180, 255), (0, 84), (w_tela, 84), 2)

        t_titulo = fonte_titulo.render('HANGAR DE UPGRADES', True, (235, 245, 255))
        t_sub = fonte_pequena.render('Escolha melhorias para a próxima onda', True, (130, 150, 185))
        tela.blit(t_titulo, (36, 14))
        tela.blit(t_sub, (38, 52))

        # Status rápidos no canto superior direito
        status_x = w_tela - 36
        if saldo is not None:
            txt_saldo = fonte_card.render(f'MOEDAS: {saldo}', True, (255, 215, 80))
            box_saldo = pygame.Rect(0, 22, txt_saldo.get_width() + 28, 40)
            box_saldo.right = status_x
            pygame.draw.rect(tela, (36, 32, 20), box_saldo, border_radius=10)
            pygame.draw.rect(tela, (255, 195, 50), box_saldo, 2, border_radius=10)
            tela.blit(txt_saldo, txt_saldo.get_rect(center=box_saldo.center))
            status_x = box_saldo.left - 14

        txt_info = fonte_pequena.render(f'HP: {jogador.hp}   |   BOMBAS: {n_bomba}', True, (190, 210, 235))
        box_info = pygame.Rect(0, 25, txt_info.get_width() + 24, 34)
        box_info.right = status_x
        pygame.draw.rect(tela, (26, 35, 58), box_info, border_radius=8)
        pygame.draw.rect(tela, (55, 75, 115), box_info, 1, border_radius=8)
        tela.blit(txt_info, txt_info.get_rect(center=box_info.center))

        # 3. Configuração dos cards da loja
        itens_loja = [
            {
                'botao': up1,
                'icone': 'ataque',
                'titulo': 'ATAQUE',
                'status': f'Nível {atk_lv}',
                'custo': up1_c * 2**atk_lv,
                'cor': (255, 95, 95),
                'desc': 'Aumenta o dano causado por cada disparo da sua nave.',
            },
            {
                'botao': up2,
                'icone': 'multitiro',
                'titulo': 'MULTITIRO',
                'status': f'Nível {mult_lv}',
                'custo': up2_c * 2**mult_lv,
                'cor': (0, 215, 255),
                'desc': 'Adiciona mais projéteis simultâneos por disparo.',
            },
            {
                'botao': up3,
                'icone': 'velocidade',
                'titulo': 'VEL. ATAQUE',
                'status': f'Nível {as_lv}',
                'custo': up3_c * 2**as_lv,
                'cor': (255, 205, 65),
                'desc': 'Reduz o intervalo entre os tiros da sua nave.',
            },
            {
                'botao': up4,
                'icone': 'vida',
                'titulo': 'VIDA EXTRA',
                'status': f'{jogador.hp} (+{HP_COMPRA})',
                'custo': up4_c,
                'cor': (75, 225, 130),
                'desc': f'Recupera ou aumenta a resistência da nave em +{HP_COMPRA} HP.',
            },
            {
                'botao': up5,
                'icone': 'bomba',
                'titulo': 'BOMBAS',
                'status': f'Qtd: {n_bomba} (+1)',
                'custo': up5_c,
                'cor': (255, 145, 55),
                'desc': 'Adiciona +1 bomba especial para limpar a tela em emergências.',
            },
        ]

        dica_ativa = 'Passe o mouse sobre um upgrade para ver detalhes ou clique em SKIP para continuar.'

        for item in itens_loja:
            botao = item['botao']
            custo = item['custo']
            cor_tema = item['cor']
            pode_comprar = True if saldo is None else saldo >= custo
            hover = botao.rect.collidepoint(mouse_pos)

            if hover:
                dica_ativa = item['desc']

            # Tamanho do card ajustado para não sobrepor os cards vizinhos
            card_w = 212
            card_h = 270
            card = pygame.Rect(0, 0, card_w, card_h)
            card.center = botao.rect.center

            # Sombra fixa + efeito de elevação no hover / clique
            sombra = card.move(0, 8)
            pygame.draw.rect(tela, (6, 9, 16), sombra, border_radius=14)

            desloc_y = 2 if (hover and mouse_click and pode_comprar) else (-6 if hover else 0)
            card.y += desloc_y

            # Cores do card conforme hover e saldo
            cor_fundo = (30, 40, 66) if (hover and pode_comprar) else (22, 29, 48)
            if not pode_comprar:
                cor_fundo = (24, 24, 34)
                cor_borda = (130, 60, 70) if hover else (55, 55, 70)
            else:
                cor_borda = cor_tema if hover else (55, 70, 105)

            pygame.draw.rect(tela, cor_fundo, card, border_radius=14)
            pygame.draw.rect(tela, cor_borda, card, 3 if hover else 2, border_radius=14)

            # Barra colorida no topo do card
            barra_topo = pygame.Rect(card.x + 18, card.y + 6, card.width - 36, 4)
            pygame.draw.rect(tela, cor_tema if pode_comprar else (85, 85, 95), barra_topo, border_radius=2)

            # Título e nível/quantidade
            t_nome = fonte_card.render(item['titulo'], True, (240, 245, 255) if pode_comprar else (140, 145, 160))
            t_stat = fonte_pequena.render(item['status'], True, cor_tema if pode_comprar else (115, 120, 135))
            tela.blit(t_nome, t_nome.get_rect(centerx=card.centerx, top=card.top + 18))
            tela.blit(t_stat, t_stat.get_rect(centerx=card.centerx, top=card.top + 46))

            # Moldura central do ícone
            cx = card.centerx
            cy = (card.top + 68 + card.bottom - 56) // 2
            box_icone = pygame.Rect(0, 0, 68, 68)
            box_icone.center = (cx, cy)
            pygame.draw.rect(tela, (15, 20, 34), box_icone, border_radius=12)
            pygame.draw.rect(tela, cor_tema if hover else (45, 58, 88), box_icone, 2, border_radius=12)

            # Ícones desenhados direto no Pygame
            cor_ic = cor_tema if pode_comprar else (95, 100, 115)
            if item['icone'] == 'ataque':
                pygame.draw.polygon(tela, cor_ic, [
                    (cx, cy - 18), (cx + 12, cy + 4), (cx + 4, cy + 4),
                    (cx + 4, cy + 16), (cx - 4, cy + 16), (cx - 4, cy + 4), (cx - 12, cy + 4)
                ])
            elif item['icone'] == 'multitiro':
                for dx_ic in (-14, 0, 14):
                    pygame.draw.line(tela, cor_ic, (cx + dx_ic // 2, cy + 14), (cx + dx_ic, cy - 12), 4)
                    pygame.draw.circle(tela, (235, 250, 255) if pode_comprar else (130, 135, 145), (cx + dx_ic, cy - 12), 4)
            elif item['icone'] == 'velocidade':
                pygame.draw.polygon(tela, cor_ic, [
                    (cx + 4, cy - 18), (cx - 10, cy + 2), (cx, cy + 2),
                    (cx - 4, cy + 18), (cx + 10, cy - 2), (cx, cy - 2)
                ])
            elif item['icone'] == 'vida':
                pygame.draw.rect(tela, cor_ic, (cx - 6, cy - 16, 12, 32), border_radius=3)
                pygame.draw.rect(tela, cor_ic, (cx - 16, cy - 6, 32, 12), border_radius=3)
            elif item['icone'] == 'bomba':
                pygame.draw.circle(tela, cor_ic, (cx, cy + 4), 14)
                pygame.draw.circle(tela, (255, 235, 190) if pode_comprar else (140, 140, 140), (cx - 4, cy), 4)
                pygame.draw.line(tela, (210, 210, 210), (cx + 4, cy - 9), (cx + 10, cy - 16), 3)
                pygame.draw.circle(tela, (255, 240, 100) if pode_comprar else (140, 140, 140), (cx + 11, cy - 17), 4)

            # Botão de custo na base do card
            btn_preco = pygame.Rect(card.x + 16, card.bottom - 48, card.width - 32, 34)
            if not pode_comprar:
                cor_btn, txt_btn, cor_txt = (65, 28, 36), f'Falta • {custo}', (255, 140, 140)
            elif hover:
                cor_btn, txt_btn, cor_txt = cor_tema, f'COMPRAR • {custo}', (15, 20, 30)
            else:
                cor_btn, txt_btn, cor_txt = (34, 48, 76), f'Custo: {custo}', (255, 220, 100)

            pygame.draw.rect(tela, cor_btn, btn_preco, border_radius=8)
            t_custo = fonte_pequena.render(txt_btn, True, cor_txt)
            tela.blit(t_custo, t_custo.get_rect(center=btn_preco.center))

        # 4. Barra de descrição no rodapé
        barra_dica = pygame.Rect(36, h_tela - 64, min(w_tela - 240, 900), 42)
        pygame.draw.rect(tela, (18, 25, 44), barra_dica, border_radius=10)
        pygame.draw.rect(tela, (45, 65, 105), barra_dica, 1, border_radius=10)
        t_dica = fonte_pequena.render(dica_ativa, True, (195, 215, 240))
        tela.blit(t_dica, (barra_dica.x + 16, barra_dica.centery - t_dica.get_height() // 2))

        # 5. Botão SKIP estilizado
        botoes_up = {up1, up2, up3, up4, up5}
        botao_skip = next((s for s in grupo_inter_up if s not in botoes_up), None)
        skip_rect = botao_skip.rect if botao_skip else pygame.Rect(1115, 735, 130, 50)
        hover_skip = skip_rect.collidepoint(mouse_pos)

        skip_draw = skip_rect.move(0, 2 if (hover_skip and mouse_click) else (-3 if hover_skip else 0))
        pygame.draw.rect(tela, (0, 185, 240) if hover_skip else (38, 52, 82), skip_draw, border_radius=10)
        pygame.draw.rect(tela, (150, 235, 255) if hover_skip else (90, 120, 175), skip_draw, 2, border_radius=10)
        t_inter_skip = fonte_card.render('SKIP >>', True, (12, 18, 30) if hover_skip else (235, 245, 255))
        tela.blit(t_inter_skip, t_inter_skip.get_rect(center=skip_draw.center))

    # HUD principal exibido apenas durante o jogo (não sobrepõe a loja nem a tela final)
    if selecao == False and shop == False and end is None:
        # --- PAINEL ESQUERDO: HP, ÁGUA E SCORE ---
        hud_esq = pygame.Surface((264, 146), pygame.SRCALPHA)
        pygame.draw.rect(hud_esq, (12, 18, 32, 195), (0, 0, 264, 146), border_radius=12)
        pygame.draw.rect(hud_esq, (55, 85, 130, 210), (0, 0, 264, 146), 1, border_radius=12)

        # 1) HP
        prop_hp = max(0.0, min(1.0, jogador.hp / max(1, HP_jog)))
        cor_hp = (75, 225, 130) if prop_hp > 0.5 else ((255, 200, 65) if prop_hp > 0.25 else (255, 80, 80))
        pygame.draw.rect(hud_esq, cor_hp, (18, 14, 4, 12), border_radius=1)
        pygame.draw.rect(hud_esq, cor_hp, (14, 18, 12, 4), border_radius=1)
        lbl_hp = fonte_pequena.render('HP', True, (215, 225, 245))
        val_hp = fonte_pequena.render(f'{jogador.hp}', True, cor_hp)
        hud_esq.blit(lbl_hp, (34, 11))
        hud_esq.blit(val_hp, (250 - val_hp.get_width(), 11))
        pygame.draw.rect(hud_esq, (25, 34, 54, 230), (14, 33, 236, 8), border_radius=4)
        if prop_hp > 0:
            pygame.draw.rect(hud_esq, cor_hp, (14, 33, max(6, int(236 * prop_hp)), 8), border_radius=4)

        # 2) ÁGUA
        prop_agua = max(0.0, min(1.0, agua / 10000))
        cor_agua = (0, 205, 255)
        pygame.draw.polygon(hud_esq, cor_agua, [(20, 56), (25, 64), (15, 64)])
        pygame.draw.circle(hud_esq, cor_agua, (20, 65), 5)
        lbl_agua = fonte_pequena.render('ÁGUA', True, (215, 225, 245))
        val_agua = fonte_pequena.render(f'{agua}', True, cor_agua)
        hud_esq.blit(lbl_agua, (34, 55))
        hud_esq.blit(val_agua, (250 - val_agua.get_width(), 55))
        pygame.draw.rect(hud_esq, (25, 34, 54, 230), (14, 77, 236, 8), border_radius=4)
        if prop_agua > 0:
            pygame.draw.rect(hud_esq, cor_agua, (14, 77, max(6, int(236 * prop_agua)), 8), border_radius=4)

        # 3) SCORE
        prop_score = max(0.0, min(1.0, score / max(1, power_up_cost)))
        cor_score = (195, 130, 255)
        pygame.draw.polygon(hud_esq, cor_score, [(20, 101), (26, 107), (20, 113), (14, 107)])
        lbl_score = fonte_pequena.render('SCORE', True, (215, 225, 245))
        val_score = fonte_pequena.render(f'{score}', True, cor_score)
        hud_esq.blit(lbl_score, (34, 99))
        hud_esq.blit(val_score, (250 - val_score.get_width(), 99))
        pygame.draw.rect(hud_esq, (25, 34, 54, 230), (14, 121, 236, 8), border_radius=4)
        if prop_score > 0:
            pygame.draw.rect(hud_esq, cor_score, (14, 121, max(6, int(236 * prop_score)), 8), border_radius=4)

        tela.blit(hud_esq, (16, 14))

        # --- BADGES INFERIORES: BOMBAS E LASER ---
        # Badge de Bombas
        badge_bomba = pygame.Surface((128, 34), pygame.SRCALPHA)
        cor_borda_b = (255, 155, 65, 220) if n_bomba > 0 else (65, 75, 100, 180)
        pygame.draw.rect(badge_bomba, (12, 18, 32, 195), (0, 0, 128, 34), border_radius=10)
        pygame.draw.rect(badge_bomba, cor_borda_b, (0, 0, 128, 34), 1, border_radius=10)
        cor_ic_b = (255, 155, 65) if n_bomba > 0 else (110, 120, 140)
        pygame.draw.circle(badge_bomba, cor_ic_b, (18, 19), 7)
        pygame.draw.line(badge_bomba, (220, 220, 220), (22, 13), (26, 9), 2)
        t_b = fonte_pequena.render(f'BOMBA: {n_bomba}', True, (235, 240, 250) if n_bomba > 0 else (140, 150, 170))
        badge_bomba.blit(t_b, (34, (34 - t_b.get_height()) // 2))
        tela.blit(badge_bomba, (16, 168))

        # Badge do Laser (acende quando a skill do laser está disponível ou ativa)
        laser_pronto = (skill_1 > 0 or laser_timer > 0)
        badge_laser = pygame.Surface((128, 34), pygame.SRCALPHA)
        cor_fundo_l = (14, 42, 62, 215) if laser_pronto else (12, 18, 32, 185)
        cor_borda_l = (0, 225, 255, 240) if laser_pronto else (55, 80, 115, 180)
        pygame.draw.rect(badge_laser, cor_fundo_l, (0, 0, 128, 34), border_radius=10)
        pygame.draw.rect(badge_laser, cor_borda_l, (0, 0, 128, 34), 1, border_radius=10)
        cor_ic_l = (100, 240, 255) if laser_pronto else (95, 125, 155)
        pygame.draw.polygon(badge_laser, cor_ic_l, [(20, 8), (13, 18), (19, 18), (16, 26), (24, 16), (18, 16)])
        t_l = fonte_pequena.render('LASER [T]', True, (220, 250, 255) if laser_pronto else (145, 165, 195))
        badge_laser.blit(t_l, (34, (34 - t_l.get_height()) // 2))
        tela.blit(badge_laser, (152, 168))

        # --- PAINEL DIREITO: MOEDAS E ABATES ---
        hud_dir = pygame.Surface((230, 88), pygame.SRCALPHA)
        pygame.draw.rect(hud_dir, (12, 18, 32, 195), (0, 0, 230, 88), border_radius=12)
        pygame.draw.rect(hud_dir, (55, 85, 130, 210), (0, 0, 230, 88), 1, border_radius=12)

        # Moedas
        pygame.draw.circle(hud_dir, (255, 200, 50), (24, 24), 9)
        pygame.draw.circle(hud_dir, (255, 235, 140), (24, 24), 5, 2)
        lbl_moeda = fonte_pequena.render('MOEDAS', True, (195, 205, 225))
        val_moeda = fonte_card.render(f'{moeda}', True, (255, 215, 80))
        hud_dir.blit(lbl_moeda, (42, 15))
        hud_dir.blit(val_moeda, (216 - val_moeda.get_width(), 12))

        # Linha divisória
        pygame.draw.line(hud_dir, (45, 65, 100, 180), (14, 44), (216, 44), 1)

        # Inimigos abatidos
        pygame.draw.circle(hud_dir, (255, 95, 95), (24, 65), 8, 2)
        pygame.draw.line(hud_dir, (255, 95, 95), (24, 54), (24, 76), 1)
        pygame.draw.line(hud_dir, (255, 95, 95), (13, 65), (35, 65), 1)
        lbl_abate = fonte_pequena.render('ABATES', True, (195, 205, 225))
        val_abate = fonte_card.render(f'{n_abate}', True, (235, 245, 255))
        hud_dir.blit(lbl_abate, (42, 56))
        hud_dir.blit(val_abate, (216 - val_abate.get_width(), 53))

        tela.blit(hud_dir, (LARGURA - 246, 14))

    pygame.display.flip()
    clock.tick(60)

if not selecao and end is None and not historico_salvo:
    salvar_historico("ABANDONO")

pygame.quit()
