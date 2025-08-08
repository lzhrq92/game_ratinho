# Ratinho no Labirinto

Um jogo de labirinto desenvolvido em Python com Pygame, apresentando gráficos pixel art, IA adaptativa para geração de níveis e sistema de progressão completo.
Projeto criado com base em um trabalho da minha PósGraduação em Inteligência Artificial, Espero que gostem!!!!

##  Características Principais

###  Gameplay
- **50 níveis únicos** gerados por IA adaptativa
- **Sistema de vidas** com corações normais e dourados
- **Power-ups especiais**: chocolate para velocidade extra
- **Inimigos inteligentes**: gatos patrulheiros e cobras atiradoras
- **Progressão dinâmica**: dificuldade aumenta gradualmente

###  Gráficos e Interface
- **Arte pixel art** detalhada e profissional
- **Animações fluidas** para personagens
- **Resolução adaptável** (800x600 a 1024x768)
- **Interface otimizada** com ícones grandes e texto legível
- **Efeitos visuais** especiais para power-ups

### Otimizações Técnicas
- **Detecção automática de performance**
- **Sistema de cache** para imagens e recursos
- **Configurações personalizáveis** salvas automaticamente
- **Compatibilidade multiplataforma** (Windows, macOS, Linux)
- **Tratamento robusto de erros**

### 📊Sistema de Estatísticas
- Contagem de jogos jogados
- Nível máximo alcançado
- Tempo total de jogo
- Queijos coletados totais

##  Instalação e Execução

### Pré-requisitos
```bash
Python 3.7+
pygame 2.0+
```

### Instalação
1. Clone ou baixe o projeto
2. Instale as dependências:
```bash
pip install -r requirements.txt
```

3. Execute o jogo:
```bash
python jogar.py
```

##  Como Jogar

### Controles
- **WASD** ou **Setas**: Movimentar o ratinho
- **SPACE**: Confirmar seleções
- **ESC**: Voltar/Sair
- **R**: Reiniciar nível/jogo
- **M**: Voltar ao menu

### Objetivo
1. Colete queijos suficientes para abrir o portão e escapar do labirinto
2. Evite ratoeiras, gatos e projéteis de veneno das cobras
3. Chegue até a saída antes do tempo acabar
4. Complete os 50 níveis!

### Power-ups
- 🧀 **Queijo**: Pontos e progresso
- ❤️ **Coração**: +1 vida
- 💛 **Coração Dourado**: +3 vidas (níveis especiais)
- 🍫 **Chocolate**: Velocidade extra por 15 segundos

### Inimigos
- 🐱 **Gatos Patrulheiros**: Atiram bolas de pelo
- 🐍 **Cobras Atiradoras**: Disparam projéteis de veneno

##  Configurações

O jogo cria automaticamente um arquivo `game_config.json` com suas preferências:

```json
{
  "qualidade_grafica": "alta",
  "efeitos_sonoros": true,
  "musica": true,
  "volume_som": 0.8,
  "volume_musica": 0.5,
  "fps_limit": 60
}
```

### Qualidade Gráfica
- **Alta**: Todos os efeitos visuais e animações
- **Média**: Efeitos reduzidos para melhor performance
- **Baixa**: Modo otimizado para computadores mais lentos

##  Estrutura do Projeto

```
projeto_game_ratinho/
├── game.py                   # Arquivo principal do jogo
├── gerador_labirinto.py      # IA para geração de níveis
├── config.py                 # Sistema de configurações
├── requirements.txt          # Dependências Python
├── game_config.json          # Configurações do usuário (criado automaticamente)
├── ranking.json              # Rankings dos jogadores
├── fonts/
│   └── PixelGameFont.ttf     # Fonte pixel art
├── images/                   # Sprites e gráficos
│   ├── rato.png
│   ├── queijo.png
│   ├── ratoeira.png
│   ├── vida.png
│   ├── vida3.png
│   ├── chocolate.png
│   ├── gato.png
│   ├── cobra.png
│   ├── bola_pelo.png
│   ├── tempo.png
│   ├── nivel.png
│   ├── bg.png
│   └── abertura.png
└── sounds/                  # Efeitos sonoros
    ├── mastigando.mp3
    ├── ratoeira.mp3
    ├── vida.mp3
    ├── miau.mp3
    ├── bolapelo.mp3
    ├── inicio.mp3
    ├── portao.mp3
    ├── iniciar_jogo.mp3
    ├── vencendo.mp3
    └── perdendo.mp3
```

##  Compatibilidade

### Sistemas Operacionais
-  Windows 10/11
-  macOS 10.14+
-  Linux (Ubuntu, Debian, Fedora, etc.)

### Hardware Mínimo
- **Processador**: 1 GHz
- **Memória**: 512 MB RAM
- **Gráficos**: Qualquer placa com suporte OpenGL
- **Armazenamento**: 50 MB

### Hardware Recomendado
- **Processador**: 2+ GHz
- **Memória**: 2+ GB RAM
- **Gráficos**: Placa dedicada ou integrada moderna
- **Armazenamento**: 100 MB

##  Tecnologias Utilizadas

- **Python 3.x**: Linguagem principal
- **Pygame**: Engine de jogos 2D
- **JSON**: Armazenamento de configurações
- **Algoritmos de IA**: Geração procedural de níveis

##  Recursos Avançados

### Sistema de IA Adaptativa
- Analisa performance do jogador
- Ajusta dificuldade dinamicamente
- Gera layouts únicos para cada nível

### Otimizações de Performance
- Cache inteligente de recursos
- Detecção automática de hardware
- Ajuste dinâmico de qualidade gráfica
- Gerenciamento eficiente de memória

### Sistema de Progressão
- Dificuldade escalável ao longo de 50 níveis
- Introdução gradual de novos elementos
- Balanceamento cuidadoso de desafios