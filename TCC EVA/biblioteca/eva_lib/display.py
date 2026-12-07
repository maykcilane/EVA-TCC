from .config import oled  # display já inicializado


def mostrar_mensagem(titulo, linha1="", linha2=""):
    """
    Mostra título e duas linhas no display OLED.
    """
    oled.fill(0)
    oled.text(str(titulo), 0, 0)
    oled.text(str(linha1), 0, 16)
    oled.text(str(linha2), 0, 32)
    oled.show()


def limpar_tela():
    """
    Limpa o display.
    """
    oled.fill(0)
    oled.show()


def mostrar_numero(numero):
    """Mostra o valor numérico centralizado no display OLED."""
    oled.fill(0)
    texto = str(numero)
    x = 64 - (len(texto) * 8 // 2)
    y = 28
    oled.text(texto, x, y)
    oled.show()

