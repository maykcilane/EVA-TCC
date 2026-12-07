# eva_lib/ultrassom.py
from machine import Pin, time_pulse_us
from utime import sleep_us
from .config import TRIGGER_PIN, ECHO_PIN

_trigger = Pin(TRIGGER_PIN, mode=Pin.OUT)
_trigger.value(0)
_echo = Pin(ECHO_PIN, mode=Pin.IN)

_echo_timeout_us = 500 * 2 * 30  # valor padrão
_MAX_RANGE_CM = 500


def _send_pulse_and_wait():
    """
    Envia pulso para o sensor e retorna o tempo de eco em microssegundos.
    Sem eco / fora de alcance -> retorna o tempo equivalente a
    _MAX_RANGE_CM (comportamento único e previsível).
    """
    _trigger.value(0)
    sleep_us(5)
    _trigger.value(1)
    sleep_us(10)
    _trigger.value(0)
    try:
        pulse_time = time_pulse_us(_echo, 1, _echo_timeout_us)
    except OSError as ex:
        if ex.args[0] == 110:  # ETIMEDOUT
            return int(_MAX_RANGE_CM * 29.1)
        raise
    if pulse_time < 0:
        return int(_MAX_RANGE_CM * 29.1)
    return pulse_time


def ler_distancia_mm():
    """Retorna a distância em milímetros (float, 2 casas decimais)."""
    pulse_time = _send_pulse_and_wait()
    # Antes usava "//" (divisão inteira), que descartava as casas
    # decimais mesmo com round(mm, 2) na sequência.
    mm = pulse_time * 100 / 582
    return round(mm, 2)


def ler_distancia_cm():
    """Retorna a distância em centímetros (float, 2 casas decimais)."""
    pulse_time = _send_pulse_and_wait()
    cms = (pulse_time / 2) / 29.1
    return round(cms, 2)

