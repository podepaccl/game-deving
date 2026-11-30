import os
import pygame
import random
import math

pygame.init()

# Janela
LARGURA, ALTURA = 1200, 800
tela = pygame.display.set_mode((LARGURA, ALTURA))
pygame.display.set_caption("teste")

clock = pygame.time.Clock()
fonte = pygame.font.Font(None, 20)
fonteG = pygame.font.Font(None, 50)
fonteGG = pygame.font.Font(None, 100)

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

# Carregamento das imagens e atributos (Nome, Arquivo, Velocidade V, Dano D)
dados_avioes = [
    ("Gripen", "Gripen_sem_fundo.png", 1, 1),
    ("Super Tucano", "Super_Tucano_sem_fundo.png", 0.7, 1.3),
    ("AMX", "AMX_sem_fundo.png", 0.4, 1.7),
    ("E2", "E2_sem_fundo.png", 0.1, 2)
]

nomes_avioes = []
imagens_jogo = []
imagens_menu = []
velocidades_avioes = []
danos_avioes = []

for nome, arquivo, vel, dano in dados_avioes:
    caminho = os.path.join(pasta, arquivo)
    img_original = pygame.image.load(caminho).convert_alpha()
    nomes_avioes.append(nome)
    imagens_jogo.append(pygame.transform.scale(img_original, (50, 50)))
    imagens_menu.append(pygame.transform.scale(img_original, (120, 120)))
    velocidades_avioes.append(vel)
    danos_avioes.append(dano)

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

vel_mult = 1.0   # Coeficiente de velocidade (V) do avião escolhido (1 = normal do mouse)
dano_mult = 1.0  # Multiplicador de dano (D) do avião escolhido

n_bomba = 1
score = 0
moeda = 0
x, y = 400, 300
v_bala_jog = 5

HP_jog = 99

cooldown = 0
AS = 30

bomba_jog_cd = 200
laser_timer = 0

x_1 = -30
y_1 = -30
x_2 = -30
y_2 = -30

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

v_rio = v_fundo
rio_cd = 150

fogo_lar = 20
fogo_comp = 8
fogo_n = 30
v_fogo = 3
fogo_cd = 150

end = None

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
grupo_fogo_0 = pygame.sprite.Group()
grupo_fogo_1 = pygame.sprite.Group()
grupo_bomba = pygame.sprite.Group()
grupo_bomba_jog = pygame.sprite.Group()


# Funções
def recomecar():
    global moeda, n_abate, n_ini_tot, n_ini_spawn, fase, atk_lv, mult_lv, as_lv, score, agua, jogador, pausado, shop, selecao, end, fogo_cd, rio_cd, EC, n_bomba, laser_timer, y_fundo

    moeda = 0
    EC = 120
    n_abate = 0
    n_ini_tot = 0
    n_ini_spawn = 0
    fase = 0
    atk_lv = 0
    mult_lv = 0
    as_lv = 0
    score = 0
    agua = 0
    n_bomba = 1
    laser_timer = 0
    y_fundo = 0
    rio_cd = 300
    fogo_cd = 420
    jogador.hp = HP_jog
    grupo_ini.empty()
    grupo_hit_ini.empty()
    grupo_bala_ini.empty()
    grupo_bala_jog.empty()
    grupo_rio.empty()
    grupo_fogo.empty()
    grupo_fogo_0.empty()
    grupo_fogo_1.empty()
    grupo_bomba.empty()
    grupo_bomba_jog.empty()
    shop = False
    selecao = True
    pausado = True
    end = None


# Classes
class Interface(pygame.sprite.Sprite):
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


class Laser(pygame.sprite.Sprite):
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

        dano_final = (self.dano + atk_lv * 0.2) * dano_mult
        for ini in list(grupo_ini):
            if self.hitbox.colliderect(ini.rect):
                if isinstance(ini, Boss):
                    if ini.escudo == True:
                        ini.hp -= dano_final / 10
                    else:
                        ini.hp -= dano_final
                else:
                    ini.hp -= dano_final


class Rio(pygame.sprite.Sprite):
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


class Fogo(pygame.sprite.Sprite):
    def __init__(self, x, y, comp, lar, v, r, g, b, *grupos):
        super().__init__(*grupos)
        self.v = v
        self.y = y
        self.x = x
        self.lar = lar
        self.comp = lar
        self.image = pygame.Surface((self.lar, self.comp))
        self.image.fill((r, g, b))
        self.rect = self.image.get_rect(center=(self.x, self.y))

    def update(self):
        self.y += self.v
        self.rect.y = self.y
        if self.y >= 800 + self.comp / 2:
            self.kill()

    def check(self, px, py):
        if -self.comp <= 2 * (py - self.y) <= self.comp:
            if -self.lar <= 2 * (px - self.x) <= self.lar:
                grupo_fogo_0.add(self)

    def save(self):
        grupo_fogo_1.empty()
        grupo_fogo_1.add(self)
        grupo_fogo_0.empty()

    def linha(self, x):
        return self.lar - 2 * abs(x - self.x)


class BombaArea(pygame.sprite.Sprite):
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


class BombaJogador(pygame.sprite.Sprite):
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
                        ini.hp -= 45 * dano_mult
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


class Jogador(pygame.sprite.Sprite):
    def __init__(self, x, y, hp, lar, comp, grupo_hit_ini):
        super().__init__()
        self.hp = int(hp)
        self.lar = lar
        self.comp = comp
        self.grupo_hit_ini = grupo_hit_ini
        self.x = float(x)
        self.y = float(y)
        self.image = pygame.Surface((self.lar, self.comp))
        self.image.fill((0, 200, 255))
        self.rect = self.image.get_rect(center=(int(self.x), int(self.y)))

    def update(self, destino_x, destino_y):
        global end
        global n_ini_tot

        self.x += (destino_x - self.x) * vel_mult
        self.y += (destino_y - self.y) * vel_mult

        self.rect.centerx = int(self.x)
        self.rect.centery = int(self.y)

        for hit in pygame.sprite.spritecollide(self, self.grupo_hit_ini, True):
            self.hp -= hit.dano
            n_ini_tot += 1
        if self.hp < 1:
            end = 'DERROTA'


class Balas(pygame.sprite.Sprite):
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
        if self.y <= 0:
            self.kill()


class Inimigo(pygame.sprite.Sprite):
    def __init__(self, hp, velx, vely, lar, comp, value, dano, cd, grupo_bala_jog, r, g, b, *grupos):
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
            bala_ini = Balas(self.x + self.lar / 2, self.y + self.comp, 0, -v_bala_ini - fase, 5, 10, self.dano, 255, 100, 100, grupo_hit_ini, grupo_bala_ini)
            self.cd_atual = self.cd
        else:
            self.cd_atual -= 1


class Boss(pygame.sprite.Sprite):
    def __init__(self, hp, lar, comp, value, dano, cd, grupo_bala_jog, *grupos):
        super().__init__(*grupos)
        self.cd = cd
        self.cd_atual = cd
        self.dano = dano
        self.value = value
        self.hp = float(hp)
        self.lar = lar
        self.comp = comp
        self.x = (LARGURA - lar) / 2
        self.y = 0
        self.grupo_bala_jog = grupo_bala_jog
        self.image = pygame.Surface((self.lar, self.comp))
        self.image.fill((0, 200, 255))
        self.rect = self.image.get_rect(topleft=(self.x, self.y))
        self.escudo = True

    def update(self):
        global end
        global n_ini_tot
        global n_abate
        global moeda
        self.rect.x = self.x
        self.rect.y = self.y
        for acerto in pygame.sprite.spritecollide(self, self.grupo_bala_jog, True):
            if self.escudo == True:
                self.hp -= acerto.dano / 10
            else:
                self.hp -= acerto.dano
        if self.hp <= 0:
            end = 'VITORIA'
            self.kill()
            n_abate += 1
            moeda += self.value
            n_ini_tot += 1
        if self.cd_atual == 0:
            bala_ini = Balas(self.x + self.lar / 2, self.y + self.comp, 0, -v_bala_ini, 5, 10, self.dano, 255, 100, 100, grupo_hit_ini, grupo_bala_ini)
            self.cd_atual = self.cd
        else:
            self.cd_atual -= 1


# Botões da loja, restart e seleção de avião
botoes_avioes = [Interface(225 + 250 * i, 420, 200, 240, grupo_inter_selecao) for i in range(4)]
up1, up2, up3 = [Interface(250 + 350 * i, 400, 200, 200, grupo_inter_up) for i in range(3)]
restart = Interface(600, 600, 200, 100, grupo_inter_restart)

up1_c = 50
up2_c = 100
up3_c = 75

skip = Interface(1150, 750, 100, 100, grupo_inter_up)

jogador = Jogador(600, 400, HP_jog, 50, 50, grupo_hit_ini)
laser = Laser(frames_laser, LARGURA_LASER)

selecao = True
shop = False
pausado = True
rodando = True

while rodando:
    esq, meio, dir = pygame.mouse.get_pressed()
    x_cursor, y_cursor = pygame.mouse.get_pos()

    if end != None:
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
            if evento.key == pygame.K_t and selecao == False and pausado == False:
                laser_timer = 180
        elif evento.type == pygame.MOUSEBUTTONUP and evento.button == 1:
            if selecao == True:
                for i in range(4):
                    if botoes_avioes[i].check():
                        jogador.image = imagens_jogo[i]
                        vel_mult = velocidades_avioes[i]
                        dano_mult = danos_avioes[i]
                        jogador.x = float(x_cursor)
                        jogador.y = float(y_cursor)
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
                elif skip.check():
                    shop = False
                    pausado = False

    if pausado == False:
        # Atualiza posição do jogador com base na velocidade V do avião
        jogador.update(x_cursor, y_cursor)
        x_aviao = jogador.rect.centerx
        y_aviao = jogador.rect.centery

        # Atualiza a posição do fundo rolante infinito
        y_fundo += v_fundo
        if y_fundo >= ALTURA:
            y_fundo = 0

        if fase < 3:
            if EC <= 0 and n_ini_spawn < 5 + 20 * fase:
                tipo = random.randint(0, 2)
                if tipo == 0:
                    inimigo = Inimigo(1 + 2 * fase, 0, 3 + fase, 80, 60, 20 + 2 * fase, 2, 60, grupo_bala_jog, 150, 150, 150, grupo_ini, grupo_hit_ini)
                elif tipo == 1:
                    inimigo = Inimigo(1, 0, 4 + fase, 40, 50, 10 + 2 * fase, 3, 900, grupo_bala_jog, 150, 250, 150, grupo_ini, grupo_hit_ini)
                elif tipo == 2:
                    inimigo = Inimigo(5 + 3 * fase, 0, 2 + fase, 160, 100, 50 + 2 * fase, 5, 120, grupo_bala_jog, 150, 150, 250, grupo_ini, grupo_hit_ini)
                EC = random.randint(*EClista[fase])
                n_ini_spawn += 1
            else:
                EC -= 1
        elif fase == 3:
            fase = 4
            boss = Boss(100, 200, 200, 300, 10, 30, grupo_bala_jog, grupo_hit_ini, grupo_ini)

        if bomba_cd <= 0:
            bomba = BombaArea(x_aviao, y_aviao, 100, TEMPO_DETONACAO_BOMBA, grupo_bomba)
            bomba_cd = bomba_cd_0
        else:
            bomba_cd -= 1

        if cooldown <= 0:
            if esq:
                dano_tiro = (1 + atk_lv) * dano_mult
                for mult in range(mult_lv + 1):
                    bala_jog = Balas(x_aviao - 3 * mult_lv + 6 * mult, y_aviao, 0, v_bala_jog, 5, 10, dano_tiro, 0, 120, 120, grupo_bala_jog, grupo_hit_jog)
                cooldown = AS / (2 + as_lv)
        else:
            cooldown -= 1

        if bomba_jog_cd <= 0:
            if n_bomba > 0:
                if dir:
                    bomba_jog = BombaJogador(x_aviao, y_aviao, 180, 45, grupo_bomba_jog)
                    bomba_jog_cd = 200
                    n_bomba -= 1
        else:
            bomba_jog_cd -= 1

        # Gera um novo rio com rotação aleatória
        if rio_cd <= 0:
            x_rio = random.randint(200, 1000)
            rio = Rio(x_rio, -150, v_rio, grupo_rio)
            rio_cd = 360
        else:
            rio_cd -= 1

        grupo_rio.update()
        if agua < 10000:
            if dir == True:
                for b in grupo_rio:
                    if b.esta_sobre_agua(x_aviao, y_aviao):
                        agua += 25
        if agua > 10000:
            agua = 10000

        if fogo_cd <= 0:
            x_fogo = random.randint(100, 1100)
            delta_x_fogo = random.randint(-3, 3)
            for a in range(fogo_n):
                fogo = Fogo(x_fogo + a * delta_x_fogo + random.randint(-1, 1), -fogo_comp / 2 - a * fogo_comp, fogo_comp, fogo_lar, v_fogo, 255, 0, 0, grupo_fogo)
            fogo_cd = 420
        else:
            fogo_cd -= 1

        grupo_fogo.update()

        if dir == True:
            for b in grupo_fogo_0:
                b.save()
            for b in grupo_fogo:
                b.check(x_aviao, y_aviao)
            if len(grupo_fogo_0) != 0 and len(grupo_fogo_1) != 0:
                for b in grupo_fogo_0:
                    b.kill()
                if y_aviao - v_fogo < y_2:
                    for b in grupo_fogo_0:
                        linha1 = b.linha(x_aviao)
                    for b in grupo_fogo_1:
                        linha2 = b.linha(x_2)
                    agua -= (linha1 + linha2) * (-y_aviao + v_fogo + y_2)
                    score += (linha1 + linha2) * (-y_aviao + v_fogo + y_2)
            x_2 = x_aviao
            y_2 = y_aviao
        else:
            x_2 = -30
            y_2 = -30

        grupo_bomba_jog.update()
        grupo_bala_jog.update()
        grupo_hit_ini.update()

        # Desenha as duas cópias do fundo rolante antes de todos os objetos
        tela.blit(imag_fundo, (0, y_fundo))
        tela.blit(imag_fundo, (0, y_fundo - ALTURA))

        grupo_rio.draw(tela)
        grupo_fogo.draw(tela)
        grupo_bomba.update(jogador)
        grupo_bomba.draw(tela)
        grupo_hit_ini.draw(tela)
        grupo_bala_jog.draw(tela)
        grupo_bomba_jog.draw(tela)

        if laser_timer > 0:
            laser_timer -= 1
            laser.update(jogador)
            tela.blit(laser.image, laser.rect)

        tela.blit(jogador.image, jogador.rect)

        if n_ini_tot > 4 + 20 * fase:
            pausado = True
            shop = True
            fase += 1
            EC = 240

    if selecao == True:
        tela.fill((30, 30, 30))
        t_titulo = fonteG.render('Escolha o seu aviao:', True, (200, 200, 200))
        tela.blit(t_titulo, (430, 180))
        grupo_inter_selecao.draw(tela)
        for i in range(4):
            bx = botoes_avioes[i].x
            by = botoes_avioes[i].y
            tela.blit(imagens_menu[i], (bx - 60, by - 90))
            t_nome = fonte.render(nomes_avioes[i], True, (20, 20, 20))
            t_stats = fonte.render(f'V: {velocidades_avioes[i]}  |  D: {danos_avioes[i]}', True, (20, 20, 20))
            tela.blit(t_nome, (bx - 45, by + 50))
            tela.blit(t_stats, (bx - 55, by + 75))

    if shop == True:
        tela.fill((30, 30, 30))
        grupo_inter_up.draw(tela)
        t_inter_up1_lv = fonte.render(f'level de ataque: {atk_lv}', True, (200, 200, 200))
        t_inter_up1_c = fonte.render(f'custo: {up1_c*2**atk_lv}', True, (200, 200, 200))
        t_inter_up2_lv = fonte.render(f'level de multitiro: {mult_lv}', True, (200, 200, 200))
        t_inter_up2_c = fonte.render(f'custo : {up2_c*2**mult_lv}', True, (200, 200, 200))
        t_inter_up3_lv = fonte.render(f'level de velocidade de ataque: {as_lv}', True, (200, 200, 200))
        t_inter_up3_c = fonte.render(f'custo : {up3_c*2**as_lv}', True, (200, 200, 200))
        t_inter_skip = fonte.render('SKIP', True, (20, 20, 20))
        tela.blit(t_inter_skip, (1150, 750))
        tela.blit(t_inter_up1_lv, (200, 280))
        tela.blit(t_inter_up1_c, (250, 500))
        tela.blit(t_inter_up2_lv, (550, 280))
        tela.blit(t_inter_up2_c, (600, 500))
        tela.blit(t_inter_up3_lv, (850, 280))
        tela.blit(t_inter_up3_c, (950, 500))

    if selecao == False:
        t_n_abate = fonte.render(f'Inimigos abatidos: {n_abate}', True, (200, 200, 200))
        t_n_moeda = fonte.render(f'Moedas: {moeda}', True, (100, 200, 200))
        t_n_hp_jog = fonte.render(f'HP: {jogador.hp}', True, (100, 200, 200))
        t_n_agua = fonte.render(f'Agua: {agua}', True, (100, 200, 200))
        t_n_score = fonte.render(f'Score: {score}', True, (100, 200, 200))
        t_n_bomba = fonte.render(f'numero de bomba: {n_bomba}', True, (100, 200, 200))
        t_dica_laser = fonte.render('Pressione T para testar o Laser', True, (100, 220, 255))
        tela.blit(t_n_bomba, (20, 75))
        tela.blit(t_n_score, (20, 50))
        tela.blit(t_n_agua, (20, 25))
        tela.blit(t_n_hp_jog, (20, 5))
        tela.blit(t_dica_laser, (20, 100))
        tela.blit(t_n_abate, (1050, 5))
        tela.blit(t_n_moeda, (1050, 30))

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
