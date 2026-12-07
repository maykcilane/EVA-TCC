# eva_lib/motor.py
"""
Controle dos motores de passo do robô EVA.

A arquitetura utiliza duas threads persistentes (_thread), uma responsável
por cada motor, que monitoram continuamente os comandos recebidos e
processam movimentos por quantidade de passos ou em modo contínuo, de
forma independente. No ESP32, essas threads são implementadas por meio
de tarefas do FreeRTOS, permitindo a execução de rotinas independentes,
respeitando os limites de recursos do sistema. O acesso às variáveis
compartilhadas é protegido por um mecanismo de sincronização (_lock),
evitando conflitos entre as threads. A geração dos pulsos é realizada
pelos periféricos RMT (hardware), configurados individualmente para
cada motor. Dessa forma, a temporização dos pulsos durante a transmissão
é realizada pelo próprio hardware, enquanto as threads ficam
responsáveis por processar os comandos, configurar direção e velocidade
e iniciar o envio das sequências de pulsos.
"""
import esp32
from machine import Pin
import _thread
import time
import math

from . import config

# -------------------------
# Parâmetros físicos — config.py é a unica fonte.
# -------------------------
PASSOS_POR_VOLTA = config.PASSOS_POR_VOLTA
CIRCUNFERENCIA_CM = config.CIRCUNFERENCIA_RODA
DISTANCIA_ENTRE_RODAS = config.DISTANCIA_ENTRE_RODAS
PASSOS_POR_CM = PASSOS_POR_VOLTA / CIRCUNFERENCIA_CM

# -------------------------
# Hardware: pinos e RMT
# -------------------------
_pin_dir_1 = Pin(config.MOTOR1_DIR, Pin.OUT)
_pin_dir_2 = Pin(config.MOTOR2_DIR, Pin.OUT)

# RMT: criado UMA vez por motor (canais 0 e 1)
_rmt1 = esp32.RMT(0, pin=Pin(config.MOTOR1_STEP), clock_div=80)
_rmt2 = esp32.RMT(1, pin=Pin(config.MOTOR2_STEP), clock_div=80)

_enable_pin = Pin(config.ENABLE, Pin.OUT)
_enable_pin.value(1)  

# -------------------------
# Estado e controle
# -------------------------
_lock = _thread.allocate_lock()

_steps_pending_1 = 0
_steps_pending_2 = 0
_dir_1 = 0
_dir_2 = 0
_vel_us_1 = 1200
_vel_us_2 = 1200

_continuous_1 = False
_continuous_2 = False
_continuous_vel_us_1 = 1200
_continuous_vel_us_2 = 1200

# True enquanto a thread pegou um comando e ainda está entregando os
# pulsos ao RMT. Cobre a janela entre zerar _steps_pending_X e o RMT
# começar a transmitir (sem isso, esta_movendo() poderia dar False
# nesse intervalo).
_enviando_1 = False
_enviando_2 = False

_threads_started = False


# -------------------------
# Utilitários
# -------------------------
def _vel_to_us(vel):
    """Converte velocidade percentual (1-100) em microssegundos high/low."""
    vel = max(1, min(100, int(vel)))
    min_us = 600
    max_us = 2000
    return int(max_us - (vel / 100.0) * (max_us - min_us))


def _write_rmt(rmt_obj, steps, high_us, low_us, start_high=True):
    if steps <= 0:
        return
    start_level = 1 if start_high else 0
    pattern = (high_us, low_us)
    remaining = steps
# Tamanho do lote definido após testes práticos, realizados para
# solucionar problemas de travamento das threads (_thread) durante
# a execução dos movimentos. O valor de 4000 passos foi escolhido
# para permitir que a maioria dos comandos seja enviada em uma única
# chamada de write_pulses(), reduzindo a necessidade de novas
# transmissões e possíveis bloqueios durante sua execução.
    chunk = 4000
    while remaining > 0:
        n = min(remaining, chunk)
        rmt_obj.write_pulses(pattern * n, start_level)
        remaining -= n


# -------------------------
# Threads de motor (uma por motor)
# -------------------------
def _motor1_thread():
    global _steps_pending_1, _dir_1, _vel_us_1, _continuous_1, _continuous_vel_us_1, _enviando_1
    while True:
        if _steps_pending_1 > 0:
            with _lock:
                local_steps = _steps_pending_1
                _steps_pending_1 = 0
                d = _dir_1
                us = _vel_us_1
                _enviando_1 = True
            _pin_dir_1.value(d)
            _enable_pin.value(0)
            _write_rmt(_rmt1, local_steps, us, us, start_high=True)
            _enviando_1 = False
            time.sleep(0.005)
            continue

        if _continuous_1:
            with _lock:
                d = _dir_1
                us = _continuous_vel_us_1
            _pin_dir_1.value(d)
            _enable_pin.value(0)
            _write_rmt(_rmt1, 600, us, us, start_high=True)
            continue

        time.sleep(0.005)


def _motor2_thread():
    global _steps_pending_2, _dir_2, _vel_us_2, _continuous_2, _continuous_vel_us_2, _enviando_2
    while True:
        if _steps_pending_2 > 0:
            with _lock:
                local_steps = _steps_pending_2
                _steps_pending_2 = 0
                d = _dir_2
                us = _vel_us_2
                _enviando_2 = True
            _pin_dir_2.value(d)
            _enable_pin.value(0)
            _write_rmt(_rmt2, local_steps, us, us, start_high=True)
            _enviando_2 = False
            time.sleep(0.005)
            continue

        if _continuous_2:
            with _lock:
                d = _dir_2
                us = _continuous_vel_us_2
            _pin_dir_2.value(d)
            _enable_pin.value(0)
            _write_rmt(_rmt2, 600, us, us, start_high=True)
            continue

        time.sleep(0.005)


def _ensure_threads():
    global _threads_started
    if not _threads_started:
        _thread.start_new_thread(_motor1_thread, ())
        _thread.start_new_thread(_motor2_thread, ())
        _threads_started = True


# -------------------------
# Funções públicas
# -------------------------
def habilitar():
    """Habilita o driver (ENABLE ativo em LOW)."""
    _enable_pin.value(0)


def desabilitar():
    """
    Para tudo e desabilita o driver.
    """
    global _continuous_1, _continuous_2, _steps_pending_1, _steps_pending_2
    with _lock:
        _continuous_1 = False
        _continuous_2 = False
        _steps_pending_1 = 0
        _steps_pending_2 = 0
    _enable_pin.value(1)


def motor1(passos=50, direcao='frente', velocidade=50):
    """Move motor1 uma quantidade de passos ."""
    global _steps_pending_1, _dir_1, _vel_us_1
    d = 0 if direcao == 'frente' else 1
    us = _vel_to_us(velocidade)
    with _lock:
        _dir_1 = d
        _vel_us_1 = us
        _steps_pending_1 = int(passos)
    _ensure_threads()


def motor2(passos=50, direcao='frente', velocidade=50):
    """Move motor2 uma quantidade de passos ."""
    global _steps_pending_2, _dir_2, _vel_us_2
    d = 0 if direcao == 'frente' else 1
    us = _vel_to_us(velocidade)
    with _lock:
        _dir_2 = d
        _vel_us_2 = us
        _steps_pending_2 = int(passos)
    _ensure_threads()


def andar(distancia_cm, velocidade=50, sentido='frente'):
    """
    Move o robô uma distância específica em cm (não bloqueante).

    OBS: cada chamada SUBSTITUI o movimento anterior (comportamento
    unificado com motor1()/motor2(). Se precisar executar movimentos em sequência,
    necessário usar aguardar_parada() entre eles.
    """
    global _dir_1, _dir_2, _vel_us_1, _vel_us_2, _steps_pending_1, _steps_pending_2

    passos = int(round(distancia_cm * PASSOS_POR_CM))
    d = 0 if sentido == 'frente' else 1
    us = _vel_to_us(velocidade)

    with _lock:
        _dir_1 = d
        _dir_2 = d
        _vel_us_1 = us
        _vel_us_2 = us
        _steps_pending_1 = passos
        _steps_pending_2 = passos

    _ensure_threads()


def girar(angulo_graus, velocidade=50, sentido='direita'):
    """
    Gira o robô em torno do próprio eixo (pivô no lugar): as duas
    rodas giram em sentidos opostos, na mesma velocidade.
    """
    global _dir_1, _dir_2, _vel_us_1, _vel_us_2, _steps_pending_1, _steps_pending_2

    arc_cm = math.pi * DISTANCIA_ENTRE_RODAS * (abs(angulo_graus) / 360.0)
    passos = int(round(arc_cm * PASSOS_POR_CM))

    if sentido == 'direita':
        dir_l, dir_r = 0, 1
    else:
        dir_l, dir_r = 1, 0

    us = _vel_to_us(velocidade)
    with _lock:
        _dir_1, _dir_2 = dir_l, dir_r
        _vel_us_1 = _vel_us_2 = us
        _steps_pending_1 = passos
        _steps_pending_2 = passos

    _ensure_threads()


def virar(angulo_graus, velocidade=50, sentido='direita'):
    """Curva com uma roda parada e a outra girando."""
    global _dir_1, _dir_2, _vel_us_1, _vel_us_2, _steps_pending_1, _steps_pending_2

    arc_cm = math.pi * DISTANCIA_ENTRE_RODAS * (abs(angulo_graus) / 360.0)
    passos = int(round(arc_cm * PASSOS_POR_CM))

    with _lock:
        if sentido == 'direita':
            _dir_1 = 0
            _vel_us_1 = _vel_to_us(velocidade)
            _steps_pending_1 = passos
            _steps_pending_2 = 0
        else:
            _dir_2 = 0
            _vel_us_2 = _vel_to_us(velocidade)
            _steps_pending_2 = passos
            _steps_pending_1 = 0

    _ensure_threads()


def andar_continuo(sentido='frente', velocidade=50):
    """Move o robô indefinidamente até parar() ser chamado."""
    global _continuous_1, _continuous_2, _continuous_vel_us_1, _continuous_vel_us_2, _dir_1, _dir_2
    d = 0 if sentido == 'frente' else 1
    us = _vel_to_us(velocidade)
    with _lock:
        _dir_1 = d
        _dir_2 = d
        _continuous_vel_us_1 = us
        _continuous_vel_us_2 = us
        _continuous_1 = True
        _continuous_2 = True
    _ensure_threads()


def parar():
    """Interrompe qualquer movimento contínuo ou pendente."""
    global _continuous_1, _continuous_2, _steps_pending_1, _steps_pending_2
    with _lock:
        _continuous_1 = False
        _continuous_2 = False
        _steps_pending_1 = 0
        _steps_pending_2 = 0
    _enable_pin.value(1)


def esta_movendo():
    """
    True se algum motor ainda tem passos pendentes, está em modo
    contínuo, ou se o RMT ainda está transmitindo pulsos.
    """
    with _lock:
        pendente = bool(_steps_pending_1 or _steps_pending_2 or
                        _continuous_1 or _continuous_2 or
                        _enviando_1 or _enviando_2)
    if pendente:
        return True
    # wait_done() sem timeout retorna na hora: True = canal ocioso.
    return not (_rmt1.wait_done() and _rmt2.wait_done())


def aguardar_parada(timeout_s=None):
    """
    bloqueia até o movimento atual terminar. Útil porque
    andar()/girar()/virar() são não bloqueantes. Criado após problemas com travamentos
    na movimentação do robô.

    timeout_s: tempo máximo de espera em segundos (None = sem limite).
    Retorna True se parou dentro do prazo, False se o timeout venceu.
    """
    inicio = time.ticks_ms()
    while esta_movendo():
        if timeout_s is not None:
            if time.ticks_diff(time.ticks_ms(), inicio) > timeout_s * 1000:
                return False
        time.sleep(0.01)
    return True

