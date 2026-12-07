# boot.py
from machine import Pin, I2C, SoftI2C
import network
import time
import eva_lib

# Wi-Fi: credenciais ficam em secrets.py, que NÃO deve ser compartilhada 

try:
    import secrets
    SSID_LIST = secrets.SSID_LIST
except ImportError:
    print("secrets.py não encontrado.")
    SSID_LIST = []

# OLED Setup ----------------------------------------------
eva_lib.limpar_tela()
# OLED Setup ----------------------------------------------

# Network Configurations -----------------------------------
wlan = network.WLAN(network.STA_IF)
wlan.active(True)
wlan.config(dhcp_hostname='EVA')

eva_lib.mostrar_mensagem('Connecting...', '', '')

connected = False
for ssid, password in SSID_LIST:
    wlan.connect(ssid, password)
    for _ in range(20):  # tenta por ~10 segundos
        if wlan.isconnected():
            connected = True
            break
        time.sleep(0.5)
    if connected:
        break

if connected:
    eva_lib.mostrar_mensagem('Connected!', '', '')

    # Start WebRepl --------------------------------------
    try:
        import webrepl
        webrepl.start()
    except Exception as e:
        print("WebREPL não iniciou:", e)
    # Start WebRepl --------------------------------------

    time.sleep(1)
    eva_lib.limpar_tela()

    current_ssid = wlan.config('essid')
    current_ip = wlan.ifconfig()[0]
    ip_parts = current_ip.split(".")
    eva_lib.mostrar_mensagem(
        'Network Configs',
        'SSID:' + current_ssid,
        'IP:' + ip_parts[0] + '.' + ip_parts[1] + '.' + ip_parts[2] + '.' + ip_parts[3]
    )
else:
    mac_address = ':'.join(['{:02X}'.format(x) for x in wlan.config('mac')])
    mac_parts = mac_address.split(":")
    eva_lib.mostrar_mensagem(
        'Network Configs',
        'Not Connected!',
        'MAC:' + mac_parts[0] + ':' + mac_parts[1] + ':' + mac_parts[2] + mac_parts[3] + ':' + mac_parts[4] + ':' + mac_parts[5]
    )

