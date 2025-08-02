import pygame
import sys
import time
import random

# Inicializar o Pygame
pygame.init()
pygame.mixer.init()

# Configurações da tela
LARGURA = 800
ALTURA = 600
ALTURA_PLACAR = 60  # Placar um pouco mais alto para acomodar ícones maiores
LARGURA_LABIRINTO = 22
ALTURA_LABIRINTO = 16

# Calcular tamanho do bloco baseado na tela
TAMANHO_BLOCO = min(
    (LARGURA - 30) // LARGURA_LABIRINTO,
    (ALTURA - ALTURA_PLACAR - 20) // ALTURA_LABIRINTO
)

# Calcular margens para centralizar o labirinto
MARGEM_X = (LARGURA - (TAMANHO_BLOCO * LARGURA_LABIRINTO)) // 2
MARGEM_Y = ALTURA_PLACAR + (ALTURA - ALTURA_PLACAR - (TAMANHO_BLOCO * ALTURA_LABIRINTO)) // 2

# Dimensões dos elementos do jogo
TAMANHO_RATO = int(TAMANHO_BLOCO * 1.4)  # Ratinho ainda maior
TAMANHO_QUEIJO = int(TAMANHO_BLOCO * 1.3)  # Queijo maior
TAMANHO_RATOEIRA = int(TAMANHO_BLOCO * 1.2)  # Ratoeira maior
TAMANHO_ICONE_PLACAR = int(ALTURA_PLACAR * 0.7)  # Ícones do placar um pouco menores

# Cores
BRANCO = (255, 255, 255)
PRETO = (0, 0, 0)
AMARELO = (255, 255, 0)
CINZA_CLARO = (180, 180, 180)
MARROM_CLARO = (205, 133, 63)
ROSA = (255, 192, 203)
AZUL_CLARO = (100, 149, 237)
VERDE_CLARO = (144, 238, 144)
LARANJA = (255, 165, 0)
VERMELHO = (255, 0, 0)

# Configurações do jogo
TEMPO_TOTAL = 240
FPS = 60
VELOCIDADE_RATO = 5
PONTOS_QUEIJO = 10
PENALIDADE_RATOEIRA = 5

# Estados do jogo
MENU = "menu"
JOGANDO = "jogando"
GAME_OVER = "game_over"
VITORIA = "vitoria"

# Definir o labirinto
LABIRINTO = [
    [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1],
    [2, 0, 1, 0, 1, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1],
    [1, 0, 1, 0, 1, 0, 1, 1, 1, 0, 1, 0, 1, 1, 1, 1, 1, 1, 1, 1, 0, 1],
    [1, 0, 0, 0, 0, 0, 1, 4, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 1],
    [1, 0, 1, 1, 1, 1, 1, 0, 1, 1, 1, 1, 1, 1, 1, 1, 0, 1, 0, 1, 0, 1],
    [1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 1, 0, 0, 0, 1],
    [1, 1, 1, 1, 1, 1, 1, 0, 1, 1, 1, 0, 1, 1, 0, 1, 0, 1, 1, 1, 0, 1],
    [1, 0, 0, 0, 0, 0, 1, 0, 1, 4, 1, 0, 1, 0, 0, 1, 0, 0, 0, 1, 0, 1],
    [1, 0, 1, 1, 1, 0, 1, 0, 0, 0, 1, 0, 1, 0, 1, 1, 1, 1, 0, 1, 0, 1],
    [1, 0, 0, 0, 1, 0, 1, 1, 1, 0, 1, 0, 1, 0, 0, 0, 0, 1, 0, 1, 0, 1],
    [1, 1, 1, 0, 1, 0, 0, 0, 1, 0, 1, 0, 1, 1, 1, 1, 0, 1, 0, 1, 0, 1],
    [1, 0, 0, 0, 1, 1, 1, 0, 1, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 1, 0, 1],
    [1, 0, 1, 1, 1, 4, 1, 0, 1, 0, 0, 0, 1, 1, 0, 1, 1, 1, 1, 1, 0, 1],
    [1, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 1],
    [1, 1, 1, 1, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 0, 1, 0, 1],
    [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 3, 1, 1, 1]
]

# Regiões para posicionamento de queijos e ratoeiras
REGIOES_QUEIJOS = [
    (1, 4, 1, 7),      # Superior esquerda
    (1, 4, 12, 18),    # Superior direita
    (5, 8, 1, 7),      # Meio-esquerda
    (5, 8, 12, 18),    # Meio-direita
    (9, 12, 1, 7),     # Inferior esquerda
    (9, 12, 12, 18),   # Inferior direita
    (13, 14, 8, 12)    # Extra - região central inferior
]

REGIOES_RATOEIRAS = [
    (2, 5, 5, 10),     # Superior central
    (6, 9, 8, 12),     # Meio central
    (10, 13, 4, 8),    # Inferior esquerda
    (11, 14, 14, 18)   # Inferior direita
]

POSICAO_INICIAL_RATO = (1, 1)

# Configurar a tela
tela = pygame.display.set_mode((LARGURA, ALTURA))
pygame.display.set_caption('Projeto Ratinho no Labirinto')
clock = pygame.time.Clock()

# Carregar recursos
try:
    fonte_pixel = pygame.font.Font('fonts/PixelGameFont.ttf', 28)
    fonte_placar = pygame.font.Font('fonts/PixelGameFont.ttf', 36)
    fonte_titulo = pygame.font.Font('fonts/PixelGameFont.ttf', 48)
except:
    print("Fonte personalizada não encontrada, usando padrão")
    fonte_pixel = pygame.font.Font(None, 28)
    fonte_placar = pygame.font.Font(None, 36)
    fonte_titulo = pygame.font.Font(None, 48)

def redimensionar_proporcional(imagem, tamanho_desejado):
    tamanho_original = imagem.get_size()
    proporcao = min(tamanho_desejado / tamanho_original[0], 
                   tamanho_desejado / tamanho_original[1])
    novo_tamanho = (int(tamanho_original[0] * proporcao),
                    int(tamanho_original[1] * proporcao))
    return pygame.transform.smoothscale(imagem, novo_tamanho)

# Carregar imagens com fallback
imagens = {}
try:
    imagens['rato'] = pygame.image.load('images/rato.png')
    imagens['rato'] = redimensionar_proporcional(imagens['rato'], TAMANHO_RATO)
    
    imagens['queijo'] = pygame.image.load('images/queijo.png')
    imagens['queijo'] = redimensionar_proporcional(imagens['queijo'], TAMANHO_QUEIJO)
    
    # Usar a mesma imagem do queijo para o placar, mas redimensionada
    imagens['queijo_placar'] = redimensionar_proporcional(imagens['queijo'], TAMANHO_ICONE_PLACAR)
    
    imagens['ratoeira'] = pygame.image.load('images/ratoeira.png')
    imagens['ratoeira'] = redimensionar_proporcional(imagens['ratoeira'], TAMANHO_RATOEIRA)
    
    imagens['tempo'] = pygame.image.load('images/tempo.png')
    imagens['tempo'] = redimensionar_proporcional(imagens['tempo'], TAMANHO_ICONE_PLACAR)
    
    imagens['background'] = pygame.image.load('images/bg.png')
    imagens['background'] = pygame.transform.smoothscale(imagens['background'], (LARGURA, ALTURA))
    
    print("Imagens carregadas com sucesso")
except Exception as e:
    print(f"Erro ao carregar imagens: {e}")
    imagens = {}

# Carregar sons (opcional)
sons = {}
try:
    sons['queijo'] = pygame.mixer.Sound('sounds/mastigando.mp3')
    sons['ratoeira'] = pygame.mixer.Sound('sounds/ratoeira.mp3')
    sons['iniciar'] = pygame.mixer.Sound('sounds/iniciar_jogo.mp3')
    sons['vitoria'] = pygame.mixer.Sound('sounds/vencendo.mp3')
    sons['derrota'] = pygame.mixer.Sound('sounds/perdendo.mp3')
    print("Sons carregados com sucesso")
except Exception as e:
    print(f"Erro ao carregar sons: {e}")
    sons = {}

def tocar_som(nome):
    if nome in sons:
        sons[nome].play()

class Game:
    def __init__(self):
        self.estado = MENU
        self.labirinto = [linha[:] for linha in LABIRINTO]  # Cópia profunda
        self.reset_jogo()
    
    def reset_jogo(self):
        self.labirinto = [linha[:] for linha in LABIRINTO]
        self.rato = Rato(*POSICAO_INICIAL_RATO)
        
        # Gerar posições para queijos e ratoeiras
        posicoes_ocupadas = set()
        posicoes_queijos = self.encontrar_posicoes_livres(REGIOES_QUEIJOS, posicoes_ocupadas)
        posicoes_ratoeiras = self.encontrar_posicoes_livres(REGIOES_RATOEIRAS, posicoes_ocupadas)
        
        self.queijos = [Queijo(linha, coluna) for linha, coluna in posicoes_queijos]
        self.ratoeiras = [Ratoeira(linha, coluna) for linha, coluna in posicoes_ratoeiras]
        
        # Atualizar labirinto com ratoeiras
        for linha, coluna in posicoes_ratoeiras:
            self.labirinto[linha][coluna] = 4
        
        self.tempo_inicio = time.time()
        self.tempo_restante = TEMPO_TOTAL
    
    def encontrar_posicoes_livres(self, regioes, evitar_posicoes=None):
        if evitar_posicoes is None:
            evitar_posicoes = set()
        
        posicoes = []
        for regiao in regioes:
            linha_inicio, linha_fim, col_inicio, col_fim = regiao
            tentativas = []
            
            for linha in range(linha_inicio, linha_fim):
                for coluna in range(col_inicio, col_fim):
                    if (self.labirinto[linha][coluna] == 0 and 
                        (linha, coluna) not in evitar_posicoes):
                        tentativas.append((linha, coluna))
            
            if tentativas:
                posicao = random.choice(tentativas)
                posicoes.append(posicao)
                evitar_posicoes.add(posicao)
        
        return posicoes
    
    def processar_eventos(self):
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                return False
            elif evento.type == pygame.KEYDOWN:
                if self.estado == MENU:
                    if evento.key == pygame.K_SPACE or evento.key == pygame.K_RETURN:
                        tocar_som('iniciar')
                        self.estado = JOGANDO
                        self.reset_jogo()
                    elif evento.key == pygame.K_ESCAPE:
                        return False
                elif self.estado == JOGANDO:
                    if evento.key == pygame.K_ESCAPE:
                        self.estado = MENU
                    elif evento.key == pygame.K_r:
                        self.reset_jogo()
                elif self.estado in [GAME_OVER, VITORIA]:
                    if evento.key == pygame.K_r:
                        self.estado = JOGANDO
                        self.reset_jogo()
                    elif evento.key == pygame.K_m:
                        self.estado = MENU
                    elif evento.key == pygame.K_ESCAPE:
                        return False
        return True
    
    def atualizar(self):
        if self.estado == JOGANDO:
            # Atualizar tempo
            self.tempo_restante = TEMPO_TOTAL - (time.time() - self.tempo_inicio)
            
            if self.tempo_restante <= 0:
                tocar_som('derrota')
                self.estado = GAME_OVER
                return
            
            # Movimento do rato
            teclas = pygame.key.get_pressed()
            if teclas[pygame.K_UP]:
                self.rato.mover('cima', self.labirinto)
            if teclas[pygame.K_DOWN]:
                self.rato.mover('baixo', self.labirinto)
            if teclas[pygame.K_LEFT]:
                self.rato.mover('esquerda', self.labirinto)
            if teclas[pygame.K_RIGHT]:
                self.rato.mover('direita', self.labirinto)
            
            # Verificar coleta de queijos
            for queijo in self.queijos:
                self.rato.coletar_queijo(queijo)
            
            # Verificar vitória
            if self.rato.esta_na_saida(self.labirinto):
                tocar_som('vitoria')
                self.estado = VITORIA
    
    def desenhar_parede(self, x, y):
        # Parede principal com bordas arredondadas
        pygame.draw.rect(tela, PRETO, (x, y, TAMANHO_BLOCO, TAMANHO_BLOCO))
        
        # Interior da parede com gradiente
        interior = pygame.Rect(x + 1, y + 1, TAMANHO_BLOCO - 2, TAMANHO_BLOCO - 2)
        pygame.draw.rect(tela, (160, 120, 80), interior)  # Marrom médio
        
        # Detalhes de textura
        pygame.draw.rect(tela, (140, 100, 60), (x + 2, y + 2, TAMANHO_BLOCO - 4, TAMANHO_BLOCO - 4))
        
        # Highlight superior esquerdo
        pygame.draw.line(tela, (200, 160, 120), (x + 1, y + 1), (x + TAMANHO_BLOCO - 2, y + 1), 1)
        pygame.draw.line(tela, (200, 160, 120), (x + 1, y + 1), (x + 1, y + TAMANHO_BLOCO - 2), 1)
        
        # Sombra inferior direita
        pygame.draw.line(tela, (100, 70, 40), (x + TAMANHO_BLOCO - 1, y + 2), (x + TAMANHO_BLOCO - 1, y + TAMANHO_BLOCO - 1), 1)
        pygame.draw.line(tela, (100, 70, 40), (x + 2, y + TAMANHO_BLOCO - 1), (x + TAMANHO_BLOCO - 1, y + TAMANHO_BLOCO - 1), 1)
    
    def desenhar_labirinto(self):
        superficie_transparente = pygame.Surface((LARGURA, ALTURA - ALTURA_PLACAR))
        superficie_transparente.set_alpha(50)
        superficie_transparente.fill((0, 0, 0))
        tela.blit(superficie_transparente, (0, ALTURA_PLACAR))
        
        for linha in range(len(self.labirinto)):
            for coluna in range(len(self.labirinto[0])):
                x = coluna * TAMANHO_BLOCO + MARGEM_X
                y = linha * TAMANHO_BLOCO + MARGEM_Y
                celula = self.labirinto[linha][coluna]
                
                if celula == 1:
                    self.desenhar_parede(x, y)
    
    def desenhar_texto_com_sombra(self, texto, x, y):
        for offset in [(2,2), (2,1), (1,2)]:
            sombra_surf = pygame.Surface(texto.get_size())
            sombra_surf.fill(PRETO)
            sombra_surf.set_alpha(100)
            tela.blit(sombra_surf, (x + offset[0], y + offset[1]))
        tela.blit(texto, (x, y))
    
    def desenhar_texto_com_sombra_destacada(self, texto, x, y):
        # Sombra simples e eficaz - renderizar o mesmo texto em preto com offset
        texto_original = texto
        
        # Pegar a cor original e criar versão preta para sombra
        if 'x' in str(texto_original):  # É o texto de pontos
            texto_str = f'x {self.rato.pontos//10}'
        else:  # É o texto de tempo
            texto_str = f'{int(max(0, self.tempo_restante))}s'
        
        # Sombra preta com múltiplos offsets para melhor visibilidade
        for offset_x, offset_y in [(2, 2), (1, 2), (2, 1), (3, 3)]:
            sombra = fonte_placar.render(texto_str, True, PRETO)
            tela.blit(sombra, (x + offset_x, y + offset_y))
        
        # Texto principal
        tela.blit(texto_original, (x, y))
    
    def desenhar_interface(self):
        MARGEM_PLACAR = 20
        
        # Desenhar ícone e pontos do queijo (lado esquerdo)
        if 'queijo_placar' in imagens:
            # Ícone do queijo (sem sombra quadrada)
            tela.blit(imagens['queijo_placar'], (MARGEM_PLACAR, ALTURA_PLACAR//2 - TAMANHO_ICONE_PLACAR//2))
        
        # Texto de pontos com sombra melhorada
        texto_pontos = fonte_placar.render(f'x {self.rato.pontos//10}', True, AMARELO)
        self.desenhar_texto_com_sombra_destacada(texto_pontos, 
                                     MARGEM_PLACAR + TAMANHO_ICONE_PLACAR + 8, 
                                     ALTURA_PLACAR//2 - 12)
        
        # Calcular posição centralizada para o tempo
        largura_texto_tempo = fonte_placar.size(f'{int(max(0, self.tempo_restante))}s')[0]
        posicao_tempo_x = LARGURA//2 - (TAMANHO_ICONE_PLACAR + largura_texto_tempo + 8)//2
        
        # Desenhar ícone e tempo (centro)
        if 'tempo' in imagens:
            # Ícone do tempo (sem sombra quadrada)
            tela.blit(imagens['tempo'], (posicao_tempo_x, 
                                       ALTURA_PLACAR//2 - TAMANHO_ICONE_PLACAR//2))
        
        # Texto do tempo com sombra melhorada
        cor_tempo = BRANCO if self.tempo_restante > 30 else VERMELHO
        texto_tempo = fonte_placar.render(f'{int(max(0, self.tempo_restante))}s', True, cor_tempo)
        self.desenhar_texto_com_sombra_destacada(texto_tempo, 
                                     posicao_tempo_x + TAMANHO_ICONE_PLACAR + 8, 
                                     ALTURA_PLACAR//2 - 12)
    
    def desenhar(self):
        if 'background' in imagens:
            tela.blit(imagens['background'], (0, 0))
        else:
            tela.fill(BRANCO)
        
        if self.estado == MENU:
            self.desenhar_menu()
        elif self.estado == JOGANDO:
            self.desenhar_jogo()
        elif self.estado == GAME_OVER:
            self.desenhar_game_over()
        elif self.estado == VITORIA:
            self.desenhar_vitoria()
        
        pygame.display.flip()
    
    def desenhar_menu(self):
        overlay = pygame.Surface((LARGURA, ALTURA))
        overlay.set_alpha(150)
        overlay.fill(PRETO)
        tela.blit(overlay, (0, 0))
        
        titulo = fonte_titulo.render("RATINHO NO LABIRINTO", True, BRANCO)
        titulo_rect = titulo.get_rect(center=(LARGURA//2, ALTURA//3))
        tela.blit(titulo, titulo_rect)
        
        instrucoes = [
            "SPACE - Iniciar Jogo",
            "ESC - Sair",
            "",
            "Use as SETAS para mover o rato",
            "Colete queijos e evite ratoeiras",
            "Encontre a saída antes do tempo acabar!"
        ]
        
        for i, instrucao in enumerate(instrucoes):
            if instrucao:
                texto = fonte_pixel.render(instrucao, True, CINZA_CLARO)
                texto_rect = texto.get_rect(center=(LARGURA//2, ALTURA//2 + i * 30))
                tela.blit(texto, texto_rect)
    
    def desenhar_jogo(self):
        self.desenhar_labirinto()
        
        for queijo in self.queijos:
            queijo.desenhar()
        
        for ratoeira in self.ratoeiras:
            ratoeira.desenhar()
        
        self.rato.desenhar()
        self.desenhar_interface()
    
    def desenhar_game_over(self):
        overlay = pygame.Surface((LARGURA, ALTURA))
        overlay.set_alpha(200)
        overlay.fill(PRETO)
        tela.blit(overlay, (0, 0))
        
        titulo = fonte_titulo.render("TEMPO ESGOTADO!", True, VERMELHO)
        titulo_rect = titulo.get_rect(center=(LARGURA//2, ALTURA//3))
        tela.blit(titulo, titulo_rect)
        
        pontos_texto = fonte_placar.render(f"Pontuação: {self.rato.pontos}", True, BRANCO)
        pontos_rect = pontos_texto.get_rect(center=(LARGURA//2, ALTURA//2))
        tela.blit(pontos_texto, pontos_rect)
        
        opcoes = [
            "R - Jogar Novamente",
            "M - Menu Principal",
            "ESC - Sair"
        ]
        
        for i, opcao in enumerate(opcoes):
            texto = fonte_pixel.render(opcao, True, CINZA_CLARO)
            texto_rect = texto.get_rect(center=(LARGURA//2, ALTURA//2 + 60 + i * 30))
            tela.blit(texto, texto_rect)
    
    def desenhar_vitoria(self):
        overlay = pygame.Surface((LARGURA, ALTURA))
        overlay.set_alpha(100)
        overlay.fill(VERDE_CLARO)
        tela.blit(overlay, (0, 0))
        
        titulo = fonte_titulo.render("PARABÉNS!", True, PRETO)
        titulo_rect = titulo.get_rect(center=(LARGURA//2, ALTURA//3))
        tela.blit(titulo, titulo_rect)
        
        subtitulo = fonte_placar.render("Você conseguiu escapar!", True, PRETO)
        subtitulo_rect = subtitulo.get_rect(center=(LARGURA//2, ALTURA//3 + 60))
        tela.blit(subtitulo, subtitulo_rect)
        
        pontos_texto = fonte_placar.render(f"Pontuação Final: {self.rato.pontos}", True, PRETO)
        pontos_rect = pontos_texto.get_rect(center=(LARGURA//2, ALTURA//2))
        tela.blit(pontos_texto, pontos_rect)
        
        opcoes = [
            "R - Jogar Novamente",
            "M - Menu Principal",
            "ESC - Sair"
        ]
        
        for i, opcao in enumerate(opcoes):
            texto = fonte_pixel.render(opcao, True, PRETO)
            texto_rect = texto.get_rect(center=(LARGURA//2, ALTURA//2 + 60 + i * 30))
            tela.blit(texto, texto_rect)

class Rato:
    def __init__(self, linha, coluna):
        self.linha_inicial = linha
        self.coluna_inicial = coluna
        self.reset()
    
    def reset(self):
        self.linha = self.linha_inicial
        self.coluna = self.coluna_inicial
        self.x, self.y = self.converter_para_pixel(self.linha, self.coluna)
        self.velocidade = VELOCIDADE_RATO
        self.pontos = 0
        self.direcao = 'direita'
        self.ultimo_movimento = time.time()
        self.delay_movimento = 0.05  # Movimento mais responsivo
    
    def converter_para_pixel(self, linha, coluna):
        y = linha * TAMANHO_BLOCO + MARGEM_Y
        x = coluna * TAMANHO_BLOCO + MARGEM_X
        return x, y
    
    def get_posicao_grade(self):
        grade_y = int((self.y - MARGEM_Y) // TAMANHO_BLOCO)
        grade_x = int((self.x - MARGEM_X) // TAMANHO_BLOCO)
        return (grade_y, grade_x)
    
    def pode_mover(self, nova_x, nova_y, labirinto):
        # Calcular posição do centro do rato
        centro_x = nova_x + TAMANHO_BLOCO // 2
        centro_y = nova_y + TAMANHO_BLOCO // 2
        
        # Converter posição central para coordenadas da grade
        grade_y = int((centro_y - MARGEM_Y) // TAMANHO_BLOCO)
        grade_x = int((centro_x - MARGEM_X) // TAMANHO_BLOCO)
        
        # Verificar limites do labirinto
        if (grade_y < 0 or grade_y >= len(labirinto) or 
            grade_x < 0 or grade_x >= len(labirinto[0])):
            return False
        
        # Verificar colisão com parede
        if labirinto[grade_y][grade_x] == 1:
            return False
        
        # Verificar colisão com ratoeira
        elif labirinto[grade_y][grade_x] == 4:
            self.pontos = max(0, self.pontos - PENALIDADE_RATOEIRA)
            labirinto[grade_y][grade_x] = 0
            tocar_som('ratoeira')
        
        return True
    
    def mover(self, direcao, labirinto):
        agora = time.time()
        if agora - self.ultimo_movimento < self.delay_movimento:
            return False
        
        nova_x, nova_y = self.x, self.y
        
        if direcao in ['esquerda', 'direita']:
            self.direcao = direcao
        
        if direcao == 'cima':
            nova_y = self.y - self.velocidade
        elif direcao == 'baixo':
            nova_y = self.y + self.velocidade
        elif direcao == 'esquerda':
            nova_x = self.x - self.velocidade
        elif direcao == 'direita':
            nova_x = self.x + self.velocidade
        
        if self.pode_mover(nova_x, nova_y, labirinto):
            self.x = nova_x
            self.y = nova_y
            self.ultimo_movimento = agora
            return True
        else:
            return False
    
    def coletar_queijo(self, queijo):
        if not queijo.coletado:
            dist_x = abs(self.x - queijo.x)
            dist_y = abs(self.y - queijo.y)
            if dist_x < TAMANHO_BLOCO and dist_y < TAMANHO_BLOCO:
                queijo.coletado = True
                self.pontos += PONTOS_QUEIJO
                tocar_som('queijo')
                return True
        return False
    
    def esta_na_saida(self, labirinto):
        pos_rato = self.get_posicao_grade()
        if (0 <= pos_rato[0] < len(labirinto) and 
            0 <= pos_rato[1] < len(labirinto[0])):
            return labirinto[pos_rato[0]][pos_rato[1]] == 3
        return False
    
    def desenhar(self):
        if 'rato' in imagens:
            imagem_rato = imagens['rato']
            imagem_girada = imagem_rato
            if self.direcao == 'esquerda':
                imagem_girada = pygame.transform.flip(imagem_rato, True, False)
            
            pos_x = self.x + (TAMANHO_BLOCO - imagem_girada.get_width()) // 2
            pos_y = self.y + (TAMANHO_BLOCO - imagem_girada.get_height()) // 2
            tela.blit(imagem_girada, (pos_x, pos_y))
        else:
            # Fallback: desenhar ratinho mais detalhado
            centro_x = int(self.x + TAMANHO_BLOCO//2)
            centro_y = int(self.y + TAMANHO_BLOCO//2)
            raio = min(TAMANHO_RATO // 3, TAMANHO_BLOCO // 2 - 2)
            
            # Corpo principal (cinza claro)
            pygame.draw.circle(tela, CINZA_CLARO, (centro_x, centro_y), raio)
            
            # Orelhas
            orelha_offset = raio // 2
            if self.direcao == 'direita':
                pygame.draw.circle(tela, CINZA_CLARO,
                                 (centro_x - orelha_offset, centro_y - orelha_offset), raio//2)
                pygame.draw.circle(tela, CINZA_CLARO,
                                 (centro_x - orelha_offset, centro_y + orelha_offset), raio//2)
                # Olho
                pygame.draw.circle(tela, PRETO, (centro_x + raio//3, centro_y - raio//3), 2)
            else:
                pygame.draw.circle(tela, CINZA_CLARO,
                                 (centro_x + orelha_offset, centro_y - orelha_offset), raio//2)
                pygame.draw.circle(tela, CINZA_CLARO,
                                 (centro_x + orelha_offset, centro_y + orelha_offset), raio//2)
                # Olho
                pygame.draw.circle(tela, PRETO, (centro_x - raio//3, centro_y - raio//3), 2)
            
            # Nariz
            pygame.draw.circle(tela, ROSA, (centro_x, centro_y), 2)

class Queijo:
    def __init__(self, linha, coluna):
        self.linha = linha
        self.coluna = coluna
        self.coletado = False
        self.x = coluna * TAMANHO_BLOCO + MARGEM_X
        self.y = linha * TAMANHO_BLOCO + MARGEM_Y
    
    def desenhar(self):
        if not self.coletado:
            if 'queijo' in imagens:
                imagem_queijo = imagens['queijo']
                pos_x = self.x + (TAMANHO_BLOCO - imagem_queijo.get_width()) // 2
                pos_y = self.y + (TAMANHO_BLOCO - imagem_queijo.get_height()) // 2
                tela.blit(imagem_queijo, (pos_x, pos_y))
            else:
                # Fallback: desenhar queijo como círculo amarelo mais bonito
                tamanho = int(TAMANHO_QUEIJO * 0.8)
                centro_x = self.x + TAMANHO_BLOCO // 2
                centro_y = self.y + TAMANHO_BLOCO // 2
                
                # Queijo principal (círculo amarelo com borda)
                pygame.draw.circle(tela, (255, 215, 0), (centro_x, centro_y), tamanho//2 + 2)  # Borda dourada
                pygame.draw.circle(tela, AMARELO, (centro_x, centro_y), tamanho//2)
                
                # Buracos do queijo (círculos menores)
                pygame.draw.circle(tela, LARANJA, 
                                 (centro_x - tamanho//4, centro_y - tamanho//6), tamanho//8)
                pygame.draw.circle(tela, LARANJA, 
                                 (centro_x + tamanho//4, centro_y + tamanho//6), tamanho//10)
                pygame.draw.circle(tela, LARANJA, 
                                 (centro_x, centro_y + tamanho//4), tamanho//12)

class Ratoeira:
    def __init__(self, linha, coluna):
        self.linha = linha
        self.coluna = coluna
        self.ativada = False
        self.x = coluna * TAMANHO_BLOCO + MARGEM_X
        self.y = linha * TAMANHO_BLOCO + MARGEM_Y
    
    def desenhar(self):
        if not self.ativada:
            if 'ratoeira' in imagens:
                imagem_ratoeira = imagens['ratoeira']
                pos_x = self.x + (TAMANHO_BLOCO - imagem_ratoeira.get_width()) // 2
                pos_y = self.y + (TAMANHO_BLOCO - imagem_ratoeira.get_height()) // 2
                tela.blit(imagem_ratoeira, (pos_x, pos_y))
            else:
                # Fallback: desenhar ratoeira mais detalhada e realista
                centro_x = self.x + TAMANHO_BLOCO // 2
                centro_y = self.y + TAMANHO_BLOCO // 2
                tamanho = int(TAMANHO_RATOEIRA * 0.8)
                
                # Base da ratoeira (madeira escura)
                base_rect = pygame.Rect(centro_x - tamanho//2, centro_y, tamanho, tamanho//3)
                pygame.draw.rect(tela, (80, 50, 20), base_rect)
                pygame.draw.rect(tela, (60, 40, 15), base_rect, 2)
                
                # Parte móvel (madeira clara)
                parte_movel = pygame.Rect(centro_x - tamanho//3, centro_y - tamanho//4, tamanho//1.5, tamanho//5)
                pygame.draw.rect(tela, (139, 69, 19), parte_movel)
                pygame.draw.rect(tela, (101, 67, 33), parte_movel, 1)
                
                # Mecanismo metálico (cinza)
                pygame.draw.circle(tela, (128, 128, 128), (centro_x, centro_y + tamanho//6), 3)
                pygame.draw.line(tela, (100, 100, 100), 
                               (centro_x - tamanho//4, centro_y), 
                               (centro_x + tamanho//4, centro_y), 2)
                
                # Mola (pequenos círculos)
                for i in range(3):
                    x_mola = centro_x - tamanho//4 + i * tamanho//6
                    pygame.draw.circle(tela, (150, 150, 150), (x_mola, centro_y - 2), 1)

def main():
    print("=== RATINHO NO LABIRINTO - VERSÃO MELHORADA ===")
    print("Carregando jogo...")
    
    jogo = Game()
    executando = True
    
    print("Jogo iniciado! Pressione SPACE no menu para começar.")
    
    try:
        while executando:
            executando = jogo.processar_eventos()
            jogo.atualizar()
            jogo.desenhar()
            clock.tick(FPS)
    except Exception as e:
        print(f"Erro durante o jogo: {e}")
    finally:
        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    main()
