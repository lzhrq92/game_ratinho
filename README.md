# 🐭 Ratinho no Labirinto

Um jogo divertido desenvolvido em Python usando Pygame onde um ratinho precisa navegar por um labirinto, coletar queijos e evitar ratoeiras para encontrar a saída!

## 🎮 Como Jogar

- Use as **setas do teclado** para mover o ratinho
- Colete **queijos** para ganhar pontos (10 pontos cada)
- Evite as **ratoeiras** (perda de 5 pontos)
- Encontre a **saída** antes do tempo acabar!
- Você tem **240 segundos** para completar o desafio

## 🕹️ Controles

- **SPACE/ENTER** - Iniciar jogo no menu
- **Setas direcionais** - Movimentar o ratinho
- **R** - Reiniciar jogo
- **M** - Voltar ao menu principal (nas telas de fim de jogo)
- **ESC** - Sair do jogo

## 🚀 Como Executar

### Pré-requisitos
- Python 3.6 ou superior
- Pygame

### Instalação

1. Clone o repositório:
```bash
git clone https://github.com/seu-usuario/projeto-game-ratinho.git
cd projeto-game-ratinho
```

2. Crie um ambiente virtual (recomendado):
```bash
python3 -m venv .venv
source .venv/bin/activate  # No Windows: .venv\Scripts\activate
```

3. Instale o Pygame:
```bash
pip install pygame
```

4. Execute o jogo:
```bash
python3 ratinho_labirinto.py
```

## 📁 Estrutura do Projeto

```
projeto_game_ratinho/
├── ratinho_labirinto.py    # Arquivo principal do jogo
├── images/                 # Sprites e imagens
│   ├── bg.png             # Fundo do jogo
│   ├── rato.png           # Sprite do ratinho
│   ├── queijo.png         # Sprite do queijo
│   ├── ratoeira.png       # Sprite da ratoeira
│   └── tempo.png          # Ícone do relógio
├── sounds/                 # Efeitos sonoros
│   ├── iniciar_jogo.mp3   # Som de início
│   ├── mastigando.mp3     # Som ao coletar queijo
│   ├── ratoeira.mp3       # Som da ratoeira
│   ├── vencendo.mp3       # Som de vitória
│   └── perdendo.mp3       # Som de derrota
├── fonts/                  # Fontes personalizadas
│   └── PixelGameFont.ttf  # Fonte pixel art
└── README.md              # Este arquivo
```

## 🎨 Características

- **Gráficos melhorados**: Sprites maiores e interface mais limpa
- **Sistema de áudio**: Efeitos sonoros para todas as ações
- **Fallback graphics**: Gráficos procedurais caso as imagens não sejam encontradas
- **Interface intuitiva**: Painel de status com ícones e pontuação
- **Múltiplos níveis de dificuldade**: Ratoeiras posicionadas estrategicamente

## 🛠️ Tecnologias Utilizadas

- **Python 3**
- **Pygame** - Engine de jogos 2D
- **Programação orientada a objetos**
- **Sistema de sprites e colisões**
- **Gerenciamento de estado de jogo**

## 🎯 Funcionalidades

- ✅ Movimento fluido do personagem
- ✅ Sistema de colisões precisas
- ✅ Geração dinâmica de posições de itens
- ✅ Efeitos sonoros imersivos
- ✅ Interface de usuário polida
- ✅ Múltiplas telas (menu, jogo, vitória, derrota)
- ✅ Sistema de pontuação
- ✅ Contador de tempo regressivo

## 📝 Licença

Este projeto está sob a licença MIT. Veja o arquivo LICENSE para mais detalhes.

## 👨‍💻 Desenvolvedor

Desenvolvido com ❤️ usando Python e Pygame.

---

**Divirta-se jogando! 🎮**
