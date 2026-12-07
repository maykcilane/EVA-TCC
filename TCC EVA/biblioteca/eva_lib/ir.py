from machine import ADC, Pin
from .config import SENSOR_IR_LEFT_PIN, SENSOR_IR_CENTER_PIN, SENSOR_IR_RIGHT_PIN


# ===============================
# Inicialização dos sensores IR
# ===============================

_sensor_esquerda = ADC(Pin(SENSOR_IR_LEFT_PIN))
_sensor_centro   = ADC(Pin(SENSOR_IR_CENTER_PIN))
_sensor_direita  = ADC(Pin(SENSOR_IR_RIGHT_PIN))

# Usa a faixa completa do ADC (0–4095)
_sensor_esquerda.atten(ADC.ATTN_11DB)
_sensor_centro.atten(ADC.ATTN_11DB)
_sensor_direita.atten(ADC.ATTN_11DB)


# ===============================
# Função auxiliar
# ===============================

def _classificar(valor, threshold):
    """
    Classifica o valor como 'preto' ou 'branco'.
    Quanto menor o valor, mais escuro (preto).
    """
    if valor < threshold:
        return "preto"
    return "branco"


def _para_percentual(valor):
    """
    Converte valor do ADC (0–4095) para percentual (0–100%).
    """
    return round((valor / 4095) * 100, 1)


# ===============================
# Funções principais
# ===============================

def ler_bruto():
    """
    Retorna tupla (esquerda, centro, direita)
    com valores brutos de 0 a 4095.
    """
    return (
        _sensor_esquerda.read(),
        _sensor_centro.read(),
        _sensor_direita.read()
    )


def ler_cor(threshold=2000):
    """
    Retorna se cada sensor está vendo 'preto' ou 'branco'.
    """
    esquerda = _sensor_esquerda.read()
    centro   = _sensor_centro.read()
    direita  = _sensor_direita.read()

    return {
        "esquerda": _classificar(esquerda, threshold),
        "centro":   _classificar(centro, threshold),
        "direita":  _classificar(direita, threshold)
    }


def ler_sensor_individual(sensor, threshold=2000):
    """
    Lê apenas um sensor e retorna 'preto' ou 'branco'.
    """
    if sensor == "esquerda":
        valor = _sensor_esquerda.read()
    elif sensor == "centro":
        valor = _sensor_centro.read()
    elif sensor == "direita":
        valor = _sensor_direita.read()
    else:
        raise ValueError("sensor deve ser: 'esquerda', 'centro' ou 'direita'.")

    return _classificar(valor, threshold)


# ===============================
# NOVA FUNÇÃO — Percentual
# ===============================


def ler_percentual(sensor=None):

    e = _sensor_esquerda.read()
    c = _sensor_centro.read()
    d = _sensor_direita.read()

    # Se usuário pediu apenas 1 sensor
    if sensor is not None:
        if sensor == "esquerda":
            return _para_percentual(e)
        elif sensor == "centro":
            return _para_percentual(c)
        elif sensor == "direita":
            return _para_percentual(d)
        else:
            raise ValueError("sensor deve ser: 'esquerda', 'centro' ou 'direita'.")

    # Se o usuário não especificou sensor → retorna todos
    return {
        "esquerda": _para_percentual(e),
        "centro":   _para_percentual(c),
        "direita":  _para_percentual(d)
    }


