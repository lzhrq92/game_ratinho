import pygame
import sys
import time
import random
import math
import json
import os
from gerador_labirinto import gerar_nivel_adaptativo
from config import ConfigManager

pygame.init()
pygame.mixer.init()

info = pygame.display.Info()
LARGURA_TELA = info.current_w
ALTURA_TELA = info.current_h

LARGURA = min(1024, int(LARGURA_TELA * 0.8))
ALTURA = min(768, int(ALTURA_TELA * 0.8))

if LARGURA < 800:
    LARGURA = 800
if ALTURA < 600:
    ALTURA = 600
ALTURA_PLACAR = 70
LARGURA_LABIRINTO = 22
ALTURA_LABIRINTO = 16

TAMANHO_BLOCO = min(
    (LARGURA - 30) // LARGURA_LABIRINTO,
    (ALTURA - ALTURA_PLACAR - 20) // ALTURA_LABIRINTO
)

MARGEM_X = (LARGURA - (TAMANHO_BLOCO * LARGURA_LABIRINTO)) // 2
MARGEM_Y = ALTURA_PLACAR + (ALTURA - ALTURA_PLACAR - (TAMANHO_BLOCO * ALTURA_LABIRINTO)) // 2

TAMANHO_RATO = int(TAMANHO_BLOCO * 2)
TAMANHO_QUEIJO = int(TAMANHO_BLOCO * 1.5)
TAMANHO_RATOEIRA = int(TAMANHO_BLOCO * 1.5)
TAMANHO_CORACAO = int(TAMANHO_BLOCO * 1.5)
TAMANHO_CORACAO_DOURADO = int(TAMANHO_BLOCO * 2.5)
TAMANHO_GATO = int(TAMANHO_BLOCO * 2.5)
TAMANHO_BOLA_PELO = int(TAMANHO_BLOCO * 1)
TAMANHO_COBRA = int(TAMANHO_BLOCO * 1.5)
TAMANHO_TIRO_COBRA = int(TAMANHO_BLOCO * 0.3)
TAMANHO_ICONE_PLACAR = 50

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
DOURADO = (255, 215, 0)
CINZA = (128, 128, 128)

COR_PAREDE_PRINCIPAL = (34, 106, 142)
COR_PAREDE_CONTORNO = (10, 40, 66)
COR_PAREDE_CLARA = (54, 126, 162)
COR_PAREDE_ESCURA = (24, 86, 122)
COR_PAREDE_INTERIOR = (44, 116, 152)
COR_CAMINHO = (240, 209, 158)
COR_CAMINHO_CLARO = (250, 219, 168)
COR_CAMINHO_ESCURO = (220, 189, 138)
COR_CAMINHO_DETALHE = (230, 199, 148)
COR_PAREDE = COR_PAREDE_PRINCIPAL
COR_PLACAR = (64, 64, 64)
VERDE_SAIDA = (0, 200, 0)
COR_SAIDA_DESABILITADA = (100, 100, 100)

COR_PORTAO_FECHADO = (139, 69, 19)
COR_PORTAO_FERRO = (105, 105, 105)
COR_PORTAO_ABERTO = (34, 139, 34)

FPS = 60
VELOCIDADE_RATO = max(4, TAMANHO_BLOCO // 6)
VELOCIDADE_RATO_CHOCOLATE = VELOCIDADE_RATO * 2
DURACAO_CHOCOLATE = 15
PONTOS_QUEIJO = 10
PENALIDADE_RATOEIRA = 5
PENALIDADE_TEMPO_RATOEIRA = 10
PONTOS_CORACAO = 1
PONTOS_CORACAO_DOURADO = 3
VIDAS_INICIAIS = 3
VELOCIDADE_BACKGROUND = 0.5

_cache_imagens = {}
_cache_superficies = {}
_cache_textos = {}

USAR_CACHE = True
LIMITE_FPS_BAIXO = 30
DETECCAO_PERFORMANCE = True

NIVEL_MINIMO_CORACAO_DOURADO = 5

NIVEL_MINIMO_CHOCOLATE = 5
INTERVALO_CHOCOLATE = 3
CHANCE_CORACAO_DOURADO = 1.0

VELOCIDADE_GATO_BASE = 2
VELOCIDADE_GATO_INCREMENTO = 0.1
TEMPO_RECUPERACAO_GATO_BASE = 12
TEMPO_RECUPERACAO_GATO_DECREMENTO = 0.2
DURACAO_BOLA_PELO = 8
VELOCIDADE_BOLA_BASE = 2
VELOCIDADE_BOLA_INCREMENTO = 0.15
BOLAS_EXTRAS_POR_NIVEL = 0.1

COBRA_TEMPO_ATIVO = 5
COBRA_TEMPO_INATIVO = 5
COBRA_VELOCIDADE_TIRO = 8
COBRA_INTERVALO_TIRO = 0.3
COBRA_DISTANCIA_MINIMA_GATO = 5

def calcular_queijos_necessarios(nivel):
    """Calcula quantos queijos são necessários para abrir o portão baseado no nível"""
    if nivel <= 10:
        return 4
    elif nivel <= 20:
        return 5
    elif nivel <= 30:
        return 6
    elif nivel <= 40:
        return 7
    else:  # nível 50
        return 10

ESPACAMENTO_QUEIJO_BASE = 2  # Espaçamento mínimo entre queijos
MULTIPLICADOR_ESPACAMENTO = 0.5  # Aumenta espaçamento por nível

# Configurações de animação do rato
ANIMACAO_RATO_FPS = 12  # Frames por segundo da animação (mais rápido para movimento fluido)
FRAMES_CAMINHADA = 5

MENU = "menu"
ENTRADA_NOME = "entrada_nome"
RANKING = "ranking"
JOGANDO = "jogando"
GAME_OVER = "game_over"
VITORIA = "vitoria"
NIVEL_COMPLETO = "nivel_completo"
SELECIONAR_NIVEL = "selecionar_nivel"
SEM_VIDAS = "sem_vidas"

# Configurar a tela com modo adaptável
def configurar_tela():
    """Configura a tela de forma adaptável ao sistema"""
    global tela, LARGURA, ALTURA
    
    try:
        # Tentar modo janela primeiro (mais compatível)
        tela = pygame.display.set_mode((LARGURA, ALTURA), pygame.RESIZABLE)
        pygame.display.set_caption('Ratinho no Labirinto - Versão Profissional')
        
        try:
            icone = pygame.image.load('images/rato.png')
            icone = pygame.transform.scale(icone, (32, 32))
            pygame.display.set_icon(icone)
        except:
            pass
            
        return True
    except Exception as e:
        print(f"Erro ao configurar tela: {e}")
        try:
            tela = pygame.display.set_mode((800, 600))
            pygame.display.set_caption('Ratinho no Labirinto')
            LARGURA, ALTURA = 800, 600
            return True
        except:
            return False

# Configurar tela
if not configurar_tela():
    print("Erro fatal: Não foi possível inicializar a tela")
    sys.exit(1)

clock = pygame.time.Clock()

class PerformanceMonitor:
    def __init__(self):
        self.fps_samples = []
        self.max_samples = 60
        self.performance_baixa = False
        
    def update(self, fps_atual):
        self.fps_samples.append(fps_atual)
        if len(self.fps_samples) > self.max_samples:
            self.fps_samples.pop(0)
            
        if len(self.fps_samples) >= 30:  # Após 30 samples
            fps_medio = sum(self.fps_samples) / len(self.fps_samples)
            self.performance_baixa = fps_medio < LIMITE_FPS_BAIXO
            
    def deve_reduzir_qualidade(self):
        return self.performance_baixa and DETECCAO_PERFORMANCE

monitor_performance = PerformanceMonitor()

def carregar_fontes():
    """Carrega fontes com fallback seguro"""
    try:
        fonte_pixel = pygame.font.Font('fonts/PixelGameFont.ttf', int(24 * LARGURA / 800))
        fonte_placar = pygame.font.Font('fonts/PixelGameFont.ttf', int(30 * LARGURA / 800))
        fonte_titulo = pygame.font.Font('fonts/PixelGameFont.ttf', int(48 * LARGURA / 800))
        print("Fontes personalizadas carregadas com sucesso")
    except Exception as e:
        print(f"Fonte personalizada não encontrada ({e}), usando padrão")
        fonte_pixel = pygame.font.Font(None, int(24 * LARGURA / 800))
        fonte_placar = pygame.font.Font(None, int(30 * LARGURA / 800))
        fonte_titulo = pygame.font.Font(None, int(48 * LARGURA / 800))
    
    return fonte_pixel, fonte_placar, fonte_titulo

fonte_pixel, fonte_placar, fonte_titulo = carregar_fontes()

def carregar_imagem_segura(caminho, tamanho_padrao=None):
    """Carrega imagem com tratamento de erro e cache"""
    if USAR_CACHE and caminho in _cache_imagens:
        return _cache_imagens[caminho]
    
    try:
        imagem = pygame.image.load(caminho).convert_alpha()
        if tamanho_padrao:
            imagem = redimensionar_proporcional(imagem, tamanho_padrao)
        
        if USAR_CACHE:
            _cache_imagens[caminho] = imagem
        return imagem
    except Exception as e:
        print(f"Erro ao carregar {caminho}: {e}")
        if tamanho_padrao:
            superficie = pygame.Surface((tamanho_padrao, tamanho_padrao), pygame.SRCALPHA)
            pygame.draw.circle(superficie, AMARELO, (tamanho_padrao//2, tamanho_padrao//2), tamanho_padrao//3)
        else:
            superficie = pygame.Surface((32, 32), pygame.SRCALPHA)
            pygame.draw.circle(superficie, AMARELO, (16, 16), 12)
        
        if USAR_CACHE:
            _cache_imagens[caminho] = superficie
        return superficie

config_manager = ConfigManager()

class ConfiguradorJogo:
    def __init__(self):
        self.configuracoes = {
            'qualidade_grafica': config_manager.get('qualidade_grafica', 'alta'),
            'efeitos_sonoros': config_manager.get('efeitos_sonoros', True),
            'musica': config_manager.get('musica', True),
            'fps_target': config_manager.get('fps_limit', FPS),
            'resolucao_adaptavel': True,
            'cache_habilitado': True,
            'animacoes_reduzidas': False,
            'volume_som': config_manager.get('volume_som', 0.8),
            'volume_musica': config_manager.get('volume_musica', 0.5)
        }
        self.carregar_configuracoes()
    
    def carregar_configuracoes(self):
        """Carrega configurações salvas ou detecta automaticamente"""
        try:
            # Tentar detectar capacidades do sistema
            self.detectar_performance()
        except Exception as e:
            print(f"Erro ao detectar performance: {e}")
            self.aplicar_configuracoes_seguras()
    
    def detectar_performance(self):
        """Detecta performance do sistema e ajusta configurações"""
        # Teste simples de performance
        inicio = time.time()
        teste_surface = pygame.Surface((1000, 1000))
        for i in range(1000):
            pygame.draw.circle(teste_surface, AMARELO, (500, 500), i % 500)
        tempo_teste = time.time() - inicio
        
        if tempo_teste > 0.1:
            print("Sistema com performance limitada detectado - aplicando otimizações")
            self.configuracoes['qualidade_grafica'] = 'baixa'
            self.configuracoes['fps_target'] = LIMITE_FPS_BAIXO
            self.configuracoes['animacoes_reduzidas'] = True
            config_manager.set('qualidade_grafica', 'baixa')
            config_manager.set('fps_limit', LIMITE_FPS_BAIXO)
        elif tempo_teste > 0.05:
            self.configuracoes['qualidade_grafica'] = 'media'
            config_manager.set('qualidade_grafica', 'media')
        
        config_manager.save_config()
        
    def aplicar_configuracoes_seguras(self):
        """Aplica configurações seguras para máxima compatibilidade"""
        self.configuracoes['qualidade_grafica'] = 'media'
        self.configuracoes['fps_target'] = 30
        self.configuracoes['animacoes_reduzidas'] = True
        
        config_manager.set('qualidade_grafica', 'media')
        config_manager.set('fps_limit', 30)
        config_manager.save_config()
    
    def salvar_configuracoes(self):
        """Salva configurações atuais"""
        for key, value in self.configuracoes.items():
            if key in ['qualidade_grafica', 'efeitos_sonoros', 'musica', 'volume_som', 'volume_musica']:
                config_manager.set(key, value)
        config_manager.save_config()

configurador = ConfiguradorJogo()

FPS_ATUAL = configurador.configuracoes['fps_target']

def redimensionar_proporcional(imagem, tamanho_desejado):
    tamanho_original = imagem.get_size()
    proporcao = min(tamanho_desejado / tamanho_original[0], 
                   tamanho_desejado / tamanho_original[1])
    novo_tamanho = (int(tamanho_original[0] * proporcao),
                    int(tamanho_original[1] * proporcao))
    return pygame.transform.smoothscale(imagem, novo_tamanho)

def criar_frames_animacao_rato(imagem_base):
    """Cria frames de animação para o rato movimentando as pernas."""
    frames = []
    largura, altura = imagem_base.get_size()
    
    # Frame 0: Posição neutra - pernas juntas
    frames.append(imagem_base.copy())
    
    # Frame 1: Passo 1 - perna esquerda para frente
    frame1 = imagem_base.copy()
    # Criar movimento horizontal sutil + rotação leve
    frame1 = pygame.transform.rotate(frame1, 1.5)
    frame1_surface = pygame.Surface((largura + 4, altura + 4), pygame.SRCALPHA)
    frame1_surface.blit(frame1, (2, 1))
    frame1_final = pygame.transform.smoothscale(frame1_surface, (largura, altura))
    frames.append(frame1_final)
    
    frame2 = imagem_base.copy()
    novo_tamanho = (int(largura * 1.03), int(altura * 1.02))
    frame2 = pygame.transform.smoothscale(frame2, novo_tamanho)
    # Recentrar na superfície original
    frame2_surface = pygame.Surface((largura, altura), pygame.SRCALPHA)
    offset_x = (largura - novo_tamanho[0]) // 2
    offset_y = altura - novo_tamanho[1]
    frame2_surface.blit(frame2, (offset_x, offset_y))
    frames.append(frame2_surface)
    
    # Frame 3: Passo 3 - perna direita para frente
    frame3 = imagem_base.copy()
    frame3 = pygame.transform.rotate(frame3, -1.5)  # Rotação oposta
    # Deslocar para o lado oposto
    frame3_surface = pygame.Surface((largura + 4, altura + 4), pygame.SRCALPHA)
    frame3_surface.blit(frame3, (0, 1))  # Deslocamento oposto
    # Redimensionar de volta
    frame3_final = pygame.transform.smoothscale(frame3_surface, (largura, altura))
    frames.append(frame3_final)
    
    # Frame 4: Retorno à posição neutra (ciclo completo)
    frame4 = imagem_base.copy()
    # Leve compressão vertical para simular pouso
    novo_tamanho = (largura, int(altura * 0.98))
    frame4 = pygame.transform.smoothscale(frame4, novo_tamanho)
    frame4_surface = pygame.Surface((largura, altura), pygame.SRCALPHA)
    frame4_surface.blit(frame4, (0, altura - novo_tamanho[1]))
    frames.append(frame4_surface)
    
    return frames

# Carregar imagens com sistema otimizado
def inicializar_recursos():
    """Inicializa todos os recursos do jogo de forma otimizada"""
    global imagens, frames_animacao_rato, sons
    
    imagens = {}
    frames_animacao_rato = {}
    sons = {}
    
    print("Carregando recursos do jogo...")
    
    try:
        rato_img = carregar_imagem_segura('images/rato.png', TAMANHO_RATO)
        imagens['rato'] = rato_img
        
        if not configurador.configuracoes['animacoes_reduzidas']:
            frames_animacao_rato['direita'] = criar_frames_animacao_rato(rato_img)
            frames_animacao_rato['esquerda'] = [
                pygame.transform.flip(frame, True, False) for frame in frames_animacao_rato['direita']
            ]
        else:
            # Animação simplificada para performance
            frames_animacao_rato['direita'] = [rato_img, rato_img]
            frames_animacao_rato['esquerda'] = [pygame.transform.flip(rato_img, True, False)] * 2
        
        print("✅ Rato carregado com sucesso!")
    except Exception as e:
        print(f"❌ Erro ao carregar rato: {e}")
        imagens['rato'] = criar_fallback_superficie(TAMANHO_RATO, AMARELO)
        frames_animacao_rato = {'direita': [imagens['rato']], 'esquerda': [imagens['rato']]}
    
    # Carregar outras imagens essenciais
    recursos_basicos = [
        ('queijo', 'images/queijo.png', TAMANHO_QUEIJO),
        ('ratoeira', 'images/ratoeira.png', TAMANHO_RATOEIRA),
        ('coracao', 'images/vida.png', TAMANHO_CORACAO),
        ('coracao_dourado', 'images/vida3.png', TAMANHO_CORACAO_DOURADO),
        ('chocolate', 'images/chocolate.png', TAMANHO_CORACAO),
        ('gato', 'images/gato.png', TAMANHO_GATO),
        ('cobra', 'images/cobra.png', TAMANHO_COBRA),
        ('bola_pelo', 'images/bola_pelo.png', TAMANHO_BOLA_PELO)
    ]
    
    for nome, caminho, tamanho in recursos_basicos:
        imagens[nome] = carregar_imagem_segura(caminho, tamanho)
    
    placar_recursos = ['queijo', 'coracao']
    for nome in placar_recursos:
        if nome in imagens:
            imagens[f'{nome}_placar'] = pygame.transform.smoothscale(
                imagens[nome], (TAMANHO_ICONE_PLACAR, TAMANHO_ICONE_PLACAR)
            )
    
    # Carregar ícones do placar
    icones_placar = [
        ('tempo', 'images/tempo.png'),
        ('nivel', 'images/nivel.png')
    ]
    
    for nome, caminho in icones_placar:
        imagens[nome] = carregar_imagem_segura(caminho, TAMANHO_ICONE_PLACAR)
    
    if configurador.configuracoes['qualidade_grafica'] != 'baixa':
        try:
            imagens['background'] = carregar_imagem_segura('images/bg.png')
            if imagens['background']:
                imagens['background'] = pygame.transform.smoothscale(imagens['background'], (LARGURA, ALTURA))
            
            imagens['abertura'] = carregar_imagem_segura('images/abertura.png')
            if imagens['abertura']:
                imagens['abertura'] = pygame.transform.smoothscale(imagens['abertura'], (LARGURA, ALTURA))
        except Exception as e:
            print(f"Backgrounds não carregados: {e}")
    
    # Carregar sons se habilitado
    if configurador.configuracoes['efeitos_sonoros']:
        carregar_sons()
    
    print("✅ Recursos carregados com sucesso!")

def criar_fallback_superficie(tamanho, cor):
    """Cria uma superfície de fallback quando imagem não carrega"""
    superficie = pygame.Surface((tamanho, tamanho), pygame.SRCALPHA)
    pygame.draw.circle(superficie, cor, (tamanho//2, tamanho//2), tamanho//3)
    pygame.draw.circle(superficie, PRETO, (tamanho//2, tamanho//2), tamanho//3, 2)
    return superficie

def carregar_sons():
    """Carrega sons do jogo"""
    global sons
    sons = {}
    
    sons_lista = [
        'bolapelo', 'iniciar_jogo', 'inicio', 'mastigando', 'miau',
        'perdendo', 'portao', 'ratoeira', 'vencendo', 'vida'
    ]
    
    for som_nome in sons_lista:
        som_path = f'sounds/{som_nome}.mp3'
        som = carregar_som_seguro(som_path)
        if som:
            sons[som_nome] = som
        else:
            sons[som_nome] = None  # Fallback silencioso

def carregar_som_seguro(caminho):
    """Carrega som com tratamento de erro"""
    try:
        return pygame.mixer.Sound(caminho)
    except Exception as e:
        print(f"Erro ao carregar som {caminho}: {e}")
        return None

inicializar_recursos()

def criar_bola_pelo_pixel_art():
    """Cria uma bola de pelo em pixel art"""
    superficie = pygame.Surface((TAMANHO_BOLA_PELO, TAMANHO_BOLA_PELO), pygame.SRCALPHA)
    centro = TAMANHO_BOLA_PELO // 2
    raio = centro - 2
    
    # Cor da bola de pelo (cinza/marrom)
    cor_bola = (101, 67, 33)  # Marrom
    cor_highlight = (140, 94, 50)  # Marrom claro
    cor_sombra = (70, 46, 23)  # Marrom escuro
    
    # Desenhar círculo principal
    pygame.draw.circle(superficie, cor_bola, (centro, centro), raio)
    
    # Adicionar textura de pelo (pequenos círculos)
    for i in range(8):
        angle = (i * 45) * math.pi / 180
        offset_x = int(raio * 0.6 * math.cos(angle))
        offset_y = int(raio * 0.6 * math.sin(angle))
        pygame.draw.circle(superficie, cor_highlight, 
                         (centro + offset_x, centro + offset_y), 2)
    
    # Highlight superior
    pygame.draw.circle(superficie, cor_highlight, 
                     (centro - 2, centro - 2), raio // 3)
    
    # Sombra inferior
    pygame.draw.circle(superficie, cor_sombra, 
                     (centro + 1, centro + 2), raio // 4)
    
    return superficie

def criar_cobra_pixel_art():
    """Cria uma cobra em pixel art"""
    superficie = pygame.Surface((TAMANHO_COBRA, TAMANHO_COBRA), pygame.SRCALPHA)
    superficie.fill((0, 0, 0, 0))  # Transparente
    
    centro = TAMANHO_COBRA // 2
    
    # Corpo da cobra - serpentina
    # Segmento principal (cabeça)
    pygame.draw.rect(superficie, (34, 139, 34), (centro - 6, centro - 6, 12, 12))  # Verde escuro
    pygame.draw.rect(superficie, (50, 205, 50), (centro - 5, centro - 5, 10, 10))  # Verde claro
    
    # Olhos vermelhos
    pygame.draw.circle(superficie, (255, 0, 0), (centro - 2, centro - 2), 1)
    pygame.draw.circle(superficie, (255, 0, 0), (centro + 2, centro - 2), 1)
    
    # Corpo serpentina - segmentos curvos
    for i in range(3):
        offset_x = (i + 1) * 3
        offset_y = int(2 * math.sin(i * 0.8))
        pygame.draw.rect(superficie, (0, 100, 0), 
                        (centro - 4 - offset_x, centro + offset_y - 3, 8, 6))
        pygame.draw.rect(superficie, (34, 139, 34), 
                        (centro - 3 - offset_x, centro + offset_y - 2, 6, 4))
    
    # Língua bifurcada
    pygame.draw.line(superficie, (255, 0, 0), 
                    (centro, centro + 2), (centro, centro + 6), 1)
    pygame.draw.line(superficie, (255, 0, 0), 
                    (centro, centro + 6), (centro - 1, centro + 7), 1)
    pygame.draw.line(superficie, (255, 0, 0), 
                    (centro, centro + 6), (centro + 1, centro + 7), 1)
    
    return superficie
    sons = {}

# Funções para gerar sons sintéticos estilo 8-bit/pixel art (implementação simplificada)
def criar_som_beep_simples(frequencia, duracao, volume=0.3):
    """Cria um beep simples usando pygame mixer"""
    try:
        # Frequência de amostragem baixa para som mais retro
        sample_rate = 11025
        frames = int(duracao * sample_rate)
        
        # Criar buffer de bytes para stereo 16-bit
        import array
        sound_data = array.array('h')  # signed short
        
        for i in range(frames):
            # Onda senoidal simples
            t = i / sample_rate
            value = int(volume * 16383 * math.sin(2 * math.pi * frequencia * t))
            sound_data.append(value)  # Canal esquerdo
            sound_data.append(value)  # Canal direito
        
        # Criar som pygame a partir dos bytes
        sound_bytes = sound_data.tobytes()
        return pygame.mixer.Sound(buffer=sound_bytes)
    
    except Exception as e:
        print(f"Erro ao criar som simples: {e}")
        return None

def criar_som_onda_quadrada(frequencia, duracao, volume=0.2):
    """Cria onda quadrada clássica de 8-bit"""
    try:
        sample_rate = 11025
        frames = int(duracao * sample_rate)
        
        import array
        sound_data = array.array('h')
        
        for i in range(frames):
            # Onda quadrada: alterna entre valores máximo e mínimo
            t = i / sample_rate
            ciclo_pos = (t * frequencia) % 1.0
            value = int(volume * 16383) if ciclo_pos < 0.5 else int(-volume * 16383)
            sound_data.append(value)
            sound_data.append(value)
        
        sound_bytes = sound_data.tobytes()
        return pygame.mixer.Sound(buffer=sound_bytes)
    
    except Exception as e:
        print(f"Erro ao criar onda quadrada: {e}")
        return None

def criar_som_ruido(duracao, volume=0.15):
    """Cria ruído filtrado para efeitos mecânicos"""
    try:
        sample_rate = 11025
        frames = int(duracao * sample_rate)
        
        import array
        sound_data = array.array('h')
        
        for i in range(frames):
            # Ruído com envelope decrescente
            envelope = 1 - (i / frames)
            noise_value = (random.random() * 2 - 1) * volume * envelope
            value = int(noise_value * 16383)
            sound_data.append(value)
            sound_data.append(value)
        
        sound_bytes = sound_data.tobytes()
        return pygame.mixer.Sound(buffer=sound_bytes)
    
    except Exception as e:
        print(f"Erro ao criar ruído: {e}")
        return None

def criar_som_sweep(freq_inicial, freq_final, duracao, volume=0.2):
    """Cria sweep de frequência (útil para transições)"""
    try:
        sample_rate = 11025
        frames = int(duracao * sample_rate)
        
        import array
        sound_data = array.array('h')
        
        for i in range(frames):
            # Interpolação linear da frequência
            t = i / frames
            freq = freq_inicial + (freq_final - freq_inicial) * t
            
            # Onda senoidal com frequência variável
            phase = (i / sample_rate) * freq * 2 * math.pi
            value = int(volume * 16383 * math.sin(phase))
            sound_data.append(value)
            sound_data.append(value)
        
        sound_bytes = sound_data.tobytes()
        return pygame.mixer.Sound(buffer=sound_bytes)
    
    except Exception as e:
        print(f"Erro ao criar sweep: {e}")
        return None

# ========== SONS ESPECÍFICOS DO RATINHO ==========

def criar_som_ratinho_andando():
    """Som sutil de passos do ratinho - muito curto e suave"""
    return criar_som_onda_quadrada(150, 0.08, 0.1)

def criar_som_ratinho_mastigando():
    """Som de mastigação - sequência rápida de cliques"""
    return criar_som_onda_quadrada(400, 0.25, 0.2)

def criar_som_coletando_queijo():
    """Som clássico de coletar queijo - tom alegre"""
    return criar_som_onda_quadrada(659, 0.15, 0.3)  # Mi agudo

def criar_som_coletando_coracao():
    """Som especial para coletar coração - tom caloroso"""
    return criar_som_sweep(261, 523, 0.3, 0.25)  # Dó para Dó agudo

def criar_som_coletando_coracao_dourado():
    """Som premium para coração dourado - sequência ascendente"""
    return criar_som_sweep(330, 659, 0.5, 0.3)  # Mi para Mi agudo

def criar_som_portao_calabouco():
    """Som épico de portão de calabouço abrindo - com rangido"""
    return criar_som_sweep(70, 120, 1.0, 0.2)  # Bem grave e longo

def criar_som_ratoeira_ativada():
    """Som dramático de pisar na ratoeira"""
    return criar_som_ruido(0.4, 0.3)  # Ruído mecânico

def criar_som_nivel_completo():
    """Fanfarra de nível completo - sequência vitoriosa"""
    return criar_som_sweep(220, 880, 0.8, 0.25)  # Lá para Lá agudo

def criar_som_game_over():
    """Som de derrota - descendente e dramático"""
    return criar_som_sweep(440, 110, 1.2, 0.3)  # Lá para Lá grave

def criar_som_power_up_especial():
    """Som de power-up - energético e ascendente"""
    return criar_som_sweep(196, 784, 0.6, 0.25)  # Sol para Sol agudo

def criar_som_chocolate_coletado():
    """Som de chocolate coletado - doce e energético"""
    return criar_som_sweep(330, 660, 0.5, 0.2)  # Mi para Mi agudo - som doce

def criar_som_perigo():
    """Som de alerta/perigo - pulsante"""
    return criar_som_onda_quadrada(200, 0.3, 0.2)

def criar_som_transicao_nivel():
    """Som suave de transição entre níveis"""
    return criar_som_beep_simples(440, 0.4, 0.2)  # Lá

# ========== GERAR TODOS OS SONS ==========

# Gerar sons sintéticos e adicionar à biblioteca (versão completa)
try:
    # Sons originais (mantidos para compatibilidade)
    sons['portao_abrindo'] = criar_som_portao_calabouco()
    sons['coletavel'] = criar_som_coletando_queijo()
    sons['power_up'] = criar_som_power_up_especial()
    
    # Novos sons específicos do ratinho
    sons['ratinho_andando'] = criar_som_ratinho_andando()
    sons['ratinho_mastigando'] = criar_som_ratinho_mastigando()
    sons['queijo_coletado'] = criar_som_coletando_queijo()
    sons['coracao_coletado'] = criar_som_coletando_coracao()
    sons['coracao_dourado_coletado'] = criar_som_coletando_coracao_dourado()
    sons['chocolate_coletado'] = criar_som_chocolate_coletado()
    sons['calabouco_portao'] = criar_som_portao_calabouco()
    sons['ratoeira_ativada'] = criar_som_ratoeira_ativada()
    sons['nivel_completo'] = criar_som_nivel_completo()
    sons['game_over_som'] = criar_som_game_over()
    sons['perigo'] = criar_som_perigo()
    sons['transicao_nivel'] = criar_som_transicao_nivel()
    
    # Verificar se os sons foram criados
    sons_criados = sum(1 for som in [
        'ratinho_andando', 'ratinho_mastigando', 'queijo_coletado', 
        'coracao_coletado', 'coracao_dourado_coletado', 'calabouco_portao',
        'ratoeira_ativada', 'nivel_completo', 'game_over_som', 'perigo',
        'transicao_nivel'
    ] if sons.get(som) is not None)
    
    print(f"✅ {sons_criados}/11 sons sintéticos do ratinho gerados com sucesso!")
    
    if sons_criados < 11:
        print("⚠️ Alguns sons falharam, usando fallbacks...")
        # Fallbacks para sons que falharam
        for nome_som in ['ratinho_andando', 'ratinho_mastigando', 'queijo_coletado']:
            if not sons.get(nome_som):
                sons[nome_som] = sons.get('queijo', None)
        
        for nome_som in ['coracao_coletado', 'coracao_dourado_coletado']:
            if not sons.get(nome_som):
                sons[nome_som] = sons.get('vida', None)
                
except Exception as e:
    print(f"⚠️ Erro ao gerar sons sintéticos: {e}")
    # Fallback para sons existentes se tudo falhar
    sons['ratinho_andando'] = sons.get('queijo', None)
    sons['ratinho_mastigando'] = sons.get('queijo', None)

# Sempre mapear estes sons para os arquivos originais (fora do try/except)
sons['queijo_coletado'] = sons.get('mastigando', None)   # Usa mastigando.mp3
sons['coracao_coletado'] = sons.get('vida', None)        # Usa vida.mp3
sons['coracao_dourado_coletado'] = sons.get('vida', None)
sons['portao_aberto'] = sons.get('portao', None)         # Usa portao.mp3

def tocar_som(nome, volume=None):
    """Toca um som de forma segura e otimizada"""
    if not configurador.configuracoes['efeitos_sonoros']:
        return
    
    if volume is None:
        volume = configurador.configuracoes['volume_som']
    
    # Mapear nomes para os sons carregados
    mapeamento_sons = {
        'mastigando': 'mastigando',    # Som de mastigar queijo
        'queijo_coletado': 'mastigando',  # Som quando coleta queijo
        'ratoeira': 'ratoeira', 
        'iniciar': 'iniciar_jogo',
        'vencendo': 'vencendo',
        'perdendo': 'perdendo',
        'vida': 'vida',
        'miau': 'miau',
        'bolapelo': 'bolapelo',
        'inicio': 'inicio',
        'portao_abrindo': 'portao',
        'portao_aberto': 'portao',  # Som do portão abrindo
        'coletavel': 'mastigando',  # Som genérico de coletar
        'power_up': 'vida',  # Som de power-up
        # Novos sons sintéticos específicos
        'ratinho_andando': 'ratinho_andando',
        'ratinho_mastigando': 'ratinho_mastigando', 
        'coracao_coletado': 'coracao_coletado',
        'coracao_dourado_coletado': 'coracao_dourado_coletado',
        'calabouco_portao': 'calabouco_portao',
        'ratoeira_ativada': 'ratoeira_ativada',
        'nivel_completo': 'nivel_completo',
        'game_over_som': 'game_over_som',
        'perigo': 'perigo',
        'transicao_nivel': 'transicao_nivel'
    }
    
    som_real = mapeamento_sons.get(nome, nome)
    
    try:
        if som_real in sons and sons[som_real]:
            sons[som_real].set_volume(volume)
            sons[som_real].play()
            print(f"🔊 Som '{nome}' ('{som_real}') tocado com sucesso!")
        else:
            print(f"⚠️ Som '{nome}' -> '{som_real}' não encontrado ou é None")
    except Exception as e:
        print(f"❌ Erro ao tocar som '{nome}': {e}")

# Variável global para controlar a música de fundo
musica_fundo_canal = None

def tocar_musica_fundo(nome):
    """Toca música de fundo em loop de forma segura"""
    global musica_fundo_canal
    
    if not configurador.configuracoes['musica']:
        return
    
    try:
        som_real = nome
        if nome in ['inicio']:
            mapeamento_musicas = {
                'inicio': 'inicio'
            }
            som_real = mapeamento_musicas.get(nome, nome)
        
        if som_real in sons and sons[som_real]:
            parar_musica_fundo()
            sons[som_real].set_volume(configurador.configuracoes['volume_musica'])
            musica_fundo_canal = sons[som_real].play(-1, fade_ms=1000)  # Loop com fade
            print(f"🎵 Música de fundo '{nome}' iniciada")
    except Exception as e:
        print(f"Erro ao iniciar música: {e}")

def parar_musica_fundo():
    """Para a música de fundo de forma segura"""
    global musica_fundo_canal
    try:
        if musica_fundo_canal and musica_fundo_canal.get_busy():
            musica_fundo_canal.fadeout(500)  # Fade out suave
            musica_fundo_canal = None
    except Exception as e:
        print(f"Erro ao parar música: {e}")

def desenhar_portao(x, y, habilitado=False):
    """Desenha um portão de calabouço em pixel art melhorado"""
    import math
    
    if not habilitado:
        # Portão fechado - estilo medieval pixel art
        # Fundo da porta (madeira escura)
        pygame.draw.rect(tela, COR_PORTAO_FECHADO, (x + 2, y + 2, TAMANHO_BLOCO - 4, TAMANHO_BLOCO - 4))
        
        # Textura de madeira (linhas horizontais)
        for i in range(2, TAMANHO_BLOCO - 2, 4):
            pygame.draw.line(tela, (101, 67, 33), (x + 3, y + i), (x + TAMANHO_BLOCO - 3, y + i), 1)
        
        # Barras de ferro verticais (mais grossas e definidas)
        barra_width = 2
        for i in range(4):
            barra_x = x + 6 + i * 6
            if barra_x + barra_width < x + TAMANHO_BLOCO - 4:
                # Barra principal
                pygame.draw.rect(tela, COR_PORTAO_FERRO, (barra_x, y + 4, barra_width, TAMANHO_BLOCO - 8))
                # Highlight da barra
                pygame.draw.line(tela, (180, 180, 180), (barra_x, y + 4), (barra_x, y + TAMANHO_BLOCO - 4), 1)
        
        # Barras horizontais decorativas
        pygame.draw.rect(tela, COR_PORTAO_FERRO, (x + 4, y + 8, TAMANHO_BLOCO - 8, 2))
        pygame.draw.rect(tela, COR_PORTAO_FERRO, (x + 4, y + TAMANHO_BLOCO - 10, TAMANHO_BLOCO - 8, 2))
        
        # Fechadura pixel art
        tempo_atual = time.time()
        brilho_fechadura = int(180 + 75 * math.sin(tempo_atual * 1.5))
        cor_fechadura = (255, brilho_fechadura, 0)
        
        # Corpo da fechadura (retângulo)
        pygame.draw.rect(tela, cor_fechadura, (x + TAMANHO_BLOCO - 10, y + TAMANHO_BLOCO // 2 - 3, 6, 6))
        pygame.draw.rect(tela, (200, 150, 0), (x + TAMANHO_BLOCO - 10, y + TAMANHO_BLOCO // 2 - 3, 6, 6), 1)
        
        # Buraco da chave
        pygame.draw.circle(tela, PRETO, (x + TAMANHO_BLOCO - 7, y + TAMANHO_BLOCO // 2), 1)
        
        # Bordas 3D do portão
        pygame.draw.line(tela, (160, 130, 90), (x + 2, y + 2), (x + TAMANHO_BLOCO - 2, y + 2), 2)  # Topo
        pygame.draw.line(tela, (160, 130, 90), (x + 2, y + 2), (x + 2, y + TAMANHO_BLOCO - 2), 2)  # Esquerda
        pygame.draw.line(tela, (80, 50, 20), (x + 2, y + TAMANHO_BLOCO - 2), (x + TAMANHO_BLOCO - 2, y + TAMANHO_BLOCO - 2), 2)  # Baixo
        pygame.draw.line(tela, (80, 50, 20), (x + TAMANHO_BLOCO - 2, y + 2), (x + TAMANHO_BLOCO - 2, y + TAMANHO_BLOCO - 2), 2)  # Direita
        
        # Contorno preto pixel art
        pygame.draw.rect(tela, COR_PAREDE_CONTORNO, (x, y, TAMANHO_BLOCO, TAMANHO_BLOCO), 1)
    else:
        # Portão aberto - entrada mágica com grade cinza e fundo preto
        tempo_atual = time.time()
        
        # Fundo preto para dar impressão de porta aberta
        pygame.draw.rect(tela, PRETO, (x + 2, y + 2, TAMANHO_BLOCO - 4, TAMANHO_BLOCO - 4))
        
        # Grade cinza com leve animação
        intensidade_cinza = int(150 + 30 * math.sin(tempo_atual * 2))
        cor_grade = (intensidade_cinza, intensidade_cinza, intensidade_cinza)
        
        # Padrão de grade mais definido
        for i in range(0, TAMANHO_BLOCO, 6):
            # Linhas verticais da grade
            if i > 2 and i < TAMANHO_BLOCO - 2:
                pygame.draw.line(tela, cor_grade, (x + i, y + 3), (x + i, y + TAMANHO_BLOCO - 3), 1)
            
            # Linhas horizontais da grade
            if i > 2 and i < TAMANHO_BLOCO - 2:
                pygame.draw.line(tela, cor_grade, (x + 3, y + i), (x + TAMANHO_BLOCO - 3, y + i), 1)
        
        # Borda do portal (cinza mais claro)
        cor_borda_cinza = (200, 200, 200)
        pygame.draw.rect(tela, cor_borda_cinza, (x + 1, y + 1, TAMANHO_BLOCO - 2, TAMANHO_BLOCO - 2), 2)
        
        # Pequenos pontos de luz nos cruzamentos da grade para dar efeito mágico
        for i in range(6, TAMANHO_BLOCO, 6):
            for j in range(6, TAMANHO_BLOCO, 6):
                if i < TAMANHO_BLOCO - 2 and j < TAMANHO_BLOCO - 2:
                    brilho = int(100 + 50 * math.sin(tempo_atual * 3 + i * 0.2 + j * 0.2))
                    if brilho > 120:
                        pygame.draw.circle(tela, (255, 255, 255), (x + i, y + j), 1)
        
        # Contorno energético
        pygame.draw.rect(tela, (0, 200, 0), (x, y, TAMANHO_BLOCO, TAMANHO_BLOCO), 1)

def validar_cor(cor):
    """Valida e corrige valores de cor para garantir que estejam no range 0-255"""
    if isinstance(cor, (list, tuple)) and len(cor) >= 3:
        return (
            max(0, min(255, int(cor[0]))),
            max(0, min(255, int(cor[1]))),
            max(0, min(255, int(cor[2])))
        )
    return (255, 255, 255)  # Branco como fallback
    """Valida e corrige valores de cor para garantir que estejam no range 0-255"""
    if isinstance(cor, (list, tuple)) and len(cor) >= 3:
        return (
            max(0, min(255, int(cor[0]))),
            max(0, min(255, int(cor[1]))),
            max(0, min(255, int(cor[2])))
        )
    return (255, 255, 255)  # Branco como fallback

def desenhar_texto_com_contorno(superficie, fonte, texto, cor_texto, cor_contorno, x, y, espessura_contorno=2):
    """Desenha texto com contorno preto para melhor visibilidade"""
    # Desenhar contorno em todas as direções
    for dx in range(-espessura_contorno, espessura_contorno + 1):
        for dy in range(-espessura_contorno, espessura_contorno + 1):
            if dx != 0 or dy != 0:  # Não desenhar no centro
                texto_contorno = fonte.render(texto, True, cor_contorno)
                superficie.blit(texto_contorno, (x + dx, y + dy))
    
    # Desenhar texto principal por cima
    texto_principal = fonte.render(texto, True, cor_texto)
    superficie.blit(texto_principal, (x, y))
    return texto_principal

class Game:
    def __init__(self):
        self.estado = MENU
        self.nivel_atual = 0
        self.pontos_totais = 0
        self.vidas = VIDAS_INICIAIS
        self.labirinto = []
        self.config_nivel = None
        self.usar_gerador_ia = True
        self.nivel_maximo = 50
        self.stats_nivel_anterior = None
        self.tempo_inicio_nivel = None
        self.queijos_coletados_nivel = 0
        self.total_queijos_nivel = 0
        self.morreu_ratoeira = False
        
        self.nome_player = ""
        self.nome_temporario = ""
        self.ranking = self.carregar_ranking()
        
        self.queijos_coletados_para_saida = 0
        self.saida_habilitada = False
        self.posicao_entrada = None
        self.ultima_mensagem_queijos = 0
        
        self.coracoes_dourados = []
        self.chocolates = []
        self.gatos = []
        self.cobras = []
        self.bolas_pelo = []
        
        self.som_miau_tocado = False
        self.som_portao_tocado = False
        
        # Sistema de invencibilidade temporária após captura
        self.rato_invencivel = False
        self.tempo_invencibilidade = 0
        self.duracao_invencibilidade = 3.0  # 3 segundos de invencibilidade
        
        # Sistema de chocolate (energia)
        self.chocolate_ativo = False
        self.tempo_chocolate_inicio = 0
        self.velocidade_original = VELOCIDADE_RATO
        
        # Criar background procedural animado
        self.background_procedural = self.criar_background_procedural()
        self.bg_offset_x = 0
        
        self.img_vida = imagens.get('coracao_placar')
        self.img_queijo = imagens.get('queijo_placar')  
        self.img_tempo = imagens.get('tempo')
        self.img_nivel = imagens.get('nivel')
        
        self.reset_jogo()
    
    def criar_background_procedural(self):
        """Cria um background procedural com padrão pixel art na cor do caminho"""
        # Criar uma superfície para o background
        bg_surface = pygame.Surface((LARGURA + 100, ALTURA))  # Um pouco maior para animação
        bg_surface.fill(COR_CAMINHO)
        
        # Adicionar padrão pixel art
        pixel_size = 8
        random.seed(42)  # Seed fixo para padrão consistente
        
        for x in range(0, LARGURA + 100, pixel_size):
            for y in range(0, ALTURA, pixel_size):
                if random.random() > 0.85:  # 15% de chance de variação
                    # Criar pequenas variações na cor
                    if random.random() > 0.5:
                        cor_variacao = (
                            min(255, COR_CAMINHO[0] + 15),
                            min(255, COR_CAMINHO[1] + 15), 
                            min(255, COR_CAMINHO[2] + 15)
                        )
                    else:
                        cor_variacao = (
                            max(0, COR_CAMINHO[0] - 15),
                            max(0, COR_CAMINHO[1] - 15),
                            max(0, COR_CAMINHO[2] - 15)
                        )
                    pygame.draw.rect(bg_surface, cor_variacao, (x, y, pixel_size, pixel_size))
                
                # Adicionar alguns "tijolos" ou texturas maiores ocasionalmente
                if random.random() > 0.95:
                    tijolo_size = pixel_size * 2
                    cor_tijolo = (
                        max(0, COR_CAMINHO[0] - 25),
                        max(0, COR_CAMINHO[1] - 25),
                        max(0, COR_CAMINHO[2] - 25)
                    )
                    pygame.draw.rect(bg_surface, cor_tijolo, (x, y, tijolo_size, tijolo_size))
        
        return bg_surface
    
    def carregar_ranking(self):
        """Carrega o ranking de um arquivo JSON"""
        try:
            if os.path.exists('ranking.json'):
                with open('ranking.json', 'r', encoding='utf-8') as f:
                    ranking = json.load(f)
                    # Validar e limpar estrutura do ranking (remover data se existir)
                    ranking_limpo = []
                    for record in ranking:
                        if all(key in record for key in ['nome', 'pontuacao', 'nivel']):
                            ranking_limpo.append({
                                'nome': record['nome'],
                                'pontuacao': record['pontuacao'],
                                'nivel': record['nivel']
                            })
                    return ranking_limpo
        except Exception as e:
            print(f"❌ Erro ao carregar ranking: {e}")
        return []
    
    def salvar_ranking(self):
        """Salva o ranking em um arquivo JSON"""
        try:
            with open('ranking.json', 'w', encoding='utf-8') as f:
                json.dump(self.ranking, f, ensure_ascii=False, indent=2)
            print("✅ Ranking salvo com sucesso!")
        except Exception as e:
            print(f"❌ Erro ao salvar ranking: {e}")
    
    def adicionar_ao_ranking(self, nome, pontuacao, nivel):
        """Adiciona uma nova pontuação ao ranking"""
        novo_record = {
            'nome': nome,
            'pontuacao': pontuacao,
            'nivel': nivel
        }
        
        self.ranking.append(novo_record)
        
        # Ordenar por pontuação (maior primeiro) e depois por nível
        self.ranking.sort(key=lambda x: (-x['pontuacao'], -x['nivel']))
        
        # Manter apenas os top 10
        self.ranking = self.ranking[:10]
        
        self.salvar_ranking()
        print(f"🏆 {nome} adicionado ao ranking com {pontuacao} pontos!")
    
    def criar_nivel_basico(self):
        """Cria um nível básico como fallback se a IA falhar"""
        # Labirinto simples 22x16
        labirinto_basico = []
        for linha in range(16):
            row = []
            for coluna in range(22):
                if (linha == 0 or linha == 15 or coluna == 0 or coluna == 21 or
                    (linha % 4 == 2 and coluna % 4 == 2)):
                    row.append(1)  # Parede
                else:
                    row.append(0)  # Caminho livre
            labirinto_basico.append(row)
        
        labirinto_basico[1][1] = 2
        labirinto_basico[14][20] = 3
        
        return {
            'labirinto': labirinto_basico,
            'tempo': 180 - (self.nivel_atual * 5),  # Diminui 5s por nível
            'elementos': {
                'queijos': [(3, 5), (7, 10), (11, 15), (5, 18), (13, 8), (9, 3), (6, 13)],
                'ratoeiras': [(5, 7), (9, 12), (13, 16)]
            }
        }
    
    def obter_stats_nivel_atual(self) -> dict:
        """Coleta estatísticas do nível atual para o gerador IA."""
        if self.tempo_inicio_nivel is None:
            return {}
        
        tempo_gasto = time.time() - self.tempo_inicio_nivel
        tempo_limite = self.config_nivel.get('tempo', 180)
        
        return {
            'tempo_gasto': int(tempo_gasto),
            'tempo_limite': tempo_limite,
            'queijos_coletados': self.queijos_coletados_nivel,
            'total_queijos': self.total_queijos_nivel,
            'morreu_ratoeira': self.morreu_ratoeira,
            'completou_nivel': self.estado in [NIVEL_COMPLETO, VITORIA]
        }
    
    def reset_jogo(self):
        # Verificar se atingiu o nível máximo
        if self.nivel_atual >= self.nivel_maximo:
            self.estado = VITORIA
            return
            
        # Calcular espaçamento progressivo de queijos
        espacamento_atual = ESPACAMENTO_QUEIJO_BASE + int(self.nivel_atual * MULTIPLICADOR_ESPACAMENTO)
        
        # SEMPRE gerar nível usando IA (sem níveis predefinidos)
        try:
            # Passar informação de espaçamento para o gerador IA
            stats_com_espacamento = {}
            if self.stats_nivel_anterior:
                stats_com_espacamento = self.stats_nivel_anterior.copy()
            stats_com_espacamento['espacamento_queijos'] = espacamento_atual
            
            self.config_nivel = gerar_nivel_adaptativo(
                self.nivel_atual + 1, 
                stats_com_espacamento
            )
            print(f"Nível {self.nivel_atual + 1} gerado com IA - Espaçamento: {espacamento_atual} - Dificuldade: {self.config_nivel.get('dificuldade_calculada', {})}")
        except Exception as e:
            print(f"Erro ao gerar nível com IA: {e}. Criando nível básico.")
            # Fallback: criar nível básico
            self.config_nivel = self.criar_nivel_basico()
        
        self.labirinto = [linha[:] for linha in self.config_nivel['labirinto']]
        
        # Encontrar posição inicial do rato
        posicao_inicial = None
        for linha in range(len(self.labirinto)):
            for coluna in range(len(self.labirinto[0])):
                if self.labirinto[linha][coluna] == 2:
                    posicao_inicial = (linha, coluna)
                    self.labirinto[linha][coluna] = 0  # Limpar posição inicial
                    break
            if posicao_inicial:
                break
        
        if not posicao_inicial:
            posicao_inicial = (1, 1)  # Fallback
            
        self.rato = Rato(*posicao_inicial)
        
        # Reset sistema de chocolate a cada nível
        self.chocolate_ativo = False
        self.tempo_chocolate_inicio = 0
        self.rato.atualizar_velocidade(VELOCIDADE_RATO)
        
        # Verificar se o nível foi gerado pela IA (tem elementos definidos)
        if 'elementos' in self.config_nivel:
            # Usar posições geradas pela IA
            elementos = self.config_nivel['elementos']
            posicoes_queijos = elementos['queijos']
            posicoes_ratoeiras = elementos['ratoeiras']
            
            # Adicionar um coração por nível em posição aleatória
            posicoes_livres_para_coracao = self.encontrar_posicoes_livres_gerais(
                set(posicoes_queijos + posicoes_ratoeiras + [posicao_inicial])
            )
            if posicoes_livres_para_coracao:
                posicao_coracao = random.choice(posicoes_livres_para_coracao)
                posicoes_coracoes = [posicao_coracao]
            else:
                posicoes_coracoes = []
            
            print(f"Usando posições da IA: {len(posicoes_queijos)} queijos, {len(posicoes_ratoeiras)} ratoeiras, {len(posicoes_coracoes)} corações")
        else:
            # Usar método tradicional para níveis predefinidos
            posicoes_ocupadas = set()
            posicoes_queijos = self.encontrar_posicoes_livres(
                self.config_nivel['regioes_queijos'], posicoes_ocupadas)
            posicoes_ratoeiras = self.encontrar_posicoes_livres(
                self.config_nivel['regioes_ratoeiras'], posicoes_ocupadas)
            
            # Adicionar coração em nível predefinido
            posicoes_livres_para_coracao = self.encontrar_posicoes_livres_gerais(posicoes_ocupadas)
            if posicoes_livres_para_coracao:
                posicao_coracao = random.choice(posicoes_livres_para_coracao)
                posicoes_coracoes = [posicao_coracao]
                posicoes_ocupadas.add(posicao_coracao)
            else:
                posicoes_coracoes = []
        
        self.queijos = [Queijo(linha, coluna) for linha, coluna in posicoes_queijos]
        self.ratoeiras = [Ratoeira(linha, coluna) for linha, coluna in posicoes_ratoeiras]
        self.coracoes = [Coracao(linha, coluna) for linha, coluna in posicoes_coracoes]
        
        # Gerar coração dourado nos níveis especiais (múltiplos de 5)
        self.coracoes_dourados = []
        if (self.nivel_atual + 1) % NIVEL_MINIMO_CORACAO_DOURADO == 0:  # Níveis 5, 10, 15, 20...
            # Encontrar posição para coração dourado
            posicoes_ocupadas_dourado = set(posicoes_queijos + posicoes_ratoeiras + posicoes_coracoes)
            posicoes_livres_dourado = self.encontrar_posicoes_livres_gerais(posicoes_ocupadas_dourado)
            if posicoes_livres_dourado:
                posicao_dourado = random.choice(posicoes_livres_dourado)
                self.coracoes_dourados = [CoracaoDourado(posicao_dourado[0], posicao_dourado[1])]
                print(f"💛 Coração dourado apareceu no nível especial {self.nivel_atual + 1}!")
        
        # Gerar chocolate (energia) nos níveis especiais - a partir do nível 5, de 3 em 3 níveis
        self.chocolates = []
        if (self.nivel_atual + 1) >= NIVEL_MINIMO_CHOCOLATE and ((self.nivel_atual + 1 - NIVEL_MINIMO_CHOCOLATE) % INTERVALO_CHOCOLATE == 0):
            # Encontrar posição para chocolate
            posicoes_ocupadas_chocolate = set(posicoes_queijos + posicoes_ratoeiras + posicoes_coracoes)
            if self.coracoes_dourados:
                posicoes_ocupadas_chocolate.add((self.coracoes_dourados[0].linha, self.coracoes_dourados[0].coluna))
            
            posicoes_livres_chocolate = self.encontrar_posicoes_livres_gerais(posicoes_ocupadas_chocolate)
            if posicoes_livres_chocolate:
                posicao_chocolate = random.choice(posicoes_livres_chocolate)
                self.chocolates = [Chocolate(posicao_chocolate[0], posicao_chocolate[1])]
                print(f"🍫 Chocolate (energia) apareceu no nível {self.nivel_atual + 1}!")
        
        # Adicionar gatos patrulheiros (1 gato por nível a partir do nível 5)
        self.gatos = []
        self.bolas_pelo = []
        if self.nivel_atual >= 4:  # A partir do nível 5
            num_gatos = 1 + (self.nivel_atual // 8)  # 1 gato + 1 extra a cada 8 níveis (ajustado para 50 níveis)
            posicoes_ocupadas_gatos = set(posicoes_queijos + posicoes_ratoeiras + posicoes_coracoes + [posicao_inicial])
            if self.coracoes_dourados:
                posicoes_ocupadas_gatos.add((self.coracoes_dourados[0].linha, self.coracoes_dourados[0].coluna))
            
            # Encontrar posições para gatos garantindo separação
            posicoes_gatos_separadas = []
            posicoes_disponiveis = self.encontrar_posicoes_lado_oposto(posicao_inicial, posicoes_ocupadas_gatos)
            
            # Se não houver posições suficientes do lado oposto, usar posições gerais
            if len(posicoes_disponiveis) < num_gatos:
                posicoes_gerais_gatos = self.encontrar_posicoes_livres_gerais(posicoes_ocupadas_gatos)
                for pos in posicoes_gerais_gatos:
                    if pos not in posicoes_disponiveis:
                        posicoes_disponiveis.append(pos)
            
            # Separar gatos com distância mínima de 5 blocos
            distancia_minima_gatos = 5
            for pos in posicoes_disponiveis:
                pode_colocar = True
                for pos_existente in posicoes_gatos_separadas:
                    distancia = abs(pos[0] - pos_existente[0]) + abs(pos[1] - pos_existente[1])
                    if distancia < distancia_minima_gatos:
                        pode_colocar = False
                        break
                
                if pode_colocar:
                    posicoes_gatos_separadas.append(pos)
                    if len(posicoes_gatos_separadas) >= num_gatos:
                        break
            
            # Se não conseguiu separar suficientemente, usar as primeiras posições
            if len(posicoes_gatos_separadas) < num_gatos:
                while len(posicoes_gatos_separadas) < num_gatos and len(posicoes_gatos_separadas) < len(posicoes_disponiveis):
                    pos = posicoes_disponiveis[len(posicoes_gatos_separadas)]
                    if pos not in posicoes_gatos_separadas:
                        posicoes_gatos_separadas.append(pos)
            
            for i, posicao_gato in enumerate(posicoes_gatos_separadas):
                gato = GatoPatrulheiro(posicao_gato[0], posicao_gato[1], self.nivel_atual + 1)
                self.gatos.append(gato)
                print(f"🐱 Gato patrulheiro {i+1} adicionado no nível {self.nivel_atual + 1} em ({posicao_gato[0]}, {posicao_gato[1]})!")
            
            # Tocar som do miau apenas uma vez quando gatos aparecem
            if self.gatos and not self.som_miau_tocado:
                tocar_som('miau')
                self.som_miau_tocado = True
                print("🔊 Som do miau tocado - gatos apareceram!")
        
        # Adicionar cobras atiradoras (a partir do nível 15)
        self.cobras = []
        if self.nivel_atual >= 15:
            if self.nivel_atual < 25:
                num_cobras = 1
            else:
                num_cobras = 1 + ((self.nivel_atual - 25) // 10)
            
            # Posições ocupadas incluindo gatos
            posicoes_ocupadas_cobras = set(posicoes_queijos + posicoes_ratoeiras + posicoes_coracoes + [posicao_inicial])
            if self.coracoes_dourados:
                posicoes_ocupadas_cobras.add((self.coracoes_dourados[0].linha, self.coracoes_dourados[0].coluna))
            
            # Adicionar posições dos gatos às ocupadas
            for gato in self.gatos:
                posicoes_ocupadas_cobras.add((gato.linha, gato.coluna))
            
            # Encontrar posições livres para cobras longe dos gatos
            posicoes_livres_cobras = []
            posicoes_candidatas = self.encontrar_posicoes_lado_oposto(posicao_inicial, posicoes_ocupadas_cobras)
            
            # Se não houver posições suficientes do lado oposto, usar posições gerais
            if len(posicoes_candidatas) < num_cobras:
                posicoes_gerais_cobras = self.encontrar_posicoes_livres_gerais(posicoes_ocupadas_cobras)
                for pos in posicoes_gerais_cobras:
                    if pos not in posicoes_candidatas:
                        posicoes_candidatas.append(pos)
            
            # Garantir distância mínima entre cobras e gatos
            distancia_minima_cobra_gato = 7  # Distância mínima aumentada
            for pos_cobra in posicoes_candidatas:
                distancia_ok = True
                for gato in self.gatos:
                    distancia = abs(pos_cobra[0] - gato.linha) + abs(pos_cobra[1] - gato.coluna)
                    if distancia < distancia_minima_cobra_gato:
                        distancia_ok = False
                        break
                if distancia_ok:
                    posicoes_livres_cobras.append(pos_cobra)
                    if len(posicoes_livres_cobras) >= num_cobras:
                        break
            
            # Adicionar cobras
            for i in range(min(num_cobras, len(posicoes_livres_cobras))):
                posicao_cobra = posicoes_livres_cobras[i]
                cobra = Cobra(posicao_cobra[0], posicao_cobra[1], self.nivel_atual + 1)
                self.cobras.append(cobra)
                print(f"🐍 Cobra atiradora {i+1} adicionada no nível {self.nivel_atual + 1} em ({posicao_cobra[0]}, {posicao_cobra[1]})!")
            
            if self.cobras:
                print(f"🐍🎯 {len(self.cobras)} cobra(s) ativa(s) - cuidado com o veneno!")
        
        
        # Atualizar labirinto com ratoeiras
        for linha, coluna in posicoes_ratoeiras:
            self.labirinto[linha][coluna] = 4
        
        # Criar aberturas reais nas bordas
        self.posicao_entrada = posicao_inicial  # Armazenar posição da entrada
        saida_pos = self.encontrar_saida()
        if saida_pos:
            self.saida = type('Saida', (), {'linha': saida_pos[0], 'coluna': saida_pos[1]})()
        self.criar_aberturas_reais(posicao_inicial, saida_pos)
        
        # Reset estatísticas do nível e controles de progressão
        self.tempo_inicio = time.time()
        self.tempo_inicio_nivel = time.time()
        self.tempo_restante = self.config_nivel['tempo']
        self.queijos_coletados_nivel = 0
        self.total_queijos_nivel = len(self.queijos)
        self.morreu_ratoeira = False
        
        # Reset controle de progressão
        self.queijos_coletados_para_saida = 0
        self.saida_habilitada = False
        self.ultima_mensagem_queijos = 0  # Reset controle de mensagem
        self.som_miau_tocado = False  # Reset controle do som do miau
        self.som_portao_tocado = False  # Reset controle do som do portão
        
        # Reset sistema de invencibilidade
        self.rato_invencivel = False
        self.tempo_invencibilidade = 0
    
    def encontrar_saida(self):
        """Encontra a posição da saída no labirinto."""
        for linha in range(len(self.labirinto)):
            for coluna in range(len(self.labirinto[0])):
                if self.labirinto[linha][coluna] == 3:
                    return (linha, coluna)
        return None
    
    def criar_aberturas_reais(self, entrada_pos, saida_pos):
        """Cria aberturas reais no labirinto removendo paredes até as bordas."""
        altura_lab = len(self.labirinto)
        largura_lab = len(self.labirinto[0])
        
        # Criar abertura para a entrada
        entrada_linha, entrada_coluna = entrada_pos
        
        # Encontrar a borda mais próxima da entrada
        dist_topo = entrada_linha
        dist_esquerda = entrada_coluna
        dist_baixo = altura_lab - 1 - entrada_linha
        dist_direita = largura_lab - 1 - entrada_coluna
        
        min_dist_entrada = min(dist_topo, dist_esquerda, dist_baixo, dist_direita)
        
        # Criar caminho da entrada para a borda mais próxima
        if min_dist_entrada == dist_topo:  # Abrir para cima
            for y in range(entrada_linha):
                if self.labirinto[y][entrada_coluna] == 1:
                    self.labirinto[y][entrada_coluna] = 0
        elif min_dist_entrada == dist_esquerda:  # Abrir para esquerda
            for x in range(entrada_coluna):
                if self.labirinto[entrada_linha][x] == 1:
                    self.labirinto[entrada_linha][x] = 0
        elif min_dist_entrada == dist_baixo:  # Abrir para baixo
            for y in range(entrada_linha + 1, altura_lab):
                if self.labirinto[y][entrada_coluna] == 1:
                    self.labirinto[y][entrada_coluna] = 0
        elif min_dist_entrada == dist_direita:  # Abrir para direita
            for x in range(entrada_coluna + 1, largura_lab):
                if self.labirinto[entrada_linha][x] == 1:
                    self.labirinto[entrada_linha][x] = 0
        
        # Criar abertura para a saída
        if saida_pos:
            saida_linha, saida_coluna = saida_pos
            
            # Encontrar a borda mais próxima da saída
            dist_topo = saida_linha
            dist_esquerda = saida_coluna
            dist_baixo = altura_lab - 1 - saida_linha
            dist_direita = largura_lab - 1 - saida_coluna
            
            min_dist_saida = min(dist_topo, dist_esquerda, dist_baixo, dist_direita)
            
            # Criar caminho da saída para a borda mais próxima
            if min_dist_saida == dist_topo:  # Abrir para cima
                for y in range(saida_linha):
                    if self.labirinto[y][saida_coluna] == 1:
                        self.labirinto[y][saida_coluna] = 0
            elif min_dist_saida == dist_esquerda:  # Abrir para esquerda
                for x in range(saida_coluna):
                    if self.labirinto[saida_linha][x] == 1:
                        self.labirinto[saida_linha][x] = 0
            elif min_dist_saida == dist_baixo:  # Abrir para baixo
                for y in range(saida_linha + 1, altura_lab):
                    if self.labirinto[y][saida_coluna] == 1:
                        self.labirinto[y][saida_coluna] = 0
            elif min_dist_saida == dist_direita:  # Abrir para direita
                for x in range(saida_coluna + 1, largura_lab):
                    if self.labirinto[saida_linha][x] == 1:
                        self.labirinto[saida_linha][x] = 0
    
    def encontrar_posicoes_livres(self, regioes, evitar_posicoes=None):
        if evitar_posicoes is None:
            evitar_posicoes = set()
        
        posicoes = []
        for regiao in regioes:
            linha_inicio, linha_fim, col_inicio, col_fim = regiao
            tentativas = []
            
            for linha in range(linha_inicio, linha_fim):
                for coluna in range(col_inicio, col_fim):
                    if (linha < len(self.labirinto) and coluna < len(self.labirinto[0]) and
                        self.labirinto[linha][coluna] == 0 and 
                        (linha, coluna) not in evitar_posicoes):
                        tentativas.append((linha, coluna))
            
            if tentativas:
                posicao = random.choice(tentativas)
                posicoes.append(posicao)
                evitar_posicoes.add(posicao)
        
        return posicoes
    
    def encontrar_posicoes_livres_gerais(self, evitar_posicoes=None):
        """Encontra posições livres em todo o labirinto, evitando posições específicas."""
        if evitar_posicoes is None:
            evitar_posicoes = set()
        
        posicoes_livres = []
        for linha in range(1, len(self.labirinto) - 1):
            for coluna in range(1, len(self.labirinto[0]) - 1):
                if (self.labirinto[linha][coluna] == 0 and 
                    (linha, coluna) not in evitar_posicoes):
                    posicoes_livres.append((linha, coluna))
        
        return posicoes_livres
    
    def encontrar_posicoes_lado_oposto(self, posicao_rato, evitar_posicoes=None):
        """Encontra posições livres do lado oposto ao rato no labirinto."""
        if evitar_posicoes is None:
            evitar_posicoes = set()
        
        rato_linha, rato_coluna = posicao_rato
        altura_lab = len(self.labirinto)
        largura_lab = len(self.labirinto[0])
        
        # Calcular centro do labirinto
        centro_linha = altura_lab // 2
        centro_coluna = largura_lab // 2
        
        # Determinar que lado o rato está
        rato_lado_esquerdo = rato_coluna < centro_coluna
        rato_lado_superior = rato_linha < centro_linha
        
        posicoes_opostas = []
        
        # Procurar posições no lado oposto
        for linha in range(1, altura_lab - 1):
            for coluna in range(1, largura_lab - 1):
                if (self.labirinto[linha][coluna] == 0 and 
                    (linha, coluna) not in evitar_posicoes):
                    
                    # Verificar se está no lado oposto
                    esta_lado_oposto = False
                    
                    # Oposto horizontal
                    if rato_lado_esquerdo and coluna > centro_coluna:
                        esta_lado_oposto = True
                    elif not rato_lado_esquerdo and coluna < centro_coluna:
                        esta_lado_oposto = True
                    
                    # Oposto vertical (adicional)
                    if rato_lado_superior and linha > centro_linha:
                        esta_lado_oposto = True
                    elif not rato_lado_superior and linha < centro_linha:
                        esta_lado_oposto = True
                    
                    if esta_lado_oposto:
                        posicoes_opostas.append((linha, coluna))
        
        return posicoes_opostas
    
    def processar_eventos(self):
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                return False
            elif evento.type == pygame.KEYDOWN:
                if self.estado == MENU:
                    if evento.key == pygame.K_SPACE or evento.key == pygame.K_RETURN:
                        # Ir para entrada de nome antes de começar o jogo
                        self.estado = ENTRADA_NOME
                        self.nome_temporario = ""
                    elif evento.key == pygame.K_r:  # Ver ranking
                        self.estado = RANKING
                    elif evento.key == pygame.K_s:  # Seleção de nível
                        self.estado = SELECIONAR_NIVEL
                    elif evento.key == pygame.K_ESCAPE:
                        return False
                elif self.estado == ENTRADA_NOME:
                    if evento.key == pygame.K_RETURN or evento.key == pygame.K_KP_ENTER:
                        if len(self.nome_temporario.strip()) > 0:
                            self.nome_player = self.nome_temporario.strip()
                            parar_musica_fundo()
                            tocar_som('iniciar')
                            self.estado = JOGANDO
                            self.nivel_atual = 0
                            self.pontos_totais = 0
                            self.stats_nivel_anterior = None
                            self.reset_jogo()
                    elif evento.key == pygame.K_BACKSPACE:
                        self.nome_temporario = self.nome_temporario[:-1]
                    elif evento.key == pygame.K_ESCAPE:
                        self.estado = MENU
                    else:
                        # Adicionar caractere digitado
                        if len(self.nome_temporario) < 15 and evento.unicode.isprintable():
                            self.nome_temporario += evento.unicode
                elif self.estado == RANKING:
                    if evento.key == pygame.K_ESCAPE:
                        self.estado = MENU
                elif self.estado == SELECIONAR_NIVEL:
                    if evento.key == pygame.K_ESCAPE:
                        self.estado = MENU
                    elif evento.key >= pygame.K_1 and evento.key <= pygame.K_9:
                        nivel_selecionado = evento.key - pygame.K_1
                        if nivel_selecionado < self.nivel_maximo:
                            self.nivel_atual = nivel_selecionado
                            self.pontos_totais = 0
                            self.stats_nivel_anterior = None
                            parar_musica_fundo()  # Para a música de fundo do menu
                            tocar_som('iniciar')
                            self.estado = JOGANDO
                            self.reset_jogo()
                elif self.estado == JOGANDO:
                    if evento.key == pygame.K_ESCAPE:
                        tocar_musica_fundo('inicio')  # Reinicia música do menu
                        self.estado = MENU
                    elif evento.key == pygame.K_r:
                        self.reset_jogo()
                elif self.estado == NIVEL_COMPLETO:
                    if evento.key == pygame.K_SPACE or evento.key == pygame.K_RETURN:
                        self.stats_nivel_anterior = self.obter_stats_nivel_atual()
                        self.nivel_atual += 1
                        
                        if self.nivel_atual >= self.nivel_maximo:
                            self.estado = VITORIA
                        else:
                            self.estado = JOGANDO
                            self.reset_jogo()
                    elif evento.key == pygame.K_m:
                        tocar_musica_fundo('inicio')  # Reinicia música do menu
                        self.estado = MENU
                    elif evento.key == pygame.K_ESCAPE:
                        return False
                elif self.estado in [GAME_OVER, VITORIA]:
                    if evento.key == pygame.K_r:
                        # Adicionar ao ranking antes de reiniciar
                        if self.nome_player and self.pontos_totais > 0:
                            self.adicionar_ao_ranking(self.nome_player, self.pontos_totais, self.nivel_atual)
                        
                        parar_musica_fundo()  # Para música do menu antes de reiniciar
                        self.estado = ENTRADA_NOME  # Volta para entrada de nome
                        self.nome_temporario = self.nome_player  # Pré-preenche com nome anterior
                        self.nivel_atual = 0
                        self.pontos_totais = 0
                        self.vidas = VIDAS_INICIAIS
                        self.stats_nivel_anterior = None
                    elif evento.key == pygame.K_m:
                        # Adicionar ao ranking antes de voltar ao menu
                        if self.nome_player and self.pontos_totais > 0:
                            self.adicionar_ao_ranking(self.nome_player, self.pontos_totais, self.nivel_atual)
                        
                        tocar_musica_fundo('inicio')  # Reinicia música do menu
                        self.estado = MENU
                    elif evento.key == pygame.K_ESCAPE:
                        # Adicionar ao ranking antes de sair
                        if self.nome_player and self.pontos_totais > 0:
                            self.adicionar_ao_ranking(self.nome_player, self.pontos_totais, self.nivel_atual)
                        return False
                elif self.estado == SEM_VIDAS:
                    if evento.key == pygame.K_r:
                        # Adicionar ao ranking antes de reiniciar
                        if self.nome_player and self.pontos_totais > 0:
                            self.adicionar_ao_ranking(self.nome_player, self.pontos_totais, self.nivel_atual)
                        
                        parar_musica_fundo()  # Para música do menu antes de reiniciar
                        self.estado = ENTRADA_NOME  # Volta para entrada de nome
                        self.nome_temporario = self.nome_player  # Pré-preenche com nome anterior
                        self.nivel_atual = 0
                        self.pontos_totais = 0
                        self.vidas = VIDAS_INICIAIS
                        self.stats_nivel_anterior = None
                    elif evento.key == pygame.K_m:
                        # Adicionar ao ranking antes de voltar ao menu
                        if self.nome_player and self.pontos_totais > 0:
                            self.adicionar_ao_ranking(self.nome_player, self.pontos_totais, self.nivel_atual)
                        
                        tocar_musica_fundo('inicio')  # Reinicia música do menu
                        self.estado = MENU
                    elif evento.key == pygame.K_ESCAPE:
                        # Adicionar ao ranking antes de sair
                        if self.nome_player and self.pontos_totais > 0:
                            self.adicionar_ao_ranking(self.nome_player, self.pontos_totais, self.nivel_atual)
                        return False
        return True
    
    def atualizar(self):
        """Atualiza o estado do jogo"""
        # Atualizar animação do background procedural
        self.bg_offset_x -= VELOCIDADE_BACKGROUND
        if self.bg_offset_x <= -100:  # Resetar quando sair da tela
            self.bg_offset_x = 0
        
        if self.estado == JOGANDO:
            # Atualizar sistema de chocolate (energia)
            if self.chocolate_ativo:
                tempo_chocolate_ativo = time.time() - self.tempo_chocolate_inicio
                if tempo_chocolate_ativo >= DURACAO_CHOCOLATE:
                    self.chocolate_ativo = False
                    self.rato.atualizar_velocidade(VELOCIDADE_RATO)
                    print("⚡ Efeito do chocolate expirou - velocidade normal restaurada")
            
            # Atualizar sistema de invencibilidade temporária
            if self.rato_invencivel:
                if time.time() - self.tempo_invencibilidade >= self.duracao_invencibilidade:
                    self.rato_invencivel = False
                    print("🛡️ Invencibilidade do rato expirou")
            
            # Processar movimento do rato com teclas
            if hasattr(self, 'rato'):
                teclas = pygame.key.get_pressed()
                if teclas[pygame.K_LEFT] or teclas[pygame.K_a]:
                    self.rato.mover('esquerda', self.labirinto, self.saida_habilitada)
                elif teclas[pygame.K_RIGHT] or teclas[pygame.K_d]:
                    self.rato.mover('direita', self.labirinto, self.saida_habilitada)
                elif teclas[pygame.K_UP] or teclas[pygame.K_w]:
                    self.rato.mover('cima', self.labirinto, self.saida_habilitada)
                elif teclas[pygame.K_DOWN] or teclas[pygame.K_s]:
                    self.rato.mover('baixo', self.labirinto, self.saida_habilitada)
            
            # Atualizar tempo
            self.tempo_restante = self.config_nivel['tempo'] - (time.time() - self.tempo_inicio)
            
            if self.tempo_restante <= 0:
                # Marcar que morreu por tempo para as estatísticas
                self.stats_nivel_anterior = self.obter_stats_nivel_atual()
                tocar_som('game_over_som')  # Som dramático de game over
                self.estado = GAME_OVER
                return
            
            # Atualizar rato
            if hasattr(self, 'rato'):
                self.rato.atualizar(self.labirinto)
                
                # Verificar colisão com ratoeiras
                for ratoeira in self.ratoeiras:
                    if (self.rato.linha == ratoeira.linha and 
                        self.rato.coluna == ratoeira.coluna and 
                        not ratoeira.usada):
                        
                        ratoeira.usada = True
                        self.morreu_ratoeira = True
                        
                        # Descontar vida
                        self.vidas -= 1
                        tocar_som('ratoeira')
                        
                        # Descontar tempo (10 segundos)
                        self.tempo_inicio -= PENALIDADE_TEMPO_RATOEIRA
                        
                        # Verificar se ainda tem vidas
                        if self.vidas <= 0:
                            self.stats_nivel_anterior = self.obter_stats_nivel_atual()
                            self.estado = SEM_VIDAS
                            return
                        
                        break
                
                # Verificar colisão com corações dourados
                for coracao in self.coracoes_dourados[:]:
                    if (abs(self.rato.x - coracao.x) < TAMANHO_BLOCO // 2 and 
                        abs(self.rato.y - coracao.y) < TAMANHO_BLOCO // 2 and
                        not coracao.coletado):
                        coracao.coletado = True
                        self.coracoes_dourados.remove(coracao)
                        self.vidas += PONTOS_CORACAO_DOURADO  # Ganhar 3 vidas
                        self.pontos_totais += 50  # Bonus de pontos para coração dourado
                        tocar_som('coracao_dourado_coletado')  # Som especial para coração dourado
                        break
                
                # Verificar colisão com corações normais
                for coracao in self.coracoes[:]:
                    if (abs(self.rato.x - coracao.x) < TAMANHO_BLOCO // 2 and 
                        abs(self.rato.y - coracao.y) < TAMANHO_BLOCO // 2 and
                        not coracao.coletado):
                        coracao.coletado = True
                        self.coracoes.remove(coracao)
                        self.vidas += PONTOS_CORACAO  # Ganhar 1 vida
                        self.pontos_totais += 20  # Bonus de pontos para coração normal
                        tocar_som('coracao_coletado')  # Som específico para coração normal
                        break
                
                # Verificar colisão com chocolates (energia)
                for chocolate in self.chocolates[:]:
                    if (abs(self.rato.x - chocolate.x) < TAMANHO_BLOCO // 2 and 
                        abs(self.rato.y - chocolate.y) < TAMANHO_BLOCO // 2 and
                        not chocolate.coletado):
                        chocolate.coletado = True
                        self.chocolates.remove(chocolate)
                        self.pontos_totais += 30  # Bonus de pontos para chocolate
                        tocar_som('chocolate_coletado')  # Som específico para chocolate
                        
                        # Ativar efeito de velocidade
                        self.chocolate_ativo = True
                        self.tempo_chocolate_inicio = time.time()
                        self.rato.atualizar_velocidade(VELOCIDADE_RATO_CHOCOLATE)
                        print(f"⚡🍫 CHOCOLATE COLETADO! Rato ficou ELÉTRICO por {DURACAO_CHOCOLATE} segundos! ⚡")
                        break
                
                # Verificar colisão com queijos
                for queijo in self.queijos[:]:
                    if (abs(self.rato.x - queijo.x) < TAMANHO_BLOCO // 2 and 
                        abs(self.rato.y - queijo.y) < TAMANHO_BLOCO // 2 and
                        not queijo.coletado):
                        queijo.coletado = True
                        self.queijos.remove(queijo)
                        self.queijos_coletados_nivel += 1
                        self.queijos_coletados_para_saida += 1
                        self.pontos_totais += PONTOS_QUEIJO  # Somar pontos do queijo
                        tocar_som('queijo_coletado')  # Som específico para queijo
                        
                        # Verificar se coletou todos os queijos necessários
                        if self.queijos_coletados_para_saida >= calcular_queijos_necessarios(self.nivel_atual + 1):
                            self.saida_habilitada = True
                            # Tocar som do portão apenas na primeira vez que é liberado
                            if not self.som_portao_tocado:
                                tocar_som('portao_aberto')  # Som do portão abrindo (portao.mp3)
                                self.som_portao_tocado = True
                            queijos_necessarios = calcular_queijos_necessarios(self.nivel_atual + 1)
                            print(f"🚪 Saída habilitada! Coletou {self.queijos_coletados_para_saida}/{queijos_necessarios} queijos.")
                        break
                
                # Verificar se chegou na saída (se habilitada)
                if (self.saida_habilitada and 
                    hasattr(self, 'saida') and 
                    self.rato.linha == self.saida.linha and 
                    self.rato.coluna == self.saida.coluna):
                    
                    # Marcar que completou o nível (sem incrementar ainda)
                    self.stats_nivel_anterior = self.obter_stats_nivel_atual()
                    tocar_som('nivel_completo')  # Fanfarra de nível completo
                    
                    # Verificar se completou todos os níveis
                    if self.nivel_atual + 1 >= self.nivel_maximo:
                        self.estado = VITORIA
                    else:
                        self.estado = NIVEL_COMPLETO
                    return
            
            # Atualizar gatos patrulheiros
            for gato in self.gatos:
                resultado = gato.atualizar(self.labirinto, self.bolas_pelo, self.rato)
                
                # Verificar se o gato capturou o rato
                if resultado == 'rato_capturado':
                    self.receber_dano()
                    break
            
            # Atualizar cobras atiradoras
            for cobra in self.cobras:
                cobra.atualizar(self.labirinto, self.rato)
                
                # Verificar colisão dos tiros de veneno com o rato
                for tiro in cobra.tiros:
                    if tiro.ativo and not self.rato_invencivel:
                        # Verificar se o tiro de veneno atingiu o rato
                        dist_x = abs(tiro.x - (self.rato.x + TAMANHO_BLOCO // 2))
                        dist_y = abs(tiro.y - (self.rato.y + TAMANHO_BLOCO // 2))
                        if dist_x < TAMANHO_BLOCO // 2 and dist_y < TAMANHO_BLOCO // 2:
                            tiro.ativo = False
                            self.vidas -= 1  # Perder uma vida
                            tocar_som('ratoeira')  # Som de dano
                            print(f"🐍� Rato foi atingido por veneno de cobra! Vidas restantes: {self.vidas}")
                            
                            # Ativar invencibilidade temporária
                            self.rato_invencivel = True
                            self.tempo_invencibilidade = time.time()
                            
                            # Verificar se ainda tem vidas
                            if self.vidas <= 0:
                                self.morreu_ratoeira = False  # Morreu por cobra, não ratoeira
                                self.stats_nivel_anterior = self.obter_stats_nivel_atual()
                                tocar_som('perdendo')
                                self.estado = SEM_VIDAS
                                return
                            break
            
            # Atualizar bolas de pelo
            for bola in self.bolas_pelo[:]:
                bola.atualizar(self.labirinto)
                if bola.expirou():
                    self.bolas_pelo.remove(bola)
                elif hasattr(self, 'rato') and bola.colidiu_com_rato(self.rato) and not self.rato_invencivel:
                    # Rato foi atingido por bola de pelo
                    self.bolas_pelo.remove(bola)
                    self.vidas -= 1  # Perder uma vida
                    tocar_som('ratoeira')  # Som de dano
                    print(f"🐾 Bola de pelo atingiu o rato! Vidas restantes: {self.vidas}")
                    
                    # Ativar invencibilidade temporária
                    self.rato_invencivel = True
                    self.tempo_invencibilidade = time.time()
                    
                    # Verificar se ainda tem vidas
                    if self.vidas <= 0:
                        self.morreu_ratoeira = False  # Morreu por gato, não ratoeira
                        self.stats_nivel_anterior = self.obter_stats_nivel_atual()
                        tocar_som('perdendo')
                        self.estado = SEM_VIDAS
                        return
                    # Não reposicionar o rato - ele continua onde está com invencibilidade temporária
                    break
    
    def desenhar(self):
        """Desenha o jogo na tela"""
        # Desenhar background procedural animado
        if hasattr(self, 'background_procedural'):
            # Desenhar o background com animação horizontal
            tela.blit(self.background_procedural, (self.bg_offset_x, 0))
        else:
            # Fallback: cor sólida do caminho
            tela.fill(COR_CAMINHO)
        
        if self.estado == MENU:
            self.desenhar_menu()
        elif self.estado == ENTRADA_NOME:
            self.desenhar_entrada_nome()
        elif self.estado == RANKING:
            self.desenhar_ranking()
        elif self.estado == SELECIONAR_NIVEL:
            self.desenhar_selecionar_nivel()
        elif self.estado == JOGANDO:
            self.desenhar_jogo()
        elif self.estado == NIVEL_COMPLETO:
            self.desenhar_nivel_completo()
        elif self.estado == GAME_OVER:
            self.desenhar_game_over()
        elif self.estado == VITORIA:
            self.desenhar_vitoria()
        elif self.estado == SEM_VIDAS:
            self.desenhar_sem_vidas()
        
        pygame.display.flip()
    
    def desenhar_menu(self):
        """Desenha o menu principal"""
        # Fundo escuro
        overlay = pygame.Surface((LARGURA, ALTURA))
        overlay.set_alpha(150)
        overlay.fill(PRETO)
        tela.blit(overlay, (0, 0))
        
        # Título
        titulo = fonte_titulo.render("RATINHO NO LABIRINTO", True, DOURADO)
        titulo_rect = titulo.get_rect(center=(LARGURA//2, ALTURA//3))
        tela.blit(titulo, titulo_rect)
        
        # Instruções
        instrucoes = [
            "SPACE - Iniciar Jogo",
            "R - Ver Ranking",
            "ESC - Sair",
            "",
            "Use as SETAS para mover",
            "Colete queijos e evite ratoeiras"
        ]
        
        for i, instrucao in enumerate(instrucoes):
            if instrucao:
                cor = AMARELO if instrucao.startswith(("SPACE", "R", "ESC")) else BRANCO
                texto = fonte_pixel.render(instrucao, True, cor)
                texto_rect = texto.get_rect(center=(LARGURA//2, ALTURA//2 + i * 30))
                tela.blit(texto, texto_rect)
    
    def desenhar_entrada_nome(self):
        """Desenha a tela de entrada de nome do player"""
        # Fundo escuro
        overlay = pygame.Surface((LARGURA, ALTURA))
        overlay.set_alpha(150)
        overlay.fill(PRETO)
        tela.blit(overlay, (0, 0))
        
        # Título
        titulo = fonte_titulo.render("DIGITE SEU NOME", True, DOURADO)
        titulo_rect = titulo.get_rect(center=(LARGURA//2, ALTURA//3))
        tela.blit(titulo, titulo_rect)
        
        # Campo de entrada
        campo_largura = 300
        campo_altura = 40
        campo_x = (LARGURA - campo_largura) // 2
        campo_y = ALTURA // 2
        
        # Desenhar campo de entrada
        pygame.draw.rect(tela, BRANCO, (campo_x, campo_y, campo_largura, campo_altura))
        pygame.draw.rect(tela, PRETO, (campo_x + 2, campo_y + 2, campo_largura - 4, campo_altura - 4))
        
        # Desenhar nome sendo digitado
        nome_display = self.nome_temporario + "|" if len(self.nome_temporario) < 15 else self.nome_temporario
        texto_nome = fonte_pixel.render(nome_display, True, BRANCO)
        texto_rect = texto_nome.get_rect(center=(LARGURA//2, campo_y + campo_altura//2))
        tela.blit(texto_nome, texto_rect)
        
        # Instruções
        instrucoes = [
            f"Nome: {len(self.nome_temporario)}/15 caracteres",
            "",
            "ENTER - Confirmar",
            "BACKSPACE - Apagar",
            "ESC - Voltar ao menu"
        ]
        
        for i, instrucao in enumerate(instrucoes):
            if instrucao:
                cor = AMARELO if instrucao.startswith(("ENTER", "BACKSPACE", "ESC")) else BRANCO
                texto = fonte_pixel.render(instrucao, True, cor)
                texto_rect = texto.get_rect(center=(LARGURA//2, campo_y + 80 + i * 25))
                tela.blit(texto, texto_rect)
    
    def desenhar_ranking(self):
        """Desenha a tela de ranking"""
        # Fundo escuro
        overlay = pygame.Surface((LARGURA, ALTURA))
        overlay.set_alpha(150)
        overlay.fill(PRETO)
        tela.blit(overlay, (0, 0))
        
        # Título
        titulo = fonte_titulo.render("🏆 RANKING 🏆", True, DOURADO)
        titulo_rect = titulo.get_rect(center=(LARGURA//2, 80))
        tela.blit(titulo, titulo_rect)
        
        # Cabeçalho
        cabecalho = "POS   NOME              PONTOS    NÍVEL"
        texto_cabecalho = fonte_pixel.render(cabecalho, True, AMARELO)
        cabecalho_rect = texto_cabecalho.get_rect(center=(LARGURA//2, 140))
        tela.blit(texto_cabecalho, cabecalho_rect)
        
        # Linha separadora
        pygame.draw.line(tela, AMARELO, (cabecalho_rect.left, 155), (cabecalho_rect.right, 155), 2)
        
        # Exibir ranking
        if self.ranking:
            for i, record in enumerate(self.ranking[:10]):  # Top 10
                posicao = i + 1
                nome = record['nome'][:15]  # Limitar tamanho do nome
                pontos = record['pontuacao']
                nivel = record['nivel']
                
                # Cor especial para o top 3
                if posicao == 1:
                    cor = DOURADO
                elif posicao == 2:
                    cor = (200, 200, 200)  # Prata
                elif posicao == 3:
                    cor = (205, 127, 50)   # Bronze
                else:
                    cor = BRANCO
                
                linha = f"{posicao:2d}    {nome:<15}    {pontos:6d}       {nivel:2d}"
                texto_linha = fonte_pixel.render(linha, True, cor)
                linha_rect = texto_linha.get_rect(center=(LARGURA//2, 180 + i * 25))
                tela.blit(texto_linha, linha_rect)
        else:
            # Nenhum ranking ainda
            texto_vazio = fonte_pixel.render("Nenhum recorde ainda!", True, BRANCO)
            vazio_rect = texto_vazio.get_rect(center=(LARGURA//2, 200))
            tela.blit(texto_vazio, vazio_rect)
        
        # Instrução para voltar
        instrucao = "ESC - Voltar ao menu"
        texto_instrucao = fonte_pixel.render(instrucao, True, AMARELO)
        instrucao_rect = texto_instrucao.get_rect(center=(LARGURA//2, ALTURA - 50))
        tela.blit(texto_instrucao, instrucao_rect)
    
    def desenhar_selecionar_nivel(self):
        """Desenha tela de seleção de nível"""
        self.desenhar_menu()  # Por enquanto, mostrar menu
    
    def desenhar_jogo(self):
        """Desenha o jogo em andamento"""
        # Desenhar labirinto
        self.desenhar_labirinto()
        
        # Desenhar elementos do jogo
        if hasattr(self, 'queijos'):
            for queijo in self.queijos:
                queijo.desenhar()
        
        if hasattr(self, 'ratoeiras'):
            for ratoeira in self.ratoeiras:
                ratoeira.desenhar()
        
        if hasattr(self, 'coracoes'):
            for coracao in self.coracoes:
                coracao.desenhar()
        
        if hasattr(self, 'coracoes_dourados'):
            for coracao in self.coracoes_dourados:
                coracao.desenhar()
        
        if hasattr(self, 'chocolates'):
            for chocolate in self.chocolates:
                chocolate.desenhar()
        
        if hasattr(self, 'gatos'):
            for gato in self.gatos:
                gato.desenhar()
        
        if hasattr(self, 'cobras'):
            for cobra in self.cobras:
                cobra.desenhar(tela)
        
        if hasattr(self, 'bolas_pelo'):
            for bola in self.bolas_pelo:
                bola.desenhar()
        
        if hasattr(self, 'rato'):
            self.rato.desenhar(self.rato_invencivel, self.chocolate_ativo)
        
        # Desenhar interface
        self.desenhar_interface()
    
    def desenhar_labirinto(self):
        """Desenha o labirinto em estilo pixel art melhorado"""
        if not hasattr(self, 'labirinto') or not self.labirinto:
            return
            
        for linha in range(len(self.labirinto)):
            for coluna in range(len(self.labirinto[0])):
                x = coluna * TAMANHO_BLOCO + MARGEM_X
                y = linha * TAMANHO_BLOCO + MARGEM_Y
                
                if self.labirinto[linha][coluna] == 1:  # Parede - estilo pixel art melhorado
                    self.desenhar_bloco_parede_pixel_art(x, y, linha, coluna)
                    
                elif self.labirinto[linha][coluna] == 0:  # Caminho - pixel art bege
                    self.desenhar_bloco_caminho_pixel_art(x, y, linha, coluna)
                    
                elif self.labirinto[linha][coluna] == 4:  # Ratoeira - desenhar fundo de caminho primeiro
                    self.desenhar_bloco_caminho_pixel_art(x, y, linha, coluna)
                    
                elif self.labirinto[linha][coluna] == 3:  # Saída - usar portão pixel art
                    desenhar_portao(x, y, self.saida_habilitada)
    
    def desenhar_bloco_parede_pixel_art(self, x, y, linha, coluna):
        """Desenha um bloco de parede com detalhes pixel art elaborados"""
        import random
        
        # Usar posição para seed consistente
        random.seed(linha * 100 + coluna)
        
        # Escolher estilo de parede baseado na posição
        estilo = (linha + coluna) % 4
        
        if estilo == 0:
            self.desenhar_parede_pedra_rustica(x, y, linha, coluna)
        elif estilo == 1:
            self.desenhar_parede_tijolos_medievais(x, y, linha, coluna)
        elif estilo == 2:
            self.desenhar_parede_musgo_antigas(x, y, linha, coluna)
        else:
            self.desenhar_parede_rochas_naturais(x, y, linha, coluna)
        
        # Contorno preto pixel art sempre
        pygame.draw.rect(tela, COR_PAREDE_CONTORNO, (x, y, TAMANHO_BLOCO, TAMANHO_BLOCO), 1)
    
    def desenhar_parede_pedra_rustica(self, x, y, linha, coluna):
        """Desenha parede de pedra rústica"""
        # Base da parede
        pygame.draw.rect(tela, COR_PAREDE_PRINCIPAL, (x, y, TAMANHO_BLOCO, TAMANHO_BLOCO))
        
        # Pedras grandes irregulares
        for i in range(3):
            for j in range(3):
                pedra_x = x + j * (TAMANHO_BLOCO // 3)
                pedra_y = y + i * (TAMANHO_BLOCO // 3)
                pedra_w = TAMANHO_BLOCO // 3
                pedra_h = TAMANHO_BLOCO // 3
                
                # Variação na cor da pedra
                variacao = random.randint(-20, 20)
                cor_pedra = validar_cor((
                    COR_PAREDE_PRINCIPAL[0] + variacao,
                    COR_PAREDE_PRINCIPAL[1] + variacao,
                    COR_PAREDE_PRINCIPAL[2] + variacao
                ))
                
                pygame.draw.rect(tela, cor_pedra, (pedra_x, pedra_y, pedra_w, pedra_h))
                
                # Highlight na pedra
                pygame.draw.line(tela, COR_PAREDE_CLARA, 
                               (pedra_x, pedra_y), (pedra_x + pedra_w - 1, pedra_y), 1)
                pygame.draw.line(tela, COR_PAREDE_CLARA, 
                               (pedra_x, pedra_y), (pedra_x, pedra_y + pedra_h - 1), 1)
                
                # Sombra na pedra
                pygame.draw.line(tela, COR_PAREDE_ESCURA, 
                               (pedra_x + 1, pedra_y + pedra_h - 1), 
                               (pedra_x + pedra_w - 1, pedra_y + pedra_h - 1), 1)
                pygame.draw.line(tela, COR_PAREDE_ESCURA, 
                               (pedra_x + pedra_w - 1, pedra_y + 1), 
                               (pedra_x + pedra_w - 1, pedra_y + pedra_h - 1), 1)
        
        # Rachaduras aleatórias
        if random.random() > 0.7:  # 30% chance de rachadura
            rachadura_x = x + random.randint(2, TAMANHO_BLOCO - 3)
            pygame.draw.line(tela, COR_PAREDE_ESCURA, 
                           (rachadura_x, y + 2), (rachadura_x, y + TAMANHO_BLOCO - 3), 1)
    
    def desenhar_parede_tijolos_medievais(self, x, y, linha, coluna):
        """Desenha parede de tijolos medievais"""
        pygame.draw.rect(tela, COR_PAREDE_PRINCIPAL, (x, y, TAMANHO_BLOCO, TAMANHO_BLOCO))
        
        tijolo_altura = TAMANHO_BLOCO // 4
        tijolo_largura = TAMANHO_BLOCO // 2
        
        # Padrão alternado de tijolos
        offset = (linha % 2) * (tijolo_largura // 2)
        
        for ty in range(0, TAMANHO_BLOCO, tijolo_altura):
            for tx in range(-offset, TAMANHO_BLOCO, tijolo_largura):
                tijolo_x = x + tx
                tijolo_y = y + ty
                
                if tijolo_x >= x and tijolo_x + tijolo_largura <= x + TAMANHO_BLOCO:
                    # Variação sutil na cor do tijolo
                    variacao = random.randint(-10, 10)
                    cor_tijolo = validar_cor((
                        COR_PAREDE_PRINCIPAL[0] + variacao,
                        COR_PAREDE_PRINCIPAL[1] + variacao,
                        COR_PAREDE_PRINCIPAL[2] + variacao
                    ))
                    
                    pygame.draw.rect(tela, cor_tijolo, 
                                   (tijolo_x, tijolo_y, tijolo_largura - 1, tijolo_altura - 1))
                    
                    # Bordas do tijolo
                    pygame.draw.line(tela, COR_PAREDE_CLARA, 
                                   (tijolo_x, tijolo_y), 
                                   (tijolo_x + tijolo_largura - 2, tijolo_y), 1)
                    pygame.draw.line(tela, COR_PAREDE_CLARA, 
                                   (tijolo_x, tijolo_y), 
                                   (tijolo_x, tijolo_y + tijolo_altura - 2), 1)
                    
                    pygame.draw.line(tela, COR_PAREDE_ESCURA, 
                                   (tijolo_x + 1, tijolo_y + tijolo_altura - 1), 
                                   (tijolo_x + tijolo_largura - 1, tijolo_y + tijolo_altura - 1), 1)
                    pygame.draw.line(tela, COR_PAREDE_ESCURA, 
                                   (tijolo_x + tijolo_largura - 1, tijolo_y + 1), 
                                   (tijolo_x + tijolo_largura - 1, tijolo_y + tijolo_altura - 1), 1)
    
    def desenhar_parede_musgo_antigas(self, x, y, linha, coluna):
        """Desenha parede antiga com musgo"""
        pygame.draw.rect(tela, COR_PAREDE_PRINCIPAL, (x, y, TAMANHO_BLOCO, TAMANHO_BLOCO))
        
        # Pedras base
        for i in range(2):
            for j in range(2):
                pedra_x = x + j * (TAMANHO_BLOCO // 2)
                pedra_y = y + i * (TAMANHO_BLOCO // 2)
                pedra_w = TAMANHO_BLOCO // 2
                pedra_h = TAMANHO_BLOCO // 2
                
                pygame.draw.rect(tela, COR_PAREDE_PRINCIPAL, (pedra_x, pedra_y, pedra_w, pedra_h))
                
                # Musgo (manchas verdes)
                if random.random() > 0.6:  # 40% chance de musgo
                    musgo_cor = validar_cor((34, 80, 34))  # Verde musgo
                    for _ in range(random.randint(2, 5)):
                        musgo_x = pedra_x + random.randint(1, pedra_w - 3)
                        musgo_y = pedra_y + random.randint(1, pedra_h - 3)
                        pygame.draw.rect(tela, musgo_cor, (musgo_x, musgo_y, 2, 2))
                
                # Bordas da pedra
                pygame.draw.line(tela, COR_PAREDE_CLARA, 
                               (pedra_x, pedra_y), (pedra_x + pedra_w - 1, pedra_y), 1)
                pygame.draw.line(tela, COR_PAREDE_CLARA, 
                               (pedra_x, pedra_y), (pedra_x, pedra_y + pedra_h - 1), 1)
                pygame.draw.line(tela, COR_PAREDE_ESCURA, 
                               (pedra_x, pedra_y + pedra_h - 1), 
                               (pedra_x + pedra_w - 1, pedra_y + pedra_h - 1), 1)
                pygame.draw.line(tela, COR_PAREDE_ESCURA, 
                               (pedra_x + pedra_w - 1, pedra_y), 
                               (pedra_x + pedra_w - 1, pedra_y + pedra_h - 1), 1)
    
    def desenhar_parede_rochas_naturais(self, x, y, linha, coluna):
        """Desenha parede de rochas naturais"""
        pygame.draw.rect(tela, COR_PAREDE_PRINCIPAL, (x, y, TAMANHO_BLOCO, TAMANHO_BLOCO))
        
        # Rochas irregulares
        num_rochas = random.randint(4, 8)
        for _ in range(num_rochas):
            rocha_x = x + random.randint(1, TAMANHO_BLOCO - 6)
            rocha_y = y + random.randint(1, TAMANHO_BLOCO - 6)
            rocha_w = random.randint(3, 8)
            rocha_h = random.randint(3, 8)
            
            # Garantir que não saia dos limites
            if rocha_x + rocha_w > x + TAMANHO_BLOCO:
                rocha_w = x + TAMANHO_BLOCO - rocha_x
            if rocha_y + rocha_h > y + TAMANHO_BLOCO:
                rocha_h = y + TAMANHO_BLOCO - rocha_y
            
            # Cor da rocha com variação
            variacao = random.randint(-15, 15)
            cor_rocha = validar_cor((
                COR_PAREDE_PRINCIPAL[0] + variacao,
                COR_PAREDE_PRINCIPAL[1] + variacao,
                COR_PAREDE_PRINCIPAL[2] + variacao
            ))
            
            pygame.draw.rect(tela, cor_rocha, (rocha_x, rocha_y, rocha_w, rocha_h))
            
            # Pequenos detalhes nas rochas
            if rocha_w > 4 and rocha_h > 4:
                pygame.draw.line(tela, COR_PAREDE_CLARA, 
                               (rocha_x, rocha_y), (rocha_x + rocha_w - 1, rocha_y), 1)
                pygame.draw.line(tela, COR_PAREDE_ESCURA, 
                               (rocha_x, rocha_y + rocha_h - 1), 
                               (rocha_x + rocha_w - 1, rocha_y + rocha_h - 1), 1)
        
        # Bordas externas
        pygame.draw.line(tela, COR_PAREDE_CLARA, (x, y), (x + TAMANHO_BLOCO - 1, y), 2)
        pygame.draw.line(tela, COR_PAREDE_CLARA, (x, y), (x, y + TAMANHO_BLOCO - 1), 2)
        pygame.draw.line(tela, COR_PAREDE_ESCURA, (x, y + TAMANHO_BLOCO - 1), (x + TAMANHO_BLOCO - 1, y + TAMANHO_BLOCO - 1), 2)
        pygame.draw.line(tela, COR_PAREDE_ESCURA, (x + TAMANHO_BLOCO - 1, y), (x + TAMANHO_BLOCO - 1, y + TAMANHO_BLOCO - 1), 2)
    
    def desenhar_bloco_caminho_pixel_art(self, x, y, linha, coluna):
        """Desenha um bloco de caminho com detalhes pixel art em bege/areia"""
        import random
        
        # Usar posição para seed consistente
        random.seed(linha * 50 + coluna)
        
        # Escolher estilo de caminho baseado na posição
        estilo = (linha + coluna) % 3
        
        if estilo == 0:
            self.desenhar_caminho_areia_lisa(x, y, linha, coluna)
        elif estilo == 1:
            self.desenhar_caminho_pedras_pequenas(x, y, linha, coluna)
        else:
            self.desenhar_caminho_terra_batida(x, y, linha, coluna)
    
    def desenhar_caminho_areia_lisa(self, x, y, linha, coluna):
        """Desenha caminho de areia lisa"""
        # Base do caminho
        pygame.draw.rect(tela, COR_CAMINHO, (x, y, TAMANHO_BLOCO, TAMANHO_BLOCO))
        
        # Textura sutil de areia
        for i in range(8):
            for j in range(8):
                pixel_x = x + j * (TAMANHO_BLOCO // 8)
                pixel_y = y + i * (TAMANHO_BLOCO // 8)
                
                # Variação muito sutil na cor
                if random.random() > 0.8:  # 20% chance de variação
                    variacao = random.randint(-8, 8)
                    cor_pixel = validar_cor((
                        COR_CAMINHO[0] + variacao,
                        COR_CAMINHO[1] + variacao,
                        COR_CAMINHO[2] + variacao
                    ))
                    pygame.draw.rect(tela, cor_pixel, (pixel_x, pixel_y, 4, 4))
        
        # Bordas sutis do bloco
        pygame.draw.line(tela, COR_CAMINHO_CLARO, (x, y), (x + TAMANHO_BLOCO - 1, y), 1)
        pygame.draw.line(tela, COR_CAMINHO_CLARO, (x, y), (x, y + TAMANHO_BLOCO - 1), 1)
        pygame.draw.line(tela, COR_CAMINHO_ESCURO, (x, y + TAMANHO_BLOCO - 1), (x + TAMANHO_BLOCO - 1, y + TAMANHO_BLOCO - 1), 1)
        pygame.draw.line(tela, COR_CAMINHO_ESCURO, (x + TAMANHO_BLOCO - 1, y), (x + TAMANHO_BLOCO - 1, y + TAMANHO_BLOCO - 1), 1)
    
    def desenhar_caminho_pedras_pequenas(self, x, y, linha, coluna):
        """Desenha caminho com pedrinhas espalhadas"""
        # Base do caminho
        pygame.draw.rect(tela, COR_CAMINHO, (x, y, TAMANHO_BLOCO, TAMANHO_BLOCO))
        
        # Pedrinhas pequenas espalhadas
        num_pedras = random.randint(3, 7)
        for _ in range(num_pedras):
            pedra_x = x + random.randint(2, TAMANHO_BLOCO - 4)
            pedra_y = y + random.randint(2, TAMANHO_BLOCO - 4)
            pedra_tamanho = random.randint(2, 4)
            
            # Cor da pedrinha (mais escura que o caminho)
            cor_pedra = validar_cor((
                COR_CAMINHO[0] - random.randint(15, 25),
                COR_CAMINHO[1] - random.randint(15, 25),
                COR_CAMINHO[2] - random.randint(15, 25)
            ))
            
            pygame.draw.rect(tela, cor_pedra, (pedra_x, pedra_y, pedra_tamanho, pedra_tamanho))
            
            # Highlight na pedrinha
            if pedra_tamanho > 2:
                pygame.draw.line(tela, COR_CAMINHO_CLARO, 
                               (pedra_x, pedra_y), (pedra_x + pedra_tamanho - 1, pedra_y), 1)
        
        # Bordas do bloco
        pygame.draw.line(tela, COR_CAMINHO_CLARO, (x, y), (x + TAMANHO_BLOCO - 1, y), 1)
        pygame.draw.line(tela, COR_CAMINHO_CLARO, (x, y), (x, y + TAMANHO_BLOCO - 1), 1)
        pygame.draw.line(tela, COR_CAMINHO_ESCURO, (x, y + TAMANHO_BLOCO - 1), (x + TAMANHO_BLOCO - 1, y + TAMANHO_BLOCO - 1), 1)
        pygame.draw.line(tela, COR_CAMINHO_ESCURO, (x + TAMANHO_BLOCO - 1, y), (x + TAMANHO_BLOCO - 1, y + TAMANHO_BLOCO - 1), 1)
    
    def desenhar_caminho_terra_batida(self, x, y, linha, coluna):
        """Desenha caminho de terra batida com marcas"""
        # Base do caminho
        pygame.draw.rect(tela, COR_CAMINHO, (x, y, TAMANHO_BLOCO, TAMANHO_BLOCO))
        
        # Marcas horizontais de terra batida
        for i in range(3):
            marca_y = y + (i + 1) * (TAMANHO_BLOCO // 4)
            marca_x_inicio = x + random.randint(1, 3)
            marca_x_fim = x + TAMANHO_BLOCO - random.randint(1, 3)
            
            # Cor da marca (ligeiramente mais escura)
            cor_marca = validar_cor((
                COR_CAMINHO[0] - 10,
                COR_CAMINHO[1] - 10,
                COR_CAMINHO[2] - 10
            ))
            
            pygame.draw.line(tela, cor_marca, (marca_x_inicio, marca_y), (marca_x_fim, marca_y), 1)
        
        # Algumas irregularidades na superfície
        if random.random() > 0.6:  # 40% chance
            irreg_x = x + random.randint(2, TAMANHO_BLOCO - 4)
            irreg_y = y + random.randint(2, TAMANHO_BLOCO - 4)
            irreg_w = random.randint(3, 6)
            irreg_h = random.randint(2, 4)
            
            cor_irreg = validar_cor((
                COR_CAMINHO[0] - 5,
                COR_CAMINHO[1] - 5,
                COR_CAMINHO[2] - 5
            ))
            
            pygame.draw.rect(tela, cor_irreg, (irreg_x, irreg_y, irreg_w, irreg_h))
        
        # Bordas do bloco
        pygame.draw.line(tela, COR_CAMINHO_CLARO, (x, y), (x + TAMANHO_BLOCO - 1, y), 1)
        pygame.draw.line(tela, COR_CAMINHO_CLARO, (x, y), (x, y + TAMANHO_BLOCO - 1), 1)
        pygame.draw.line(tela, COR_CAMINHO_ESCURO, (x, y + TAMANHO_BLOCO - 1), (x + TAMANHO_BLOCO - 1, y + TAMANHO_BLOCO - 1), 1)
        pygame.draw.line(tela, COR_CAMINHO_ESCURO, (x + TAMANHO_BLOCO - 1, y), (x + TAMANHO_BLOCO - 1, y + TAMANHO_BLOCO - 1), 1)

    def desenhar_interface(self):
        """Desenha a interface do jogo sem fundo - usando o próprio fundo do jogo"""
        # Não desenhar fundo do placar - usar o fundo do jogo
        
        # Usar fonte menor para o painel
        font_placar = fonte_placar  # Usar fonte do placar (36px) em vez da fonte título
        
        # Desenhar ícones e informações
        y_pos = 15  # Posição ajustada para ícones ainda maiores
        x_pos = 20
        
        # 1. Queijos coletados (ícone queijo.png + quantidade) - PRIMEIRO
        if hasattr(self, 'img_queijo') and self.img_queijo:
            queijo_icon = pygame.transform.smoothscale(self.img_queijo, (TAMANHO_ICONE_PLACAR, TAMANHO_ICONE_PLACAR))
            tela.blit(queijo_icon, (x_pos, y_pos))
            x_pos += TAMANHO_ICONE_PLACAR + 15
        
        # Mostrar apenas a quantidade de queijos coletados
        desenhar_texto_com_contorno(tela, font_placar, f"x{self.queijos_coletados_para_saida}", BRANCO, PRETO, x_pos, y_pos + 10)
        x_pos += 100
        
        # 2. Vidas (ícone vida.png + quantidade) - SEGUNDO
        if hasattr(self, 'img_vida') and self.img_vida:
            vida_icon = pygame.transform.smoothscale(self.img_vida, (TAMANHO_ICONE_PLACAR, TAMANHO_ICONE_PLACAR))
            tela.blit(vida_icon, (x_pos, y_pos))
            x_pos += TAMANHO_ICONE_PLACAR + 15
        
        desenhar_texto_com_contorno(tela, font_placar, f"x{self.vidas}", BRANCO, PRETO, x_pos, y_pos + 10)
        x_pos += 100
        
        # 3. Tempo restante (ícone tempo.png + tempo) - TERCEIRO
        if hasattr(self, 'tempo_restante') and hasattr(self, 'img_tempo') and self.img_tempo:
            tempo_icon = pygame.transform.smoothscale(self.img_tempo, (TAMANHO_ICONE_PLACAR, TAMANHO_ICONE_PLACAR))
            tela.blit(tempo_icon, (x_pos, y_pos))
            x_pos += TAMANHO_ICONE_PLACAR + 15
            
            tempo_restante_int = int(max(0, self.tempo_restante))
            cor_tempo = VERMELHO if tempo_restante_int <= 10 else BRANCO
            desenhar_texto_com_contorno(tela, font_placar, f"{tempo_restante_int}s", cor_tempo, PRETO, x_pos, y_pos + 10)
        
        # 4. Nível (somente número) - CANTO DIREITO
        if hasattr(self, 'img_nivel') and self.img_nivel:
            # Calcular posição do canto direito
            texto_teste = font_placar.render(f"{self.nivel_atual + 1}", True, BRANCO)
            largura_texto = texto_teste.get_width()
            x_nivel = LARGURA - largura_texto - TAMANHO_ICONE_PLACAR - 30  # Margem do canto direito
            
            nivel_icon = pygame.transform.smoothscale(self.img_nivel, (TAMANHO_ICONE_PLACAR, TAMANHO_ICONE_PLACAR))
            tela.blit(nivel_icon, (x_nivel, y_pos))
            desenhar_texto_com_contorno(tela, font_placar, f"{self.nivel_atual + 1}", BRANCO, PRETO, x_nivel + TAMANHO_ICONE_PLACAR + 15, y_pos + 10)
    
    def desenhar_nivel_completo(self):
        """Desenha tela de nível completo"""
        overlay = pygame.Surface((LARGURA, ALTURA))
        overlay.set_alpha(150)
        overlay.fill(VERDE_CLARO)
        tela.blit(overlay, (0, 0))
        
        titulo = fonte_titulo.render("NÍVEL COMPLETO!", True, PRETO)
        titulo_rect = titulo.get_rect(center=(LARGURA//2, ALTURA//2))
        tela.blit(titulo, titulo_rect)
        
        instrucao = fonte_pixel.render("SPACE - Próximo Nível", True, PRETO)
        instrucao_rect = instrucao.get_rect(center=(LARGURA//2, ALTURA//2 + 50))
        tela.blit(instrucao, instrucao_rect)
    
    def desenhar_game_over(self):
        """Desenha tela de game over"""
        overlay = pygame.Surface((LARGURA, ALTURA))
        overlay.set_alpha(180)
        overlay.fill(PRETO)
        tela.blit(overlay, (0, 0))
        
        titulo = fonte_titulo.render("GAME OVER", True, VERMELHO)
        titulo_rect = titulo.get_rect(center=(LARGURA//2, ALTURA//2))
        tela.blit(titulo, titulo_rect)
        
        instrucao = fonte_pixel.render("R - Tentar Novamente", True, BRANCO)
        instrucao_rect = instrucao.get_rect(center=(LARGURA//2, ALTURA//2 + 50))
        tela.blit(instrucao, instrucao_rect)
    
    def desenhar_vitoria(self):
        """Desenha tela de vitória"""
        overlay = pygame.Surface((LARGURA, ALTURA))
        overlay.set_alpha(100)
        overlay.fill(DOURADO)
        tela.blit(overlay, (0, 0))
        
        titulo = fonte_titulo.render("PARABÉNS!", True, PRETO)
        titulo_rect = titulo.get_rect(center=(LARGURA//2, ALTURA//2))
        tela.blit(titulo, titulo_rect)
    
    def desenhar_sem_vidas(self):
        """Desenha tela de sem vidas"""
        overlay = pygame.Surface((LARGURA, ALTURA))
        overlay.set_alpha(180)
        overlay.fill(PRETO)
        tela.blit(overlay, (0, 0))
        
        # Título principal
        titulo = fonte_titulo.render("SEM VIDAS!", True, VERMELHO)
        titulo_rect = titulo.get_rect(center=(LARGURA//2, ALTURA//2 - 80))
        tela.blit(titulo, titulo_rect)
        
        # Subtítulo informativo
        nivel_texto = f"Você chegou até o nível {self.nivel_atual + 1}"
        pontos_texto = f"Pontos totais: {self.pontos_totais}"
        
        nivel_surface = fonte_pixel.render(nivel_texto, True, BRANCO)
        nivel_rect = nivel_surface.get_rect(center=(LARGURA//2, ALTURA//2 - 20))
        tela.blit(nivel_surface, nivel_rect)
        
        pontos_surface = fonte_pixel.render(pontos_texto, True, AMARELO)
        pontos_rect = pontos_surface.get_rect(center=(LARGURA//2, ALTURA//2 + 10))
        tela.blit(pontos_surface, pontos_rect)
        
        # Instruções
        instrucoes = [
            "",
            "R - Recomeçar do Nível 1",
            "M - Voltar ao Menu",
            "ESC - Sair do Jogo"
        ]
        
        for i, instrucao in enumerate(instrucoes):
            if instrucao:
                cor = VERDE_CLARO if "Recomeçar" in instrucao else BRANCO
                texto = fonte_pixel.render(instrucao, True, cor)
                texto_rect = texto.get_rect(center=(LARGURA//2, ALTURA//2 + 50 + i * 30))
                tela.blit(texto, texto_rect)

class GatoPatrulheiro:
    """Gato que patrulha os caminhos e solta bolas de pelo"""
    
    def __init__(self, linha, coluna, nivel):
        self.linha = linha
        self.coluna = coluna
        self.x, self.y = self.converter_para_pixel(linha, coluna)
        
        # Velocidade progressiva baseada no nível
        self.velocidade = VELOCIDADE_GATO_BASE + (nivel * VELOCIDADE_GATO_INCREMENTO)
        self.direcao = random.choice(['cima', 'baixo', 'esquerda', 'direita'])
        self.ultimo_movimento = time.time()
        self.delay_movimento = max(0.1, 0.4 - (nivel * 0.02))  # Movimento mais rápido conforme nível
        
        # Sistema de bolas de pelo com progressão
        self.ultima_bola = time.time()
        self.tempo_recuperacao = max(3, TEMPO_RECUPERACAO_GATO_BASE - (nivel * TEMPO_RECUPERACAO_GATO_DECREMENTO))
        self.nivel = nivel
        
        # Movimento suave
        self.target_x = self.x
        self.target_y = self.y
        self.movimento_suave = True
        
        # Sistema de perseguição do rato
        self.modo_perseguicao = False
        self.ultima_posicao_rato = None
        self.contador_perseguicao = 0
        self.max_perseguicao = 8  # Máximo de movimentos em modo perseguição
        self.distancia_deteccao = 8  # Distância para detectar o rato (aumentada de 6 para 8)
        
        # Variáveis de animação
        self.frame_atual = 0
        self.tempo_ultimo_frame = time.time()
        self.delay_frame = 0.15  # Animação mais rápida
    
    def converter_para_pixel(self, linha, coluna):
        y = linha * TAMANHO_BLOCO + MARGEM_Y
        x = coluna * TAMANHO_BLOCO + MARGEM_X
        return x, y
    
    def pode_mover(self, nova_x, nova_y, labirinto):
        """Verifica se o gato pode se mover para a posição"""
        centro_x = nova_x + TAMANHO_BLOCO // 2
        centro_y = nova_y + TAMANHO_BLOCO // 2
        
        grade_y = int((centro_y - MARGEM_Y) // TAMANHO_BLOCO)
        grade_x = int((centro_x - MARGEM_X) // TAMANHO_BLOCO)
        
        # Verificar limites
        if (grade_y < 0 or grade_y >= len(labirinto) or 
            grade_x < 0 or grade_x >= len(labirinto[0])):
            return False
        
        # Verificar se não é parede
        return labirinto[grade_y][grade_x] != 1
    
    def atualizar(self, labirinto, lista_bolas, rato=None):
        """Atualiza a posição do gato e gerencia bolas de pelo"""
        agora = time.time()
        
        # Verificar se pode capturar o rato
        if rato and self.pode_capturar_rato(rato):
            return "capturou_rato"  # Retorna sinal para o jogo principal
        
        # Detectar rato próximo para modo perseguição
        if rato:
            self.detectar_rato(rato)
        
        # Movimento suave do gato
        if agora - self.ultimo_movimento > self.delay_movimento:
            self.mover(labirinto, rato)
            self.ultimo_movimento = agora
        
        # Movimento suave interpolado
        if self.movimento_suave:
            # Interpolar suavemente para a posição alvo
            lerp_speed = 0.25  # Velocidade de interpolação um pouco mais rápida
            self.x += (self.target_x - self.x) * lerp_speed
            self.y += (self.target_y - self.y) * lerp_speed
            
            # Se chegou perto o suficiente, snapa para a posição
            if abs(self.x - self.target_x) < 1 and abs(self.y - self.target_y) < 1:
                self.x = self.target_x
                self.y = self.target_y
        
        # Soltar bola de pelo
        if agora - self.ultima_bola > self.tempo_recuperacao:
            self.soltar_bola_pelo(lista_bolas)
        
        # Atualizar animação
        if agora - self.tempo_ultimo_frame > self.delay_frame:
            self.frame_atual = (self.frame_atual + 1) % 4
            self.tempo_ultimo_frame = agora
        
        return None  # Nenhum evento especial
    
    def mover(self, labirinto, rato=None):
        """Move o gato seguindo um padrão de patrulhamento ou perseguindo o rato"""
        # Calcular nova posição na grade
        nova_linha, nova_coluna = self.linha, self.coluna
        
        # Decidir direção baseada no modo
        if self.modo_perseguicao and rato:
            # Modo perseguição: tentar se aproximar do rato
            direcao = self.calcular_direcao_para_rato(rato)
            self.contador_perseguicao += 1
            
            # Sair do modo perseguição após um tempo
            if self.contador_perseguicao >= self.max_perseguicao:
                self.modo_perseguicao = False
                self.contador_perseguicao = 0
                print(f"🐱 Gato desistiu da perseguição")
        else:
            # Modo patrulha normal
            direcao = self.direcao
        
        # Aplicar movimento baseado na direção
        if direcao == 'cima':
            nova_linha = self.linha - 1
        elif direcao == 'baixo':
            nova_linha = self.linha + 1
        elif direcao == 'esquerda':
            nova_coluna = self.coluna - 1
        elif direcao == 'direita':
            nova_coluna = self.coluna + 1
        
        # Verificar se pode mover na grade
        if self.pode_mover_grade(nova_linha, nova_coluna, labirinto):
            self.linha = nova_linha
            self.coluna = nova_coluna
            # Definir nova posição alvo para movimento suave
            self.target_x, self.target_y = self.converter_para_pixel(self.linha, self.coluna)
            
            # Atualizar direção apenas se não estiver perseguindo
            if not self.modo_perseguicao:
                self.direcao = direcao
        else:
            # Mudar direção se não pode mover
            if self.modo_perseguicao:
                # Se estava perseguindo e bateu em parede, voltar ao modo patrulha
                self.modo_perseguicao = False
                self.contador_perseguicao = 0
            self.mudar_direcao()
    
    def pode_mover_grade(self, linha, coluna, labirinto):
        """Verifica se o gato pode se mover para uma posição na grade"""
        if (linha < 0 or linha >= len(labirinto) or 
            coluna < 0 or coluna >= len(labirinto[0])):
            return False
        
        eh_parede = labirinto[linha][coluna] == 1
        if eh_parede:
            return False
        
        return True
    
    def mudar_direcao(self):
        """Muda a direção do gato quando encontra obstáculo"""
        direcoes = ['cima', 'baixo', 'esquerda', 'direita']
        direcoes.remove(self.direcao)  # Remove direção atual
        self.direcao = random.choice(direcoes)
    
    def detectar_rato(self, rato):
        """Detecta se o rato está próximo e ativa modo perseguição"""
        distancia = self.calcular_distancia_manhattan(rato)
        
        if distancia <= self.distancia_deteccao and not self.modo_perseguicao:
            self.modo_perseguicao = True
            self.contador_perseguicao = 0
            self.ultima_posicao_rato = (rato.linha, rato.coluna)
            print(f"🐱 Gato detectou rato! Iniciando perseguição (distância: {distancia})")
    
    def calcular_distancia_manhattan(self, rato):
        """Calcula distância Manhattan entre gato e rato"""
        return abs(self.linha - rato.linha) + abs(self.coluna - rato.coluna)
    
    def calcular_direcao_para_rato(self, rato):
        """Calcula a melhor direção para se aproximar do rato"""
        diff_linha = rato.linha - self.linha
        diff_coluna = rato.coluna - self.coluna
        
        # Priorizar movimento na direção de maior diferença
        if abs(diff_linha) > abs(diff_coluna):
            if diff_linha > 0:
                return 'baixo'
            else:
                return 'cima'
        else:
            if diff_coluna > 0:
                return 'direita'
            else:
                return 'esquerda'
    
    def pode_capturar_rato(self, rato):
        """Verifica se o gato está na mesma posição que o rato"""
        return (abs(self.linha - rato.linha) <= 0 and 
                abs(self.coluna - rato.coluna) <= 0)
    
    def soltar_bola_pelo(self, lista_bolas):
        """Solta uma ou mais bolas de pelo com velocidade progressiva"""
        # Calcular velocidade baseada no nível
        velocidade_bola = VELOCIDADE_BOLA_BASE + (self.nivel * VELOCIDADE_BOLA_INCREMENTO)
        
        # Chance de bolas extras baseada no nível
        num_bolas = 1
        if self.nivel > 5 and random.random() < (self.nivel * BOLAS_EXTRAS_POR_NIVEL * 0.1):
            num_bolas = 2
        if self.nivel > 10 and random.random() < (self.nivel * BOLAS_EXTRAS_POR_NIVEL * 0.05):
            num_bolas = 3
        
        # Soltar bolas
        for i in range(num_bolas):
            # Direções possíveis para a bola
            direcoes = ['cima', 'baixo', 'esquerda', 'direita']
            if num_bolas > 1:
                # Para múltiplas bolas, usar direções diferentes
                direcao_bola = direcoes[i % len(direcoes)]
            else:
                # Para bola única, usar direção aleatória
                direcao_bola = random.choice(direcoes)
            
            bola = BolaPelo(self.linha, self.coluna, direcao_bola, velocidade_bola)
            lista_bolas.append(bola)
        
        # Tocar som da bola de pelo
        tocar_som('bolapelo')
        
        self.ultima_bola = time.time()
        print(f"🐱 Gato nível {self.nivel} soltou {num_bolas} bola(s) com velocidade {velocidade_bola:.1f}!")
    
    def desenhar(self):
        """Desenha o gato na tela"""
        if 'gato' in imagens and imagens['gato']:
            # Usar imagem do gato se disponível
            imagem_gato = imagens['gato']
            
            # Animação simples: alternar entre imagem normal e ligeiramente rotacionada
            if self.frame_atual >= 2:
                imagem_gato = pygame.transform.rotate(imagem_gato, 2)
            
            # Centralizar na posição
            rect = imagem_gato.get_rect()
            rect.center = (self.x + TAMANHO_BLOCO // 2, self.y + TAMANHO_BLOCO // 2)
            tela.blit(imagem_gato, rect)
        else:
            # Fallback: desenhar gato em pixel art
            self.desenhar_gato_pixel_art()
    
    def desenhar_gato_pixel_art(self):
        """Desenha um gato simples em pixel art"""
        centro_x = self.x + TAMANHO_BLOCO // 2
        centro_y = self.y + TAMANHO_BLOCO // 2
        
        # Corpo do gato (cinza)
        corpo_rect = pygame.Rect(centro_x - 8, centro_y - 6, 16, 12)
        pygame.draw.rect(tela, (100, 100, 100), corpo_rect)
        
        # Cabeça (cinza claro)
        cabeca_rect = pygame.Rect(centro_x - 6, centro_y - 10, 12, 8)
        pygame.draw.rect(tela, (120, 120, 120), cabeca_rect)
        
        # Orelhas (preto)
        pygame.draw.polygon(tela, (50, 50, 50), [
            (centro_x - 4, centro_y - 10),
            (centro_x - 2, centro_y - 14),
            (centro_x, centro_y - 10)
        ])
        pygame.draw.polygon(tela, (50, 50, 50), [
            (centro_x, centro_y - 10),
            (centro_x + 2, centro_y - 14),
            (centro_x + 4, centro_y - 10)
        ])
        
        # Olhos (amarelos)
        pygame.draw.circle(tela, (255, 255, 0), (centro_x - 2, centro_y - 6), 1)
        pygame.draw.circle(tela, (255, 255, 0), (centro_x + 2, centro_y - 6), 1)
        
        # Cauda (animada)
        if self.frame_atual % 2 == 0:
            pygame.draw.line(tela, (80, 80, 80), 
                           (centro_x + 6, centro_y), 
                           (centro_x + 10, centro_y - 4), 2)
        else:
            pygame.draw.line(tela, (80, 80, 80), 
                           (centro_x + 6, centro_y), 
                           (centro_x + 10, centro_y + 4), 2)

class BolaPelo:
    """Bola de pelo que o gato solta e se move pelo labirinto"""
    
    def __init__(self, linha, coluna, direcao, velocidade):
        self.linha = linha
        self.coluna = coluna
        self.x, self.y = self.converter_para_pixel(linha, coluna)
        self.direcao = direcao
        self.velocidade = velocidade
        self.tempo_criacao = time.time()
        self.duracao = DURACAO_BOLA_PELO
        
        # Movimento suave
        self.pos_x_float = float(self.x)
        self.pos_y_float = float(self.y)
        
        # Animação de rotação
        self.rotacao = 0
        self.velocidade_rotacao = 180  # graus por segundo
    
    def converter_para_pixel(self, linha, coluna):
        y = linha * TAMANHO_BLOCO + MARGEM_Y
        x = coluna * TAMANHO_BLOCO + MARGEM_X
        return x, y
    
    def pode_mover(self, nova_x, nova_y, labirinto):
        """Verifica se a bola pode se mover para a posição"""
        centro_x = nova_x + TAMANHO_BLOCO // 2
        centro_y = nova_y + TAMANHO_BLOCO // 2
        
        grade_y = int((centro_y - MARGEM_Y) // TAMANHO_BLOCO)
        grade_x = int((centro_x - MARGEM_X) // TAMANHO_BLOCO)
        
        # Verificar limites
        if (grade_y < 0 or grade_y >= len(labirinto) or 
            grade_x < 0 or grade_x >= len(labirinto[0])):
            return False
        
        # Verificar se não é parede
        return labirinto[grade_y][grade_x] != 1
    
    def atualizar(self, labirinto):
        """Atualiza a posição da bola de pelo com movimento mais linear"""
        # Calcular movimento
        if self.direcao == 'cima':
            nova_x = self.pos_x_float
            nova_y = self.pos_y_float - self.velocidade
        elif self.direcao == 'baixo':
            nova_x = self.pos_x_float
            nova_y = self.pos_y_float + self.velocidade
        elif self.direcao == 'esquerda':
            nova_x = self.pos_x_float - self.velocidade
            nova_y = self.pos_y_float
        elif self.direcao == 'direita':
            nova_x = self.pos_x_float + self.velocidade
            nova_y = self.pos_y_float
        
        # Verificar colisão
        if self.pode_mover(int(nova_x), int(nova_y), labirinto):
            self.pos_x_float = nova_x
            self.pos_y_float = nova_y
            self.x = int(nova_x)
            self.y = int(nova_y)
        else:
            # Em vez de ricochetear aleatoriamente, manter movimento linear
            # Tentar apenas a direção oposta ou parar
            if self.direcao == 'cima':
                self.direcao = 'baixo'
            elif self.direcao == 'baixo':
                self.direcao = 'cima'
            elif self.direcao == 'esquerda':
                self.direcao = 'direita'
            elif self.direcao == 'direita':
                self.direcao = 'esquerda'
        
        # Atualizar rotação
        dt = 1/FPS  # Delta time aproximado
        self.rotacao += self.velocidade_rotacao * dt
        if self.rotacao >= 360:
            self.rotacao -= 360
    
    def ricochetear(self):
        """Faz a bola ricochetear em direção aleatória"""
        direcoes = ['cima', 'baixo', 'esquerda', 'direita']
        # Remove a direção atual para evitar ficar travada
        if self.direcao in direcoes:
            direcoes.remove(self.direcao)
        self.direcao = random.choice(direcoes)
    
    def expirou(self):
        """Verifica se a bola expirou"""
        return time.time() - self.tempo_criacao > self.duracao
    
    def colidiu_com_rato(self, rato):
        """Verifica colisão com o rato"""
        dist_x = abs(self.x + TAMANHO_BLOCO // 2 - (rato.x + TAMANHO_BLOCO // 2))
        dist_y = abs(self.y + TAMANHO_BLOCO // 2 - (rato.y + TAMANHO_BLOCO // 2))
        
        # Distância de colisão (raios somados)
        raio_colisao = (TAMANHO_BOLA_PELO + TAMANHO_RATO) // 4
        
        return dist_x < raio_colisao and dist_y < raio_colisao
    
    def desenhar(self):
        """Desenha a bola de pelo na tela"""
        if 'bola_pelo' in imagens and imagens['bola_pelo']:
            # Usar imagem da bola rotacionada
            imagem_rotacionada = pygame.transform.rotate(imagens['bola_pelo'], self.rotacao)
            
            # Centralizar na posição
            rect = imagem_rotacionada.get_rect()
            rect.center = (self.x + TAMANHO_BLOCO // 2, self.y + TAMANHO_BLOCO // 2)
            tela.blit(imagem_rotacionada, rect)
        else:
            # Fallback: círculo simples
            centro_x = self.x + TAMANHO_BLOCO // 2
            centro_y = self.y + TAMANHO_BLOCO // 2
            pygame.draw.circle(tela, (101, 67, 33), (centro_x, centro_y), TAMANHO_BOLA_PELO // 2)

class TiroCobra:
    def __init__(self, x, y, direcao, velocidade):
        self.x_float = float(x)
        self.y_float = float(y)
        self.x = int(x)
        self.y = int(y)
        self.direcao = direcao
        self.velocidade = velocidade
        self.ativo = True
        
    def atualizar(self, labirinto):
        """Atualiza posição do tiro"""
        if not self.ativo:
            return
            
        # Calcular nova posição
        delta_x, delta_y = 0, 0
        if self.direcao == 'cima':
            delta_y = -self.velocidade
        elif self.direcao == 'baixo':
            delta_y = self.velocidade
        elif self.direcao == 'esquerda':
            delta_x = -self.velocidade
        elif self.direcao == 'direita':
            delta_x = self.velocidade
            
        self.x_float += delta_x
        self.y_float += delta_y
        self.x = int(self.x_float)
        self.y = int(self.y_float)
        
        # Verificar colisão com parede
        centro_x = self.x + TAMANHO_TIRO_COBRA // 2
        centro_y = self.y + TAMANHO_TIRO_COBRA // 2
        
        grade_x = int((centro_x - MARGEM_X) // TAMANHO_BLOCO)
        grade_y = int((centro_y - MARGEM_Y) // TAMANHO_BLOCO)
        
        # Desativar se sair dos limites ou colidir com parede
        if (grade_x < 0 or grade_x >= len(labirinto[0]) or 
            grade_y < 0 or grade_y >= len(labirinto) or
            labirinto[grade_y][grade_x] == 1):
            self.ativo = False
    
    def desenhar(self, tela):
        """Desenha o tiro"""
        if self.ativo:
            # Tiro vermelho e brilhante
            pygame.draw.circle(tela, (255, 0, 0), 
                             (self.x + TAMANHO_TIRO_COBRA // 2, 
                              self.y + TAMANHO_TIRO_COBRA // 2), 
                             TAMANHO_TIRO_COBRA // 2)
            # Brilho interno
            pygame.draw.circle(tela, (255, 255, 0), 
                             (self.x + TAMANHO_TIRO_COBRA // 2, 
                              self.y + TAMANHO_TIRO_COBRA // 2), 
                             max(1, TAMANHO_TIRO_COBRA // 4))

class Cobra:
    def __init__(self, linha, coluna, nivel):
        self.linha = linha
        self.coluna = coluna
        self.x, self.y = self.converter_para_pixel(linha, coluna)
        self.nivel = nivel
        self.ativa = True
        
        # Movimento como o gato
        self.direcao = random.choice(['cima', 'baixo', 'esquerda', 'direita'])
        self.ultimo_movimento = time.time()
        self.delay_movimento = max(0.1, 0.3 - (nivel * 0.01))
        self.target_x = self.x
        self.target_y = self.y
        self.movimento_suave = True
        self.olhando_esquerda = False
        
        # Sistema de ataque com veneno
        self.estado = 'patrulhando'  # 'patrulhando', 'preparando', 'atacando'
        self.tempo_estado = time.time()
        self.ultimo_tiro = 0
        self.tiros = []
        self.contador_movimentos = 0
        self.movimentos_antes_ataque = 4  # 4 movimentos antes de atacar
        
        # Animação
        self.tempo_animacao = 0
        self.frame_atual = 0
        self.tempo_ultimo_frame = time.time()
        
    def converter_para_pixel(self, linha, coluna):
        y = linha * TAMANHO_BLOCO + MARGEM_Y
        x = coluna * TAMANHO_BLOCO + MARGEM_X
        return x, y
    
    def pode_mover_grade(self, linha, coluna, labirinto):
        """Verifica se a cobra pode se mover para uma posição na grade"""
        # Verificar limites
        if (linha < 0 or linha >= len(labirinto) or 
            coluna < 0 or coluna >= len(labirinto[0])):
            return False
        
        # Verificar se não é parede
        eh_parede = labirinto[linha][coluna] == 1
        if eh_parede:
            return False
        
        return True
    
    def atualizar(self, labirinto, rato):
        """Atualiza lógica da cobra - movimento + ataque"""
        tempo_atual = time.time()
        self.tempo_animacao += 0.1
        
        # Movimento similar ao gato
        if tempo_atual - self.ultimo_movimento > self.delay_movimento:
            posicao_anterior = (self.linha, self.coluna)
            self.mover(labirinto)
            self.ultimo_movimento = tempo_atual
            self.contador_movimentos += 1
            
            # Após 4 movimentos, parar e atacar
            if self.contador_movimentos >= self.movimentos_antes_ataque:
                self.estado = 'atacando'
                self.contador_movimentos = 0
        
        # Movimento suave interpolado
        if self.movimento_suave:
            velocidade_interpolacao = 0.25
            diff_x = self.target_x - self.x
            diff_y = self.target_y - self.y
            
            if abs(diff_x) > 1:
                self.x += diff_x * velocidade_interpolacao
            if abs(diff_y) > 1:
                self.y += diff_y * velocidade_interpolacao
                
            # Snap para posição final
            if abs(self.x - self.target_x) < 2 and abs(self.y - self.target_y) < 2:
                self.x = self.target_x
                self.y = self.target_y
        
        # Sistema de ataque
        if self.estado == 'atacando':
            if tempo_atual - self.ultimo_tiro >= 0.8:  # Pausa antes de atacar
                self.atirar_veneno(rato)
                self.ultimo_tiro = tempo_atual
                self.estado = 'patrulhando'  # Voltar a patrulhar
        
        # Atualizar tiros
        self.tiros = [tiro for tiro in self.tiros if tiro.ativo]
        for tiro in self.tiros:
            tiro.atualizar(labirinto)
    
    def mover(self, labirinto):
        """Move a cobra seguindo padrão de patrulhamento"""
        # Calcular nova posição na grade
        nova_linha, nova_coluna = self.linha, self.coluna
        
        if self.direcao == 'cima':
            nova_linha = self.linha - 1
        elif self.direcao == 'baixo':
            nova_linha = self.linha + 1
        elif self.direcao == 'esquerda':
            nova_coluna = self.coluna - 1
            self.olhando_esquerda = True  # Cobra olha para esquerda
        elif self.direcao == 'direita':
            nova_coluna = self.coluna + 1
            self.olhando_esquerda = False  # Cobra olha para direita
        
        # Verificar se pode mover na grade
        if self.pode_mover_grade(nova_linha, nova_coluna, labirinto):
            self.linha = nova_linha
            self.coluna = nova_coluna
            # Definir nova posição alvo para movimento suave
            self.target_x, self.target_y = self.converter_para_pixel(self.linha, self.coluna)
        else:
            # Mudar direção se não pode mover
            self.mudar_direcao()
    
    def mudar_direcao(self):
        """Muda a direção da cobra quando encontra obstáculo"""
        direcoes = ['cima', 'baixo', 'esquerda', 'direita']
        if self.direcao in direcoes:
            direcoes.remove(self.direcao)  # Remove direção atual
        self.direcao = random.choice(direcoes)
    
    def atirar_veneno(self, rato):
        """Atira veneno verde na direção do rato"""
        # Calcular direção para o rato
        rato_pos = rato.get_posicao_grade()
        cobra_pos = (self.linha, self.coluna)
        
        diff_x = rato_pos[1] - cobra_pos[1]
        diff_y = rato_pos[0] - cobra_pos[0]
        
        # Determinar direção principal
        if abs(diff_x) > abs(diff_y):
            direcao = 'direita' if diff_x > 0 else 'esquerda'
        else:
            direcao = 'baixo' if diff_y > 0 else 'cima'
        
        # Criar tiro de veneno
        tiro = TiroVeneno(self.x + TAMANHO_COBRA // 2, 
                         self.y + TAMANHO_COBRA // 2, 
                         direcao, COBRA_VELOCIDADE_TIRO)
        self.tiros.append(tiro)
        
        print(f"🐍� Cobra cuspiu veneno para {direcao}!")
    
    def desenhar(self, tela):
        """Desenha a cobra"""
        # Efeito de respiração/animação sutil
        escala = 1.0 + 0.05 * math.sin(self.tempo_animacao)
        
        # Aplicar escala
        tamanho_escalado = int(TAMANHO_COBRA * escala)
        offset_escala = (TAMANHO_COBRA - tamanho_escalado) // 2
        
        if 'cobra' in imagens and imagens['cobra']:
            cobra_img = imagens['cobra']
            
            # Virar imagem se olhando para esquerda
            if self.olhando_esquerda:
                cobra_img = pygame.transform.flip(cobra_img, True, False)
            
            # Aplicar escala
            cobra_escalada = pygame.transform.scale(cobra_img, 
                                                   (tamanho_escalado, tamanho_escalado))
            tela.blit(cobra_escalada, (self.x + offset_escala, self.y + offset_escala))
        else:
            # Fallback: desenhar cobra verde
            centro = (self.x + TAMANHO_COBRA // 2, self.y + TAMANHO_COBRA // 2)
            pygame.draw.circle(tela, (0, 150, 0), centro, tamanho_escalado // 2)
            pygame.draw.circle(tela, (0, 100, 0), centro, tamanho_escalado // 2, 2)
        
        # Indicador de estado removido para limpeza visual
        # (Removido efeito verde ao redor da cobra quando vai atacar)
        
        # Desenhar tiros
        for tiro in self.tiros:
            tiro.desenhar(tela)

class TiroVeneno:
    """Tiro de veneno verde da cobra"""
    def __init__(self, x, y, direcao, velocidade):
        self.x = x
        self.y = y
        self.direcao = direcao
        self.velocidade = velocidade
        self.ativo = True
        self.tempo_vida = 0
        self.max_tempo_vida = 5.0  # 5 segundos máximo
        
    def atualizar(self, labirinto):
        """Atualiza posição do tiro"""
        if not self.ativo:
            return
            
        self.tempo_vida += 1/60  # Assumindo 60 FPS
        
        # Mover baseado na direção
        if self.direcao == 'cima':
            self.y -= self.velocidade
        elif self.direcao == 'baixo':
            self.y += self.velocidade
        elif self.direcao == 'esquerda':
            self.x -= self.velocidade
        elif self.direcao == 'direita':
            self.x += self.velocidade
        
        # Verificar colisão com paredes
        grade_x = int((self.x - MARGEM_X) // TAMANHO_BLOCO)
        grade_y = int((self.y - MARGEM_Y) // TAMANHO_BLOCO)
        
        if (grade_x < 0 or grade_x >= len(labirinto[0]) or 
            grade_y < 0 or grade_y >= len(labirinto) or 
            labirinto[grade_y][grade_x] == 1):
            self.ativo = False
        
        # Verificar tempo de vida
        if self.tempo_vida >= self.max_tempo_vida:
            self.ativo = False
    
    def desenhar(self, tela):
        """Desenha o tiro de veneno verde"""
        if self.ativo:
            # Desenhar bola de veneno verde
            pygame.draw.circle(tela, (0, 255, 0), (int(self.x), int(self.y)), 4)
            pygame.draw.circle(tela, (0, 200, 0), (int(self.x), int(self.y)), 4, 1)
            # Efeito de brilho
            pygame.draw.circle(tela, (100, 255, 100), (int(self.x-1), int(self.y-1)), 2)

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
        # Delay baseado na velocidade: menor velocidade = maior delay (mais lento)
        self.delay_movimento = max(0.05, 1.0 / max(1, self.velocidade))
        self.pisou_ratoeira = False  # Flag para detectar ratoeiras
        
        # Movimento suave
        self.target_x = self.x
        self.target_y = self.y
        self.movimento_suave = True  # Reabilitado
        
        # Variáveis de animação
        self.frame_atual = 0
        self.tempo_ultimo_frame = time.time()
        self.esta_caminhando = False
        self.delay_frame = 1.0 / ANIMACAO_RATO_FPS
        self.tempo_ultimo_movimento = time.time()  # Para controlar duração da animação
    
    def atualizar_velocidade(self, nova_velocidade):
        """Atualiza a velocidade do rato e recalcula o delay de movimento"""
        self.velocidade = nova_velocidade
        # Delay baseado na velocidade: menor velocidade = maior delay (mais lento)
        self.delay_movimento = max(0.05, 1.0 / max(1, self.velocidade))
    
    
    def converter_para_pixel(self, linha, coluna):
        y = linha * TAMANHO_BLOCO + MARGEM_Y
        x = coluna * TAMANHO_BLOCO + MARGEM_X
        return x, y
    
    def get_posicao_grade(self):
        grade_y = int((self.y - MARGEM_Y) // TAMANHO_BLOCO)
        grade_x = int((self.x - MARGEM_X) // TAMANHO_BLOCO)
        return (grade_y, grade_x)
    
    def pode_mover(self, nova_x, nova_y, labirinto, pode_sair=False):
        # Calcular posição do centro do rato
        centro_x = nova_x + TAMANHO_BLOCO // 2
        centro_y = nova_y + TAMANHO_BLOCO // 2
        
        # Converter posição central para coordenadas da grade
        grade_y = int((centro_y - MARGEM_Y) // TAMANHO_BLOCO)
        grade_x = int((centro_x - MARGEM_X) // TAMANHO_BLOCO)
        
        # Verificar se está tentando sair do labirinto
        if (grade_y < 0 or grade_y >= len(labirinto) or 
            grade_x < 0 or grade_x >= len(labirinto[0])):
            # Só permitir sair se estiver na posição de saída E tiver permissão para sair
            pos_atual = self.get_posicao_grade()
            if (0 <= pos_atual[0] < len(labirinto) and 
                0 <= pos_atual[1] < len(labirinto[0]) and
                labirinto[pos_atual[0]][pos_atual[1]] == 3 and pode_sair):
                return True  # Pode sair se estiver na saída e tiver coletado queijos suficientes
            return False
        
        # Verificar colisão com parede
        if labirinto[grade_y][grade_x] == 1:
            return False
        
        # Verificar colisão com ratoeira
        elif labirinto[grade_y][grade_x] == 4:
            self.pontos = max(0, self.pontos - PENALIDADE_RATOEIRA)
            labirinto[grade_y][grade_x] = 0
            tocar_som('ratoeira_ativada')  # Som dramático da ratoeira
            # Sinalizar que pisou em ratoeira
            self.pisou_ratoeira = True
        
        return True
    
    def atualizar(self, labirinto):
        """Atualiza o rato com movimento suave"""
        # Movimento suave interpolado
        if self.movimento_suave:
            # Interpolar suavemente para a posição alvo
            lerp_speed = 0.3  # Velocidade de interpolação para o rato
            self.x += (self.target_x - self.x) * lerp_speed
            self.y += (self.target_y - self.y) * lerp_speed
            
            # Se chegou perto o suficiente, snapa para a posição
            if abs(self.x - self.target_x) < 1 and abs(self.y - self.target_y) < 1:
                self.x = self.target_x
                self.y = self.target_y
        
        # Atualizar animação
        self.atualizar_animacao()
    
    def mover(self, direcao, labirinto, pode_sair=False):
        """Movimento grid-based suave: o rato se move um bloco completo por vez"""
        agora = time.time()
        if agora - self.ultimo_movimento < self.delay_movimento:
            return False
        
        # Calcular nova posição na grade
        nova_linha, nova_coluna = self.linha, self.coluna
        
        if direcao == 'cima':
            nova_linha = self.linha - 1
        elif direcao == 'baixo':
            nova_linha = self.linha + 1
        elif direcao == 'esquerda':
            nova_coluna = self.coluna - 1
            self.direcao = 'esquerda'
        elif direcao == 'direita':
            nova_coluna = self.coluna + 1
            self.direcao = 'direita'
        
        # Debug removido - movimento funcionando
        
        # Verificar se a nova posição é válida
        if self.pode_mover_grade(nova_linha, nova_coluna, labirinto, pode_sair):
            print(f"✅ Movimento permitido para ({nova_linha},{nova_coluna})")
            print(f"🔄 ANTES - Posição grade: ({self.linha},{self.coluna})")
            
            # IMPORTANTE: Atualizar a posição na grade primeiro
            self.linha = nova_linha
            self.coluna = nova_coluna
            print(f"� DEPOIS - Posição grade: ({self.linha},{self.coluna})")
            
            # Tocar som suave de movimento do ratinho
            tocar_som('ratinho_andando')
            
            if self.movimento_suave:
                # Definir posição alvo para movimento suave
                self.target_x, self.target_y = self.converter_para_pixel(self.linha, self.coluna)
                print(f"🎯 Alvo definido: ({self.target_x},{self.target_y})")
            else:
                # Movimento direto sem suavização
                self.x, self.y = self.converter_para_pixel(self.linha, self.coluna)
                print(f"📍 Posição direta: ({self.x},{self.y})")
            
            self.ultimo_movimento = agora
            self.esta_caminhando = True
            self.tempo_ultimo_movimento = agora
            return True
        else:
            print(f"❌ Movimento bloqueado para ({nova_linha},{nova_coluna})")
            return False
    
    def pode_mover_grade(self, linha, coluna, labirinto, pode_sair=False):
        """Verifica se pode mover para uma posição na grade"""
        # Verificar se está tentando sair do labirinto
        if (linha < 0 or linha >= len(labirinto) or 
            coluna < 0 or coluna >= len(labirinto[0])):
            # Só permitir sair se estiver na posição de saída E tiver permissão para sair
            if (0 <= self.linha < len(labirinto) and 
                0 <= self.coluna < len(labirinto[0]) and
                labirinto[self.linha][self.coluna] == 3 and pode_sair):
                return True  # Pode sair se estiver na saída e tiver coletado queijos suficientes
            return False
        
        # Verificar colisão com parede
        if labirinto[linha][coluna] == 1:
            return False
        
        # Permitir movimento para qualquer outra posição (incluindo ratoeiras)
        # O processamento da ratoeira será feito no jogo principal
        return True
    
    def atualizar_animacao(self):
        """Atualiza o frame da animação baseado no tempo."""
        agora = time.time()
        
        # Verificar se ainda está "caminhando" (dentro de um período após o último movimento)
        tempo_desde_movimento = agora - self.tempo_ultimo_movimento
        self.esta_caminhando = tempo_desde_movimento < 0.2  # Manter animação por 0.2s após parar
        
        if self.esta_caminhando and agora - self.tempo_ultimo_frame >= self.delay_frame:
            self.frame_atual = (self.frame_atual + 1) % FRAMES_CAMINHADA
            self.tempo_ultimo_frame = agora
        elif not self.esta_caminhando:
            # Transição suave para frame parado
            if self.frame_atual != 0:
                if agora - self.tempo_ultimo_frame >= self.delay_frame:
                    self.frame_atual = 0  # Voltar para frame parado
                    self.tempo_ultimo_frame = agora
    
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
    
    def coletar_coracao(self, coracao):
        if not coracao.coletado:
            dist_x = abs(self.x - coracao.x)
            dist_y = abs(self.y - coracao.y)
            if dist_x < TAMANHO_BLOCO and dist_y < TAMANHO_BLOCO:
                coracao.coletado = True
                tocar_som('vida')  # Tocar som específico para coração
                return True
        return False
    
    def coletar_coracao_dourado(self, coracao_dourado):
        if not coracao_dourado.coletado:
            dist_x = abs(self.x - coracao_dourado.x)
            dist_y = abs(self.y - coracao_dourado.y)
            if dist_x < TAMANHO_BLOCO and dist_y < TAMANHO_BLOCO:
                coracao_dourado.coletado = True
                tocar_som('vida')  # Usar o mesmo som da vida
                return True
        return False
    
    def esta_na_saida(self, labirinto, posicao_entrada=None):
        pos_rato = self.get_posicao_grade()
        
        # Verificar se está na posição de saída dentro do labirinto
        if (0 <= pos_rato[0] < len(labirinto) and 
            0 <= pos_rato[1] < len(labirinto[0])):
            if labirinto[pos_rato[0]][pos_rato[1]] == 3:
                return True
        
        # Verificar se saiu do labirinto (posição fora dos limites)
        # Isso indica que conseguiu sair através da abertura
        if (pos_rato[0] < 0 or pos_rato[0] >= len(labirinto) or 
            pos_rato[1] < 0 or pos_rato[1] >= len(labirinto[0])):
            
            # NÃO permitir saída pela entrada - verificar se não está próximo da entrada
            if posicao_entrada:
                entrada_linha, entrada_coluna = posicao_entrada
                # Se estiver muito próximo da entrada, não é válido
                dist_entrada = abs(pos_rato[0] - entrada_linha) + abs(pos_rato[1] - entrada_coluna)
                if dist_entrada <= 2:  # Se estiver a 2 blocos ou menos da entrada
                    return False
            
            return True
            
        return False
    
    def desenhar(self, invencivel=False, chocolate_ativo=False):
        # Primeiro atualizar a animação
        self.atualizar_animacao()
        
        # Efeito de invencibilidade - piscar o rato
        if invencivel:
            # Fazer o rato piscar durante a invencibilidade
            tempo_atual = time.time()
            if int(tempo_atual * 8) % 2 == 0:  # Piscar 4 vezes por segundo
                return  # Não desenhar o rato (efeito de piscar)
        
        # Efeito elétrico quando chocolate está ativo
        if chocolate_ativo:
            # Desenhar raios ao redor do rato
            self.desenhar_efeito_eletrico()
        
        # Verificar se há frames de animação disponíveis
        if frames_animacao_rato and self.direcao in frames_animacao_rato:
            frames_direcao = frames_animacao_rato[self.direcao]
            if frames_direcao and len(frames_direcao) > 0:
                # Usar frame animado baseado no frame atual
                frame_index = min(self.frame_atual, len(frames_direcao) - 1)
                imagem_atual = frames_direcao[frame_index]
                
                pos_x = self.x + (TAMANHO_BLOCO - imagem_atual.get_width()) // 2
                pos_y = self.y + (TAMANHO_BLOCO - imagem_atual.get_height()) // 2
                tela.blit(imagem_atual, (pos_x, pos_y))
                return
        
        # Fallback para imagem estática se animação não estiver disponível
        if 'rato' in imagens and imagens['rato']:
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
    
    def desenhar_efeito_eletrico(self):
        """Desenha efeitos elétricos ao redor do rato quando chocolate está ativo"""
        centro_x = int(self.x + TAMANHO_BLOCO//2)
        centro_y = int(self.y + TAMANHO_BLOCO//2)
        tempo_atual = time.time()
        
        # Raios amarelos/azuis piscando ao redor do rato
        cores_eletrica = [(255, 255, 0), (0, 255, 255), (255, 255, 255), (200, 200, 255)]
        
        # Criar raios em posições aleatórias ao redor do rato
        import random
        random.seed(int(tempo_atual * 20))  # Mudança rápida
        
        for i in range(6):  # 6 raios
            # Posição do raio
            angulo = (i * 60 + tempo_atual * 180) % 360  # Rotacionar raios
            raio_distancia = TAMANHO_BLOCO // 2 + 5
            
            raio_x = centro_x + int(raio_distancia * math.cos(math.radians(angulo)))
            raio_y = centro_y + int(raio_distancia * math.sin(math.radians(angulo)))
            
            # Cor aleatória elétrica
            cor = random.choice(cores_eletrica)
            
            # Desenhar raio pequeno
            pygame.draw.line(tela, cor, (centro_x, centro_y), (raio_x, raio_y), 2)
            
            # Pequena fagulha na ponta
            pygame.draw.circle(tela, cor, (raio_x, raio_y), 2)
        
        # Aura elétrica ao redor do rato
        aura_raio = int(TAMANHO_BLOCO // 2 + 8 + 3 * math.sin(tempo_atual * 10))
        aura_cor = (255, 255, 0, 30)  # Amarelo transparente
        
        # Criar superfície transparente para a aura
        aura_surface = pygame.Surface((aura_raio * 2, aura_raio * 2), pygame.SRCALPHA)
        pygame.draw.circle(aura_surface, aura_cor, (aura_raio, aura_raio), aura_raio)
        tela.blit(aura_surface, (centro_x - aura_raio, centro_y - aura_raio))

class Queijo:
    def __init__(self, linha, coluna):
        self.linha = linha
        self.coluna = coluna
        self.coletado = False
        self.x = coluna * TAMANHO_BLOCO + MARGEM_X
        self.y = linha * TAMANHO_BLOCO + MARGEM_Y
    
    def desenhar(self):
        if not self.coletado:
            if 'queijo' in imagens and imagens['queijo']:
                imagem_queijo = imagens['queijo']
                pos_x = self.x + (TAMANHO_BLOCO - imagem_queijo.get_width()) // 2
                pos_y = self.y + (TAMANHO_BLOCO - imagem_queijo.get_height()) // 2
                tela.blit(imagem_queijo, (pos_x, pos_y))
            else:
                # Fallback: desenhar queijo como círculo amarelo mais bonito
                tamanho = int(TAMANHO_QUEIJO * 0.9)  # Usar tamanho adequado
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
        self.usada = False  # Adicionar atributo usada
        self.x = coluna * TAMANHO_BLOCO + MARGEM_X
        self.y = linha * TAMANHO_BLOCO + MARGEM_Y
    
    def desenhar(self):
        if not self.ativada and not self.usada:  # Não desenhar se foi usada
            # O fundo já é desenhado pela função desenhar_labirinto()
            # Desenhar apenas a ratoeira por cima do fundo pixel art existente
            
            if 'ratoeira' in imagens and imagens['ratoeira']:
                imagem_ratoeira = imagens['ratoeira']
                pos_x = self.x + (TAMANHO_BLOCO - imagem_ratoeira.get_width()) // 2
                pos_y = self.y + (TAMANHO_BLOCO - imagem_ratoeira.get_height()) // 2
                tela.blit(imagem_ratoeira, (pos_x, pos_y))
            else:
                # Fallback: desenhar ratoeira mais detalhada e realista
                centro_x = self.x + TAMANHO_BLOCO // 2
                centro_y = self.y + TAMANHO_BLOCO // 2
                tamanho = int(TAMANHO_RATOEIRA * 0.9)  # Usar tamanho adequado
                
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
class Coracao:
    def __init__(self, linha, coluna):
        self.linha = linha
        self.coluna = coluna
        self.coletado = False
        self.x = coluna * TAMANHO_BLOCO + MARGEM_X
        self.y = linha * TAMANHO_BLOCO + MARGEM_Y
        self.tempo_criacao = time.time()  # Para efeito piscante
    
    def desenhar(self):
        if not self.coletado:
            # Desenhar a imagem do coração primeiro
            if 'coracao' in imagens and imagens['coracao']:
                imagem_coracao = imagens['coracao']
                pos_x = self.x + (TAMANHO_BLOCO - imagem_coracao.get_width()) // 2
                pos_y = self.y + (TAMANHO_BLOCO - imagem_coracao.get_height()) // 2
                tela.blit(imagem_coracao, (pos_x, pos_y))
                
                # Efeito de brilho sutil igual ao chocolate
                tempo_atual = time.time()
                brilho = int(abs(math.sin((tempo_atual - self.tempo_criacao) * 3)) * 25)
                if brilho > 5:
                    cor_brilho = (255, 200, 200, brilho)  # Rosa claro
                    s = pygame.Surface((TAMANHO_BLOCO, TAMANHO_BLOCO), pygame.SRCALPHA)
                    s.fill(cor_brilho)
                    tela.blit(s, (self.x, self.y))
            else:
                # Fallback: desenhar coração como formato de coração
                centro_x = self.x + TAMANHO_BLOCO // 2
                centro_y = self.y + TAMANHO_BLOCO // 2
                tamanho = int(TAMANHO_CORACAO * 0.8)  # Usar nova constante
                
                # Desenhar coração usando círculos e triângulo
                # Dois círculos superiores
                raio = tamanho // 4
                pygame.draw.circle(tela, VERMELHO, 
                                 (centro_x - raio//2, centro_y - raio//2), raio)
                pygame.draw.circle(tela, VERMELHO, 
                                 (centro_x + raio//2, centro_y - raio//2), raio)
                
                # Triângulo inferior
                pontos = [
                    (centro_x - raio, centro_y),
                    (centro_x + raio, centro_y),
                    (centro_x, centro_y + raio + raio//2)
                ]
                pygame.draw.polygon(tela, VERMELHO, pontos)
                
                # Brilho
                pygame.draw.circle(tela, (255, 100, 100), 
                                 (centro_x - raio//3, centro_y - raio//3), raio//3)

class CoracaoDourado:
    def __init__(self, linha, coluna):
        self.linha = linha
        self.coluna = coluna
        self.coletado = False
        self.x = coluna * TAMANHO_BLOCO + MARGEM_X
        self.y = linha * TAMANHO_BLOCO + MARGEM_Y
        self.tempo_criacao = time.time()  # Para animação de brilho
    
    def desenhar(self):
        if not self.coletado:
            if 'coracao_dourado' in imagens and imagens['coracao_dourado']:
                imagem_coracao = imagens['coracao_dourado']
                pos_x = self.x + (TAMANHO_BLOCO - imagem_coracao.get_width()) // 2
                pos_y = self.y + (TAMANHO_BLOCO - imagem_coracao.get_height()) // 2
                
                # Usar apenas a imagem vida3.png
                tela.blit(imagem_coracao, (pos_x, pos_y))
                
                # Efeito de brilho dourado especial
                tempo_atual = time.time()
                brilho = int(abs(math.sin((tempo_atual - self.tempo_criacao) * 2.5)) * 35)
                if brilho > 8:
                    cor_brilho = (255, 215, 0, brilho)  # Dourado
                    s = pygame.Surface((TAMANHO_BLOCO, TAMANHO_BLOCO), pygame.SRCALPHA)
                    s.fill(cor_brilho)
                    tela.blit(s, (self.x, self.y))

class Chocolate:
    def __init__(self, linha, coluna):
        self.linha = linha
        self.coluna = coluna
        self.coletado = False
        self.x = coluna * TAMANHO_BLOCO + MARGEM_X
        self.y = linha * TAMANHO_BLOCO + MARGEM_Y
        self.tempo_criacao = time.time()  # Para efeitos visuais
    
    def desenhar(self):
        if not self.coletado:
            if 'chocolate' in imagens and imagens['chocolate']:
                imagem_chocolate = imagens['chocolate']
                pos_x = self.x + (TAMANHO_BLOCO - imagem_chocolate.get_width()) // 2
                pos_y = self.y + (TAMANHO_BLOCO - imagem_chocolate.get_height()) // 2
                tela.blit(imagem_chocolate, (pos_x, pos_y))
                
                # Efeito de brilho sutil
                tempo_atual = time.time()
                brilho = int(abs(math.sin((tempo_atual - self.tempo_criacao) * 3)) * 30)
                if brilho > 5:
                    cor_brilho = (255, 255, 200, brilho)
                    s = pygame.Surface((TAMANHO_BLOCO, TAMANHO_BLOCO), pygame.SRCALPHA)
                    s.fill(cor_brilho)
                    tela.blit(s, (self.x, self.y))
            else:
                # Fallback: desenhar chocolate como retângulo marrom
                centro_x = self.x + TAMANHO_BLOCO // 2
                centro_y = self.y + TAMANHO_BLOCO // 2
                tamanho = TAMANHO_BLOCO // 3
                
                # Chocolate marrom
                chocolate_rect = pygame.Rect(centro_x - tamanho//2, centro_y - tamanho//2, tamanho, tamanho)
                pygame.draw.rect(tela, (101, 67, 33), chocolate_rect)  # Marrom chocolate
                pygame.draw.rect(tela, (139, 69, 19), chocolate_rect, 2)  # Borda mais clara
                
                # Pequenos quadrados para textura
                for i in range(2):
                    for j in range(2):
                        x_quad = centro_x - tamanho//4 + i * tamanho//2
                        y_quad = centro_y - tamanho//4 + j * tamanho//2
                        pygame.draw.rect(tela, (80, 50, 20), (x_quad, y_quad, tamanho//4, tamanho//4))

def main():
    print("=== RATINHO NO LABIRINTO - VERSÃO PROFISSIONAL ===")
    print(f"Resolução detectada: {LARGURA}x{ALTURA}")
    print(f"Configuração gráfica: {configurador.configuracoes['qualidade_grafica']}")
    print(f"FPS target: {FPS_ATUAL}")
    
    # Mostrar estatísticas se houver
    stats = config_manager.get_display_info()
    if stats['total_games'] > 0:
        print(f"Estatísticas: {stats['total_games']} jogos, nível máx: {stats['max_level']}")
    
    print("Carregando jogo...")
    
    try:
        jogo = Game()
        
        # Incrementar contador de jogos
        config_manager.update_statistics(jogos_jogados=1)
        
        # Iniciar música de fundo se disponível
        tocar_musica_fundo('inicio')
        
        executando = True
        fps_contador = 0
        tempo_inicio = time.time()
        
        print("✅ Jogo iniciado com sucesso! Pressione SPACE no menu para começar.")
        
        # Loop principal otimizado
        while executando:
            # Medir FPS para monitoramento de performance
            fps_atual = clock.get_fps()
            fps_contador += 1
            
            if fps_contador % 60 == 0:  # A cada segundo
                monitor_performance.update(fps_atual)
                if monitor_performance.deve_reduzir_qualidade():
                    print("⚠️ Performance baixa detectada - aplicando otimizações")
                    configurador.configuracoes['qualidade_grafica'] = 'baixa'
                    configurador.configuracoes['animacoes_reduzidas'] = True
            
            # Processar eventos
            try:
                executando = jogo.processar_eventos()
                if not executando:
                    break
                
                # Atualizar estado do jogo
                jogo.atualizar()
                
                # Desenhar apenas se necessário
                jogo.desenhar()
                
                clock.tick(FPS_ATUAL)
                
            except pygame.error as e:
                print(f"Erro do Pygame: {e}")
                if "display" in str(e).lower():
                    print("Erro de display detectado - encerrando...")
                    break
            except Exception as e:
                print(f"Erro durante execução: {e}")
                if fps_contador < 60:  # Se erro muito cedo, encerrar
                    break
                # Continuar se erro após inicialização bem-sucedida
                continue
    
    except Exception as e:
        print(f"Erro fatal durante inicialização: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        # Salvar estatísticas finais
        try:
            tempo_total = time.time() - tempo_inicio
            config_manager.update_statistics(tempo_total_jogado=tempo_total)
            
            # Salvar nível máximo se aplicável
            if hasattr(jogo, 'nivel_atual'):
                config_manager.update_statistics(nivel_maximo_alcancado=jogo.nivel_atual + 1)
            
            # Salvar queijos coletados se aplicável
            if hasattr(jogo, 'pontos_totais'):
                queijos_estimados = jogo.pontos_totais // 10  # Estimativa baseada em pontos
                config_manager.update_statistics(queijos_coletados_total=queijos_estimados)
            
            config_manager.save_config()
        except:
            pass
        
        # Limpeza segura
        try:
            parar_musica_fundo()
        except:
            pass
        
        try:
            pygame.mixer.quit()
            pygame.quit()
        except:
            pass
        
        tempo_total = time.time() - tempo_inicio
        print(f"Jogo executado por {tempo_total:.1f} segundos")
        print("Obrigado por jogar!")
        sys.exit(0)

if __name__ == "__main__":
    main()
