#!/usr/bin/env python3
"""
Lançador para o jogo Ratinho no Labirinto
"""
import os
import sys

# Mudar para o diretório do jogo
game_dir = os.path.dirname(os.path.abspath(__file__))
os.chdir(game_dir)

# Verificar se pygame está disponível
try:
    import pygame
except ImportError:
    print("❌ Pygame não encontrado!")
    print("Execute o instalador novamente: python3 install.py")
    sys.exit(1)

# Executar o jogo
try:
    exec(open("game.py").read())
except FileNotFoundError:
    print("❌ Arquivo do jogo não encontrado!")
    print("Certifique-se de que game.py está presente")
    sys.exit(1)
except Exception as e:
    print(f"❌ Erro ao executar o jogo: {e}")
    sys.exit(1)
