# EVA — eva_lib

Biblioteca em **MicroPython** para o robô educacional **EVA**, baseado em **ESP32**.
Ela reúne em funções simples, em português, o controle de:

- 2 motores de passo (andar, girar, virar, modo contínuo)
- display OLED SSD1306 (128x64)
- sensor ultrassônico de distância
- 2 sensores de cor TCS34725
- 3 sensores IR para seguir linha
- botão de usuário

O `boot.py` conecta o robô ao Wi‑Fi e liga o **WebREPL**, para enviar código pelo Thonny **sem cabo**.

Apesar de ter sido feita para o EVA, a biblioteca **pode ser usada em qualquer outro robô** com motores de passo, esse display e sensores parecidos: basta atualizar no `eva_lib/config.py` as ligações (pinos) e as características físicas do robô. Veja [Usando a eva_lib em outro robô](#usando-a-eva_lib-em-outro-robô).

---

## Estrutura do projeto

Os arquivos vão para a raiz da ESP32 exatamente nesta estrutura:

```
/
├── boot.py               # conecta no Wi-Fi, liga o WebREPL e mostra o IP no display
├── main.py               # SEU programa (roda depois do boot.py)
├── secrets.py            # rede e senha do Wi-Fi
├── webrepl_cfg.py        # senha do WebREPL
└── eva_lib/
    ├── __init__.py       # exporta todas as funções da biblioteca
    ├── config.py         # pinos e parâmetros físicos do robô
    ├── motor.py
    ├── display.py
    ├── ultrassom.py
    ├── cor.py
    ├── ir.py
    ├── botao.py
    └── drivers/
        ├── ssd1306.py
        └── tcs34725.py
```

---

## Pinagem (ESP32)

Toda a pinagem fica em `eva_lib/config.py`.

| Componente | Pinos |
|---|---|
| Motor 1 (esquerdo) | STEP 19, DIR 18 |
| Motor 2 (direito) | STEP 17, DIR 16 |
| ENABLE dos drivers | 13 (ativo em LOW) |
| Display OLED SSD1306 (I2C 0) | SDA 22, SCL 21 |
| Sensor de cor esquerdo (I2C 0, mesmo barramento do display) | SDA 22, SCL 21 |
| Sensor de cor direito (I2C 1) | SDA 26, SCL 25 |
| LEDs dos sensores de cor | 23 e 27 |
| Ultrassom | TRIG 32, ECHO 33 |
| IR seguidor de linha | esquerda 39, centro 35, direita 34 |
| Botão (pull-up interno) | 4 |

Parâmetros físicos (ajuste no `config.py` se mudar roda ou chassi):

| Parâmetro | Valor |
|---|---|
| Passos por volta | 800 |
| Circunferência da roda | 20,4 cm |
| Distância entre as rodas | 20 cm |

---

## Usando a eva_lib em outro robô

A biblioteca não depende do chassi do EVA. Ela funciona em qualquer robô de duas rodas com ESP32 que use componentes compatíveis:

| Componente | Compatível com |
|---|---|
| Motores | Motores de passo com driver de entradas STEP / DIR / ENABLE (ex.: A4988, DRV8825, TMC2208) |
| Display | OLED SSD1306 por I2C |
| Distância | Sensor ultrassônico com TRIG / ECHO (ex.: HC-SR04) |
| Cor | TCS34725 por I2C |
| Seguidor de linha | Sensores IR com saída analógica |
| Botão | Qualquer botão ligado entre o pino e o GND |

Para adaptar, **todo o ajuste fica no arquivo `eva_lib/config.py`**. Nenhum outro arquivo da biblioteca precisa ser alterado.

**1. Ligações (pinos):** troque os números dos pinos de motores, display, sensores e botão conforme a montagem do novo robô.

**2. Características físicas (layout do robô):**

| Constante | O que colocar |
|---|---|
| `PASSOS_POR_VOLTA` | Passos do motor × microstepping do driver. Ex.: motor de 200 passos com driver em 1/4 → `800` |
| `CIRCUNFERENCIA_RODA` | Circunferência da roda em cm (π × diâmetro) |
| `DISTANCIA_ENTRE_RODAS` | Distância entre os centros das duas rodas, em cm |
| `DISPLAY_LARGURA` / `DISPLAY_ALTURA` | Resolução do display (ex.: 128 × 64 ou 128 × 32) |

Com esses valores corretos, `andar()`, `girar()` e `virar()` passam a converter cm e graus em passos para o novo robô automaticamente.

**Dicas:**

- O `config.py` inicializa o display e os dois sensores de cor quando a biblioteca é importada. Se o novo robô **não tiver** algum desses componentes, remova (ou comente) a inicialização dele no `config.py` e as importações correspondentes no `eva_lib/__init__.py`.
- Para conferir a calibração, mande `andar(50)` e meça com uma trena; depois `girar(360)` e veja se o robô volta à posição inicial. Se errar, ajuste `CIRCUNFERENCIA_RODA` (distância) e `DISTANCIA_ENTRE_RODAS` (giro).
- Se um motor andar ao contrário, inverta os fios de uma das bobinas no driver ou ajuste a direção no código.

---

## Instalação (primeira vez, pelo cabo USB)

1. Instale o [Thonny](https://thonny.org).
2. Grave na ESP32 o firmware **Generic ESP32 module with OTA**. É com ele que o Wi‑Fi e o WebREPL funcionam: não use uma versão qualquer do MicroPython.
   - Baixe o arquivo `.bin` em [micropython.org/download/esp32](https://micropython.org/download/esp32/), na seção **Support for OTA** (firmware ESP32_GENERIC, variante OTA).
   - No Thonny, abra **Ferramentas → Opções → Interpretador → Instalar ou atualizar MicroPython**, escolha a porta USB e selecione o arquivo `.bin` baixado como imagem local (menu **≡** da janela).
   - Para conferir: ao conectar, o Shell do Thonny mostra `Generic ESP32 module with OTA with ESP32` na linha de abertura.
3. Ainda em **Executar → Configurar interpretador...**, escolha **MicroPython (ESP32)** e a porta USB do robô.
4. Preencha o `secrets.py` (veja a próxima seção).
5. Abra **Exibir → Arquivos**, selecione os arquivos e a pasta `eva_lib` no painel do computador, clique com o botão direito e escolha **Enviar para /**.
6. Reinicie a placa (botão EN ou `Ctrl+D` no Shell do Thonny).

---

## Configurando o Wi‑Fi

1. Abra o `secrets.py` e preencha com o nome e a senha da **mesma rede Wi‑Fi em que o computador está conectado**:

   ```python
   SSID_LIST = [
       ("nome_da_rede", "senha_da_rede"),
   ]
   ```

   Você pode colocar mais de uma rede. O robô tenta cada uma, na ordem, por cerca de 10 segundos.

2. Envie o `secrets.py` para a ESP32 e reinicie.

O display mostra:

- `Connecting...` → `Connected!` → **Network Configs** com o **SSID** e o **IP** do robô. Anote o IP.
- Se não conectar: `Not Connected!`.

> A ESP32 só conecta em redes **2,4 GHz**. Redes só 5 GHz não aparecem para ela.

---

## Conectando pelo WebREPL (sem cabo)

Depois que o robô mostrar o IP no display:

1. No Thonny, vá em **Executar → Configurar interpretador...**
2. Em interpretador, escolha **MicroPython (ESP32)**.
3. Em **Porta ou WebREPL**, escolha a opção **`< WebREPL >`**.
4. Em **URL**, coloque o IP que aparece no display do robô seguido da porta `:8266/`:

   ```
   ws://IP_DO_ROBO:8266/
   ```

   Exemplo: `ws://192.168.0.105:8266/`

5. Em **Senha**, coloque a senha que está no arquivo `webrepl_cfg.py` (o valor de `PASS`).
6. Clique em **OK**. O Shell do Thonny deve mostrar o prompt `>>>`. Daí em diante dá para rodar e enviar arquivos normalmente, sem cabo.

### Se não conectar

| Problema | O que verificar |
|---|---|
| Display mostra `Not Connected!` | Nome/senha no `secrets.py`, rede 2,4 GHz, rede que exige cadastro de MAC |
| Wi‑Fi ou WebREPL não funcionam de jeito nenhum | Firmware errado: o Shell do Thonny precisa mostrar `Generic ESP32 module with OTA` ao conectar |
| Thonny não conecta | Computador e robô na **mesma rede**; redes de visitante/escola às vezes isolam os aparelhos entre si |
| Funcionava e parou | O IP pode mudar a cada reinício: confira de novo no display |
| Senha recusada | `PASS` do `webrepl_cfg.py` precisa ter de 4 a 9 caracteres |
| "Já existe uma conexão" | O WebREPL aceita **uma** conexão por vez: feche outra aba/Thonny conectado |

Para ver o MAC completo do robô (útil em redes que exigem cadastro), rode no Shell:

```python
import network, ubinascii
print(ubinascii.hexlify(network.WLAN().config('mac'), ':').decode())
```

---

## Primeiro programa

Escreva no `main.py`:

```python
import eva_lib as eva

eva.mostrar_mensagem("EVA", "Aperte o botao")
eva.esperar_botao()

eva.andar(20)                     # 20 cm para frente
eva.aguardar_parada()

eva.girar(90, sentido='esquerda') # gira 90 graus no lugar
eva.aguardar_parada()

d = eva.ler_distancia_cm()
eva.mostrar_mensagem("Distancia", str(d) + " cm")
```

Envie o `main.py` para a ESP32 e, para rodar, digite no Shell do Thonny:

```python
exec(open('main.py').read())
```

O `main.py` também roda sozinho toda vez que o robô liga.

> **Importante:** `andar()`, `girar()`, `virar()`, `motor1()` e `motor2()` **não bloqueiam**: o programa segue enquanto o robô se move. Use `aguardar_parada()` entre um movimento e outro.

> O display mostra até **16 caracteres por linha** e **não mostra acentos**.

---

## Referência das funções

Todas são acessadas por `import eva_lib as eva`.

### Movimento

`velocidade` vai de 1 a 100.

| Função | Descrição |
|---|---|
| `andar(distancia_cm, velocidade=50, sentido='frente')` | Anda a distância em cm. `sentido`: `'frente'` ou `'tras'` |
| `girar(angulo_graus, velocidade=50, sentido='direita')` | Gira no próprio eixo (rodas em sentidos opostos). `sentido`: `'direita'` ou `'esquerda'` |
| `virar(angulo_graus, velocidade=50, sentido='direita')` | Faz curva com uma roda parada e a outra girando |
| `andar_continuo(sentido='frente', velocidade=50)` | Anda sem parar até chamar `parar()` |
| `motor1(passos=50, direcao='frente', velocidade=50)` | Move só o motor 1 |
| `motor2(passos=50, direcao='frente', velocidade=50)` | Move só o motor 2 |
| `parar()` | Interrompe o movimento e desliga os drivers |
| `habilitar()` / `desabilitar()` | Liga / desliga os drivers dos motores |
| `esta_movendo()` | `True` enquanto algum motor está se movendo |
| `aguardar_parada(timeout_s=None)` | Espera o movimento terminar. Retorna `False` se o tempo limite acabar |

### Display

| Função | Descrição |
|---|---|
| `mostrar_mensagem(titulo, linha1="", linha2="")` | Mostra um título e até duas linhas |
| `mostrar_numero(numero)` | Mostra um número centralizado |
| `limpar_tela()` | Apaga o display |

### Ultrassom

| Função | Descrição |
|---|---|
| `ler_distancia_cm()` | Distância em centímetros |
| `ler_distancia_mm()` | Distância em milímetros |

### Sensores de cor (TCS34725)

| Função | Descrição |
|---|---|
| `ler_cor_left()` / `ler_cor_right()` | `'vermelho'`, `'verde'` ou `'azul'` |
| `ler_rgb_left()` / `ler_rgb_right()` | Tupla `(r, g, b)` de 0 a 255 |
| `ler_luz_left()` / `ler_luz_right()` | Luminosidade aproximada |
| `coloracao()` | Dicionário com a cor predominante e o RGB médio dos dois sensores: `{"cor": "vermelho", "rgb": (r, g, b)}`. Ex.: `coloracao()["cor"]` |
| `luminosidade()` | Luminosidade média dos dois sensores |
| `ligar_leds()` / `desligar_leds()` | Liga / desliga os LEDs dos sensores |

### Sensores IR (seguidor de linha)

| Função | Descrição |
|---|---|
| `ler_bruto()` | Tupla `(esquerda, centro, direita)` de 0 a 4095 |
| `ler_cor(threshold=2000)` | Dicionário com `'preto'` ou `'branco'` para cada sensor |
| `ler_sensor_individual(sensor, threshold=2000)` | `'preto'` ou `'branco'` para `'esquerda'`, `'centro'` ou `'direita'` |
| `ler_percentual(sensor=None)` | Leitura de 0 a 100 %; sem `sensor`, devolve os três |

O valor de `threshold` depende da superfície e da iluminação: use `ler_bruto()` em cima da linha e fora dela para calibrar.

### Botão

| Função | Descrição |
|---|---|
| `botao_apertado()` | `True` enquanto o botão está pressionado |
| `botao_foi_apertado()` | `True` uma vez para cada clique (desde a última consulta) |
| `esperar_botao()` | Para o programa até o botão ser apertado e solto |

---

## Segurança

- Depois de preencher o `secrets.py` com a senha real do Wi‑Fi, **não faça commit dele**: no repositório ele deve ficar só com os valores de exemplo.
- A senha padrão do WebREPL (`webrepl_cfg.py`) é pública neste repositório. **Troque o valor de `PASS`** (4 a 9 caracteres) antes de usar o robô em uma rede compartilhada, senão qualquer pessoa na mesma rede consegue acessar a placa.
