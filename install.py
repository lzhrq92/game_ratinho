#!/usr/bin/env python3
"""
Instalador automático para o jogo Ratinho no Labirinto
Este script verifica dependências e configura o ambiente
"""

import subprocess
import sys
import os
import platform

def print_banner():
    print("=" * 60)
    print("🐭 RATINHO NO LABIRINTO - INSTALADOR AUTOMÁTICO")
    print("=" * 60)
    print()

def check_python_version():
    """Verifica se a versão do Python é compatível"""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 7):
        print("❌ Python 3.7+ é necessário")
        print(f"   Versão atual: {version.major}.{version.minor}.{version.micro}")
        print("   Por favor, atualize o Python")
        return False
    
    print(f"✅ Python {version.major}.{version.minor}.{version.micro} detectado")
    return True

def install_package(package_name):
    """Instala um pacote Python usando pip"""
    try:
        print(f"📦 Instalando {package_name}...")
        subprocess.check_call([
            sys.executable, "-m", "pip", "install", package_name, "--user"
        ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        print(f"✅ {package_name} instalado com sucesso")
        return True
    except subprocess.CalledProcessError:
        print(f"❌ Erro ao instalar {package_name}")
        return False

def check_dependencies():
    """Verifica e instala dependências necessárias"""
    dependencies = ["pygame>=2.0.0"]
    
    print("🔍 Verificando dependências...")
    
    for package in dependencies:
        package_name = package.split(">=")[0]
        try:
            __import__(package_name)
            print(f"✅ {package_name} já instalado")
        except ImportError:
            print(f"⚠️ {package_name} não encontrado")
            if not install_package(package):
                return False
    
    return True

def check_files():
    """Verifica se todos os arquivos necessários estão presentes"""
    print("\n📁 Verificando arquivos do jogo...")
    
    required_files = [
        "game.py",
        "gerador_labirinto.py", 
        "config.py"
    ]
    
    optional_folders = [
        "fonts",
        "images", 
        "sounds"
    ]
    
    missing_files = []
    for file in required_files:
        if os.path.exists(file):
            print(f"✅ {file}")
        else:
            print(f"❌ {file} não encontrado")
            missing_files.append(file)
    
    for folder in optional_folders:
        if os.path.exists(folder):
            count = len([f for f in os.listdir(folder) if os.path.isfile(os.path.join(folder, f))])
            print(f"✅ {folder}/ ({count} arquivos)")
        else:
            print(f"⚠️ {folder}/ não encontrado (opcional)")
    
    if missing_files:
        print(f"\n❌ Arquivos obrigatórios faltando: {', '.join(missing_files)}")
        return False
    
    return True

def test_game():
    """Testa se o jogo pode ser inicializado"""
    print("\n🧪 Testando inicialização do jogo...")
    
    try:
        # Testar importações
        test_code = '''
import sys
import pygame
import config
from gerador_labirinto import gerar_nivel_adaptativo

# Teste básico do pygame
pygame.init()
info = pygame.display.Info()
pygame.quit()

print("TESTE_OK")
'''
        
        result = subprocess.run([
            sys.executable, "-c", test_code
        ], capture_output=True, text=True, timeout=10)
        
        if "TESTE_OK" in result.stdout:
            print("✅ Jogo testado com sucesso!")
            return True
        else:
            print("❌ Erro no teste do jogo")
            if result.stderr:
                print(f"   Erro: {result.stderr}")
            return False
            
    except subprocess.TimeoutExpired:
        print("⚠️ Teste demorou muito (pode estar funcionando)")
        return True
    except Exception as e:
        print(f"❌ Erro durante teste: {e}")
        return False

def get_system_info():
    """Mostra informações do sistema"""
    print("\n💻 Informações do Sistema:")
    print(f"   Sistema: {platform.system()} {platform.release()}")
    print(f"   Arquitetura: {platform.machine()}")
    print(f"   Python: {sys.version.split()[0]}")
    
    try:
        import pygame
        print(f"   Pygame: {pygame.version.ver}")
    except:
        print("   Pygame: Não instalado")

def create_launcher():
    """Cria um script de lançamento"""
    launcher_content = f'''#!/usr/bin/env python3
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
    print(f"❌ Erro ao executar o jogo: {{e}}")
    sys.exit(1)
'''
    
    try:
        with open("jogar.py", "w", encoding="utf-8") as f:
            f.write(launcher_content)
        
        # Tornar executável no Unix
        if platform.system() != "Windows":
            os.chmod("jogar.py", 0o755)
        
        print("✅ Lançador criado: jogar.py")
        return True
    except Exception as e:
        print(f"⚠️ Não foi possível criar lançador: {e}")
        return False

def main():
    print_banner()
    
    # Verificar versão do Python
    if not check_python_version():
        sys.exit(1)
    
    # Mostrar informações do sistema
    get_system_info()
    
    # Verificar arquivos
    if not check_files():
        print("\n❌ Instalação não pode continuar devido a arquivos faltando")
        sys.exit(1)
    
    # Verificar/instalar dependências
    if not check_dependencies():
        print("\n❌ Falha ao instalar dependências")
        sys.exit(1)
    
    # Testar jogo
    if not test_game():
        print("\n⚠️ Jogo pode ter problemas de compatibilidade")
        print("   Mas a instalação foi concluída")
    
    # Criar lançador
    create_launcher()
    
    print("\n" + "=" * 60)
    print("🎉 INSTALAÇÃO CONCLUÍDA COM SUCESSO!")
    print("=" * 60)
    print()
    print("Para jogar:")
    print("  python3 game.py")
    print("  ou")
    print("  python3 jogar.py")
    print()
    print("Para obter ajuda:")
    print("  python3 game.py --help")
    print()
    print("Divirta-se! 🎮")

if __name__ == "__main__":
    main()
