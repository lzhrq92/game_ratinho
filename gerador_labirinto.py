import random
import math
from typing import List, Tuple, Dict

class GeradorLabirinto:
    """
    Gerador inteligente de labirintos que adapta a dificuldade baseado na performance do jogador.
    Usa algoritmo de Recursive Backtracking modificado com IA adaptativa.
    """
    
    def __init__(self, largura=22, altura=16):
        self.largura = largura
        self.altura = altura
        self.labirinto = []
        self.performance_jogador = {
            'tempo_medio': 120,  # Tempo médio inicial
            'queijos_coletados': 0.7,  # Taxa de sucesso inicial (70%)
            'tentativas_nivel': 1,
            'tempo_ultimo_nivel': 120,
            'mortes_ratoeiras': 0
        }
    
    def atualizar_performance(self, stats_nivel: Dict):
        """
        Atualiza a performance do jogador baseado nas estatísticas do último nível.
        
        Args:
            stats_nivel: {
                'tempo_gasto': int,
                'tempo_limite': int, 
                'queijos_coletados': int,
                'total_queijos': int,
                'morreu_ratoeira': bool,
                'completou_nivel': bool
            }
        """
        # Verificar se as chaves necessárias existem
        if 'tempo_gasto' not in stats_nivel:
            print("Aviso: stats_nivel não contém 'tempo_gasto', usando valores padrão")
            return
            
        # Atualizar tempo médio (média ponderada)
        peso_novo = 0.3
        self.performance_jogador['tempo_ultimo_nivel'] = stats_nivel['tempo_gasto']
        self.performance_jogador['tempo_medio'] = (
            self.performance_jogador['tempo_medio'] * (1 - peso_novo) + 
            stats_nivel['tempo_gasto'] * peso_novo
        )
        
        # Atualizar taxa de queijos coletados
        if 'queijos_coletados' in stats_nivel and 'total_queijos' in stats_nivel:
            taxa_queijos = stats_nivel['queijos_coletados'] / max(1, stats_nivel['total_queijos'])
            self.performance_jogador['queijos_coletados'] = (
                self.performance_jogador['queijos_coletados'] * (1 - peso_novo) + 
                taxa_queijos * peso_novo
            )
            
        # Contar mortes por ratoeiras
        if stats_nivel.get('morreu_ratoeira', False):
            self.performance_jogador['mortes_ratoeiras'] += 1
        
        # Incrementar tentativas
        self.performance_jogador['tentativas_nivel'] += 1
    
    def calcular_dificuldade(self, nivel: int) -> Dict:
        """
        Calcula a dificuldade do próximo nível baseado na performance do jogador.
        
        Returns:
            Dict com parâmetros de dificuldade: {
                'densidade_paredes': float (0.2-0.4),
                'num_queijos': int (10-16),
                'num_ratoeiras': int (2-8),
                'tempo_limite': int (120-180),
                'complexidade_caminhos': float (0.3-0.8)
            }
        """
        # Parâmetros base
        dificuldade_base = min(nivel * 0.02, 1.0)  # Cresce mais gradualmente, máximo 1.0 no nível 50
        
        # Ajustar baseado na performance
        performance_factor = 0.0
        
        # Se jogador está indo bem (tempo rápido), aumentar dificuldade
        if self.performance_jogador['tempo_ultimo_nivel'] < self.performance_jogador['tempo_medio'] * 0.7:
            performance_factor += 0.2
        elif self.performance_jogador['tempo_ultimo_nivel'] > self.performance_jogador['tempo_medio'] * 1.3:
            performance_factor -= 0.2
        
        # Se coletou muitos queijos, aumentar dificuldade
        if self.performance_jogador['queijos_coletados'] > 0.8:
            performance_factor += 0.15
        elif self.performance_jogador['queijos_coletados'] < 0.4:
            performance_factor -= 0.15
        
        # Se morreu muito por ratoeiras, diminuir número delas
        ratoeira_factor = max(-0.3, -self.performance_jogador['mortes_ratoeiras'] * 0.1)
        
        # Calcular dificuldade final
        dificuldade_final = max(0.1, min(1.0, dificuldade_base + performance_factor))
        
        return {
            'densidade_paredes': 0.25 + dificuldade_final * 0.15,  # 0.25-0.40
            'num_queijos': int(10 + dificuldade_final * 6),  # 10-16 queijos (aumentado para suportar até 10 necessários)
            'num_ratoeiras': max(2, int(3 + (dificuldade_final + ratoeira_factor) * 5)),  # 2-8 ratoeiras
            'tempo_limite': int(180 - dificuldade_final * 60),  # 180-120 segundos (redução mais gradativa)
            'complexidade_caminhos': 0.4 + dificuldade_final * 0.4  # 0.4-0.8
        }
    
    def gerar_labirinto_base(self) -> List[List[int]]:
        """Gera labirinto base usando Recursive Backtracking."""
        # Inicializar com todas as paredes
        labirinto = [[1 for _ in range(self.largura)] for _ in range(self.altura)]
        
        # Marcar todas as células ímpares como espaços potenciais
        for y in range(1, self.altura - 1, 2):
            for x in range(1, self.largura - 1, 2):
                labirinto[y][x] = 0
        
        # Stack para o algoritmo recursive backtracking
        stack = [(1, 1)]
        visitados = set()
        visitados.add((1, 1))
        
        directions = [(0, 2), (2, 0), (0, -2), (-2, 0)]  # Direções com step 2
        
        while stack:
            current_y, current_x = stack[-1]
            
            # Encontrar vizinhos não visitados
            neighbors = []
            for dy, dx in directions:
                ny, nx = current_y + dy, current_x + dx
                if (0 < ny < self.altura - 1 and 0 < nx < self.largura - 1 and 
                    (ny, nx) not in visitados):
                    neighbors.append((ny, nx))
            
            if neighbors:
                # Escolher vizinho aleatório
                next_y, next_x = random.choice(neighbors)
                
                # Remover parede entre células
                wall_y = current_y + (next_y - current_y) // 2
                wall_x = current_x + (next_x - current_x) // 2
                labirinto[wall_y][wall_x] = 0
                
                # Marcar como visitado e adicionar à stack
                visitados.add((next_y, next_x))
                stack.append((next_y, next_x))
            else:
                # Backtrack
                stack.pop()
        
        return labirinto
    
    def adicionar_complexidade(self, labirinto: List[List[int]], complexidade: float):
        """Adiciona caminhos extras para aumentar complexidade."""
        num_conexoes_extras = int(complexidade * 15)  # 0-12 conexões extras
        
        for _ in range(num_conexoes_extras):
            # Encontrar uma parede que pode ser removida
            for _ in range(50):  # Máximo 50 tentativas
                y = random.randrange(2, self.altura - 2, 2)
                x = random.randrange(1, self.largura - 1)
                
                # Verificar se é uma parede horizontal entre dois espaços
                if (labirinto[y][x] == 1 and 
                    labirinto[y-1][x] == 0 and labirinto[y+1][x] == 0):
                    labirinto[y][x] = 0
                    break
                
                # Ou parede vertical
                y = random.randrange(1, self.altura - 1)
                x = random.randrange(2, self.largura - 2, 2)
                
                if (labirinto[y][x] == 1 and 
                    labirinto[y][x-1] == 0 and labirinto[y][x+1] == 0):
                    labirinto[y][x] = 0
                    break
    
    def encontrar_posicoes_validas(self, labirinto: List[List[int]], excluir: set = None) -> List[Tuple[int, int]]:
        """Encontra todas as posições válidas (espaços livres) no labirinto."""
        if excluir is None:
            excluir = set()
        
        posicoes = []
        for y in range(1, self.altura - 1):
            for x in range(1, self.largura - 1):
                if labirinto[y][x] == 0 and (y, x) not in excluir:
                    posicoes.append((y, x))
        return posicoes
    
    def calcular_distancia_manhattan(self, pos1: Tuple[int, int], pos2: Tuple[int, int]) -> int:
        """Calcula distância Manhattan entre duas posições."""
        return abs(pos1[0] - pos2[0]) + abs(pos1[1] - pos2[1])
    
    def encontrar_saida_mais_distante(self, labirinto: List[List[int]], inicio: Tuple[int, int], posicoes_livres: List[Tuple[int, int]]) -> Tuple[int, int]:
        """
        Encontra a posição mais distante do início usando busca em largura (BFS).
        Isso garante que a saída seja realmente no final do caminho acessível.
        """
        from collections import deque
        
        # BFS para encontrar distâncias reais de caminho
        fila = deque([(inicio, 0)])  # (posição, distância)
        visitados = {inicio}
        distancias = {inicio: 0}
        
        direcoes = [(0, 1), (1, 0), (0, -1), (-1, 0)]  # direita, baixo, esquerda, cima
        
        while fila:
            (linha, coluna), dist = fila.popleft()
            
            # Explorar vizinhos
            for dl, dc in direcoes:
                nova_linha, nova_coluna = linha + dl, coluna + dc
                nova_pos = (nova_linha, nova_coluna)
                
                # Verificar se é uma posição válida e não visitada
                if (0 <= nova_linha < self.altura and 
                    0 <= nova_coluna < self.largura and 
                    nova_pos not in visitados and 
                    labirinto[nova_linha][nova_coluna] == 0):  # Caminho livre
                    
                    visitados.add(nova_pos)
                    distancias[nova_pos] = dist + 1
                    fila.append((nova_pos, dist + 1))
        
        # Encontrar a posição mais distante entre as posições livres acessíveis
        posicoes_acessiveis = [pos for pos in posicoes_livres if pos in distancias]
        
        if not posicoes_acessiveis:
            # Fallback: usar distância Manhattan se não houver posições acessíveis por BFS
            return max(posicoes_livres, key=lambda pos: self.calcular_distancia_manhattan(inicio, pos))
        
        # Retornar a posição com maior distância real de caminho
        return max(posicoes_acessiveis, key=lambda pos: distancias[pos])
    
    def posicionar_elementos(self, labirinto: List[List[int]], config_dificuldade: Dict) -> Dict:
        """Posiciona inicio, fim, queijos e ratoeiras no labirinto."""
        posicoes_livres = self.encontrar_posicoes_validas(labirinto)
        
        if len(posicoes_livres) < 4:
            raise ValueError("Labirinto não tem espaços livres suficientes")
        
        # Posição inicial (preferencialmente na borda esquerda ou superior)
        posicoes_borda_inicio = [pos for pos in posicoes_livres 
                                if pos[0] == 1 or pos[1] == 1]  # Primeira linha ou coluna interna
        if posicoes_borda_inicio:
            inicio = min(posicoes_borda_inicio, key=lambda pos: pos[0] + pos[1])
        else:
            inicio = min(posicoes_livres, key=lambda pos: pos[0] + pos[1])
        posicoes_livres.remove(inicio)
        
        # Encontrar a saída usando busca em largura para garantir que seja no final do caminho
        fim = self.encontrar_saida_mais_distante(labirinto, inicio, posicoes_livres)
        posicoes_livres.remove(fim)
        
        # Marcar início e fim no labirinto APÓS remover das posições livres
        labirinto[inicio[0]][inicio[1]] = 2  # Início
        labirinto[fim[0]][fim[1]] = 3        # Saída
        
        # Posicionar queijos (distribuídos pelo labirinto)
        num_queijos = min(config_dificuldade['num_queijos'], len(posicoes_livres))
        posicoes_queijos = []
        
        for _ in range(num_queijos):
            if not posicoes_livres:
                break
            # Escolher posição que não seja muito próxima de outras
            melhor_pos = random.choice(posicoes_livres)
            posicoes_queijos.append(melhor_pos)
            posicoes_livres.remove(melhor_pos)
        
        # Posicionar ratoeiras (longe do início, mas não muito perto do fim)
        num_ratoeiras = min(config_dificuldade['num_ratoeiras'], len(posicoes_livres))
        posicoes_ratoeiras = []
        
        for _ in range(num_ratoeiras):
            if not posicoes_livres:
                break
            # Evitar posições muito próximas ao início ou fim
            candidatos = [pos for pos in posicoes_livres 
                         if (self.calcular_distancia_manhattan(inicio, pos) > 3 and
                             self.calcular_distancia_manhattan(fim, pos) > 3)]
            
            if candidatos:
                pos_ratoeira = random.choice(candidatos)
            else:
                pos_ratoeira = random.choice(posicoes_livres)
            
            posicoes_ratoeiras.append(pos_ratoeira)
            # NÃO marcar ratoeiras no labirinto aqui - elas serão adicionadas depois
            posicoes_livres.remove(pos_ratoeira)
        
        return {
            'inicio': inicio,
            'fim': fim,
            'queijos': posicoes_queijos,
            'ratoeiras': posicoes_ratoeiras
        }
    
    def gerar_nivel(self, numero_nivel: int, stats_nivel_anterior: Dict = None) -> Dict:
        """
        Gera um novo nível adaptado à performance do jogador.
        
        Args:
            numero_nivel: Número do nível (começando em 1)
            stats_nivel_anterior: Estatísticas do nível anterior
        
        Returns:
            Dict com configuração completa do nível
        """
        # Atualizar performance se houver stats do nível anterior
        if stats_nivel_anterior:
            self.atualizar_performance(stats_nivel_anterior)
        
        # Calcular dificuldade para este nível
        config_dificuldade = self.calcular_dificuldade(numero_nivel)
        
        # Gerar labirinto base
        labirinto = self.gerar_labirinto_base()
        
        # Adicionar complexidade
        self.adicionar_complexidade(labirinto, config_dificuldade['complexidade_caminhos'])
        
        # Posicionar elementos
        elementos = self.posicionar_elementos(labirinto, config_dificuldade)
        
        # Criar regiões para compatibilidade com o código existente
        regioes_queijos = []
        regioes_ratoeiras = []
        
        # Criar regiões usando as posições exatas dos elementos
        for pos in elementos['queijos']:
            # Criar pequena região ao redor da posição
            regioes_queijos.append((pos[0], pos[0] + 1, pos[1], pos[1] + 1))
        
        for pos in elementos['ratoeiras']:
            regioes_ratoeiras.append((pos[0], pos[0] + 1, pos[1], pos[1] + 1))
        
        # Debug: imprimir informações do nível gerado
        print(f"Nível {numero_nivel} gerado:")
        print(f"  - Início: {elementos['inicio']}")
        print(f"  - Saída: {elementos['fim']}")
        print(f"  - Queijos: {len(elementos['queijos'])} posições")
        print(f"  - Ratoeiras: {len(elementos['ratoeiras'])} posições")
        print(f"  - Tempo limite: {config_dificuldade['tempo_limite']}s")
        
        return {
            'nome': f'Nível Adaptativo {numero_nivel}',
            'tempo': config_dificuldade['tempo_limite'],
            'labirinto': labirinto,
            'regioes_queijos': regioes_queijos,
            'regioes_ratoeiras': regioes_ratoeiras,
            'dificuldade_calculada': config_dificuldade,
            'elementos': elementos
        }

# Instância global do gerador
gerador_global = GeradorLabirinto()

def gerar_nivel_adaptativo(numero_nivel: int, stats_anterior: Dict = None) -> Dict:
    """Função conveniente para gerar um nível."""
    return gerador_global.gerar_nivel(numero_nivel, stats_anterior)
