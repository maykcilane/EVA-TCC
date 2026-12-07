from machine import Pin
import time

from .config import BOTAO_PIN

_DEBOUNCE_MS = 200   # tempo para ignorar o "quique" do contato

_botao = Pin(BOTAO_PIN, Pin.IN, Pin.PULL_UP)

_clicou = False
_ultima_mudanca = time.ticks_ms()


def _ao_mudar(pino):

    global _clicou, _ultima_mudanca
    agora = time.ticks_ms()
    estava_parado = time.ticks_diff(agora, _ultima_mudanca) > _DEBOUNCE_MS
    _ultima_mudanca = agora
    if estava_parado and pino.value() == 0:
        _clicou = True


_botao.irq(trigger=Pin.IRQ_FALLING | Pin.IRQ_RISING, handler=_ao_mudar)


def botao_apertado():
    
    return _botao.value() == 0


def botao_foi_apertado():
    
    global _clicou
    if _clicou:
        _clicou = False
        return True
    return False


def esperar_botao():
    """Para o programa até o botão ser apertado e solto."""
    global _clicou
    while not botao_apertado():
        time.sleep_ms(20)
    while botao_apertado():
        time.sleep_ms(20)
    time.sleep_ms(_DEBOUNCE_MS)   
    _clicou = False               # este clique já foi usado aqui
