"""
Módulo de configurações para o jogo Ratinho no Labirinto
Permite salvar e carregar configurações do usuário
"""
import json
import os

class ConfigManager:
    def __init__(self):
        self.config_file = 'game_config.json'
        self.default_config = {
            'qualidade_grafica': 'alta',
            'efeitos_sonoros': True,
            'musica': True,
            'volume_som': 0.8,
            'volume_musica': 0.5,
            'fullscreen': False,
            'fps_limit': 60,
            'controles': {
                'cima': 'w',
                'baixo': 's',
                'esquerda': 'a',
                'direita': 'd',
                'alternativo_cima': 'up',
                'alternativo_baixo': 'down',
                'alternativo_esquerda': 'left',
                'alternativo_direita': 'right'
            },
            'estatisticas': {
                'jogos_jogados': 0,
                'nivel_maximo_alcancado': 0,
                'tempo_total_jogado': 0,
                'queijos_coletados_total': 0
            }
        }
        self.config = self.load_config()
    
    def load_config(self):
        """Carrega configurações do arquivo ou cria configuração padrão"""
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    loaded_config = json.load(f)
                
                # Mesclar com configuração padrão para garantir que todas as chaves existam
                config = self.default_config.copy()
                self._merge_configs(config, loaded_config)
                return config
            else:
                print("Arquivo de configuração não encontrado, criando configuração padrão")
                return self.default_config.copy()
        except Exception as e:
            print(f"Erro ao carregar configurações: {e}")
            print("Usando configuração padrão")
            return self.default_config.copy()
    
    def _merge_configs(self, base, update):
        """Mescla configurações recursivamente"""
        for key, value in update.items():
            if key in base:
                if isinstance(base[key], dict) and isinstance(value, dict):
                    self._merge_configs(base[key], value)
                else:
                    base[key] = value
    
    def save_config(self):
        """Salva configurações no arquivo"""
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, indent=2, ensure_ascii=False)
            print("✅ Configurações salvas com sucesso")
            return True
        except Exception as e:
            print(f"❌ Erro ao salvar configurações: {e}")
            return False
    
    def get(self, key, default=None):
        """Obtém uma configuração"""
        keys = key.split('.')
        value = self.config
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        return value
    
    def set(self, key, value):
        """Define uma configuração"""
        keys = key.split('.')
        config = self.config
        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]
        config[keys[-1]] = value
    
    def update_statistics(self, **kwargs):
        """Atualiza estatísticas do jogo"""
        for key, value in kwargs.items():
            if key in self.config['estatisticas']:
                if key == 'tempo_total_jogado':
                    self.config['estatisticas'][key] += value
                elif key == 'nivel_maximo_alcancado':
                    self.config['estatisticas'][key] = max(
                        self.config['estatisticas'][key], value
                    )
                else:
                    self.config['estatisticas'][key] += value
    
    def reset_to_defaults(self):
        """Restaura configurações padrão"""
        self.config = self.default_config.copy()
        self.save_config()
    
    def get_display_info(self):
        """Retorna informações úteis sobre as configurações"""
        return {
            'total_games': self.get('estatisticas.jogos_jogados', 0),
            'max_level': self.get('estatisticas.nivel_maximo_alcancado', 0),
            'total_time': self.get('estatisticas.tempo_total_jogado', 0),
            'total_cheese': self.get('estatisticas.queijos_coletados_total', 0),
            'audio_enabled': self.get('efeitos_sonoros', True),
            'music_enabled': self.get('musica', True),
            'graphics_quality': self.get('qualidade_grafica', 'alta')
        }
