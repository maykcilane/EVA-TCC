from machine import Pin, I2C
from .drivers import ssd1306
from .drivers import tcs34725


# ===============================
# Motores de Passo
# ===============================
MOTOR1_STEP = 19
MOTOR1_DIR  = 18
MOTOR2_STEP = 17
MOTOR2_DIR  = 16
ENABLE      = 13
BOTAO_PIN = 4

PASSOS_POR_VOLTA = 800
CIRCUNFERENCIA_RODA = 20.4  # cm
PASSOS_POR_CM = PASSOS_POR_VOLTA / CIRCUNFERENCIA_RODA
DISTANCIA_ENTRE_RODAS = 20  # cm


# ===============================
# Display OLED
# ===============================
DISPLAY_SDA = 22
DISPLAY_SCL = 21
DISPLAY_LARGURA = 128
DISPLAY_ALTURA = 64

# Barramento I2C principal (para display + sensor esquerdo)
i2c1 = I2C(0, scl=Pin(DISPLAY_SCL), sda=Pin(DISPLAY_SDA))

# Inicialização do display
oled = ssd1306.SSD1306_I2C(DISPLAY_LARGURA, DISPLAY_ALTURA, i2c1)


# ===============================
# Sensores Ultrassônicos
# ===============================
TRIGGER_PIN = 32
ECHO_PIN    = 33


# ===============================
# Sensores de Cor (TCS34725)
# ===============================
# Sensor esquerdo (compartilha o I2C do display)
# Sensor direito em outro barramento
SENSOR_LEFT_SCL = DISPLAY_SCL  # usa o mesmo pino 21
SENSOR_LEFT_SDA = DISPLAY_SDA  # usa o mesmo pino 22

SENSOR_RIGHT_SCL = 25
SENSOR_RIGHT_SDA = 26

# Inicialização dos I2C e sensores
i2c2 = I2C(1, scl=Pin(SENSOR_RIGHT_SCL), sda=Pin(SENSOR_RIGHT_SDA))

sensor_left  = tcs34725.TCS34725(i2c1)
sensor_right = tcs34725.TCS34725(i2c2)

# ===============================
# Sensores IR (Seguidor de Linha)
# ===============================
SENSOR_IR_LEFT_PIN   = 39
SENSOR_IR_CENTER_PIN = 35
SENSOR_IR_RIGHT_PIN  = 34




