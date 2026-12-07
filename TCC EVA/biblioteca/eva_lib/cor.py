from .config import sensor_left, sensor_right 
from machine import Pin
import time

# ===========================
# LEDs dos sensores
# ===========================
led_1 = Pin(23, Pin.OUT)
led_2 = Pin(27, Pin.OUT)


# ===========================
# Funções internas
# ===========================
def ligar_leds():
    led_1.on()
    led_2.on()
    time.sleep(5)  # aguarda iluminação estabilizar

def desligar_leds():
    led_1.off()
    led_2.off()


def _ler_rgb(sensor):
    """Retorna os valores RGB normalizados (0–255) com LEDs ligados."""
    led_1.on()
    led_2.on()
    try:
        r, g, b, c = sensor.read(raw=True)
        if c == 0:
            return (0, 0, 0)
        red = int((r / c) * 255)
        green = int((g / c) * 255)
        blue = int((b / c) * 255)
        return (red, green, blue)
    finally:
        desligar_leds()


def _ler_luz(sensor):
    """Retorna luminosidade (lux aproximado) com LEDs ligados."""
    led_1.on()
    led_2.on()
    try:
        _, lux = sensor.read()
        return lux
    finally:
        desligar_leds()


def _ler_cor(sensor):
    """Identifica somente: vermelho, verde ou azul."""
    r, g, b = _ler_rgb(sensor)

    if r > g and r > b:
        return "vermelho"
    elif g > r and g > b:
        return "verde"
    elif b > r and b > g:
        return "azul"
    else:
        # Se nenhuma cor predominou, escolhe a maior mesmo assim
        # (evita retornar indefinida)
        if r >= g and r >= b:
            return "vermelho"
        elif g >= r and g >= b:
            return "verde"
        else:
            return "azul"


# ===========================
# Funções específicas
# ===========================
def ler_rgb_left():
    return _ler_rgb(sensor_left)

def ler_rgb_right():
    return _ler_rgb(sensor_right)

def ler_luz_left():
    return _ler_luz(sensor_left)

def ler_luz_right():
    return _ler_luz(sensor_right)

def ler_cor_left():
    return _ler_cor(sensor_left)

def ler_cor_right():
    return _ler_cor(sensor_right)


# ===========================
# Funções combinadas
# ===========================
def coloracao():
    """Retorna cor predominante (somente R/G/B) e RGB médio."""
    r1, g1, b1 = ler_rgb_left()
    r2, g2, b2 = ler_rgb_right()

    r_med = (r1 + r2) // 2
    g_med = (g1 + g2) // 2
    b_med = (b1 + b2) // 2

    if r_med > g_med and r_med > b_med:
        cor_pred = "vermelho"
    elif g_med > r_med and g_med > b_med:
        cor_pred = "verde"
    else:
        cor_pred = "azul"

    return {cor_pred}


def luminosidade():
    """Retorna a luminosidade média (lux) dos dois sensores."""
    lux1 = ler_luz_left()
    lux2 = ler_luz_right()
    return (lux1 + lux2) / 2


