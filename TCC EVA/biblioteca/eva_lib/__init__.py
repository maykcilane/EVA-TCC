# eva_lib/__init__.py
from .motor import (
    andar, motor1, motor2, habilitar, desabilitar,
    andar_continuo, parar, girar, virar,
    esta_movendo, aguardar_parada,  
)
from .display import mostrar_mensagem, mostrar_numero, limpar_tela
from .ultrassom import ler_distancia_mm, ler_distancia_cm
from .cor import (
    ler_rgb_left, ler_rgb_right, ler_luz_left, ler_luz_right,
    ler_cor_left, ler_cor_right, coloracao, luminosidade,
    ligar_leds, desligar_leds,
)
from .ir import ler_bruto, ler_cor, ler_sensor_individual, ler_percentual
from .botao import botao_apertado, botao_foi_apertado, esperar_botao


print("EVA Library carregada com sucesso!")

