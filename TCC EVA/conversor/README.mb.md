# Conversor Open Roberta → EVA

Ferramenta que transforma um programa feito em blocos no **Open Roberta Lab** (robô **SPIKE**) em código Python para o robô **EVA**, usando a [`eva_lib`](../biblioteca/README.md).

O conversor é um único arquivo, `conversor_openroberta_eva.html`. Ele abre em qualquer navegador e **funciona sem internet**, sem instalar nada.

---

## Como usar

### 1. Crie o programa no Open Roberta Lab

1. Acesse [lab.open-roberta.org](https://lab.open-roberta.org).
2. Escolha o robô **SPIKE Prime**.
3. Monte o programa com os blocos normalmente.

### 2. Copie o código gerado

1. Abra a aba **Source Code View** (ícone `<>`), onde o Open Roberta mostra o código Python do programa.
2. Selecione **todo** o código (`Ctrl+A`) e copie (`Ctrl+C`).

> Copie o código inteiro, inclusive o começo. O conversor usa a parte de configuração dos motores e sensores para entender o programa.

### 3. Converta

1. Abra o `conversor_openroberta_eva.html` no navegador (duplo clique no arquivo).
2. Cole o código no painel da esquerda, **Código do Open Roberta**. A conversão acontece sozinha (ou clique em **Converter**).
3. O resultado aparece no painel da direita, **Código para a EVA**.
4. Leia os avisos que aparecem abaixo dos painéis:

   | Aviso | Significado |
   |---|---|
   | **Atenção** | Linhas sem equivalente na EVA. Elas ficam marcadas em vermelho com `# NAO CONVERTIDO` e não fazem nada no robô |
   | **Cuidado** | Conversões aproximadas: confira no robô se o comportamento ficou como esperado |
   | **Nota** | Explicações sobre como algo foi convertido |

5. Clique em **Copiar**. Se preferir salvar como arquivo, escreva o nome no campo ao lado e clique em **Baixar**.

### 4. Coloque o programa no robô

O robô precisa estar com a `eva_lib` instalada (veja o [README da biblioteca](../biblioteca/README.md)). Depois, escolha uma das opções:

- **No `main.py`:** cole o código convertido no `main.py` e envie para a ESP32. O programa roda sozinho toda vez que o robô liga. Para rodar na hora, digite no Shell do Thonny: `exec(open('main.py').read())`
- **Em um arquivo novo** (ex.: `programa.py`): crie o arquivo, cole o código e envie para a ESP32. Para rodar, digite no Shell do Thonny: `exec(open('programa.py').read())`

O envio pode ser feito pelo cabo USB ou sem cabo, pelo WebREPL.

---

## Exemplo

O botão **Exemplo** do conversor carrega este programa: andar 10 cm com velocidade 30 %.

Código do Open Roberta (trecho principal):

```python
def run():
    drive_straight(30,10)
```

Código convertido para a EVA:

```python
# Convertido do Open Roberta para a eva_lib
from eva_lib import *

andar(10, velocidade=30)
aguardar_parada()
```

---

## O que vira o quê

| Bloco no Open Roberta | Na eva_lib |
|---|---|
| Andar X cm com velocidade V % | `andar(X, velocidade=V)` + `aguardar_parada()` |
| Velocidade ou distância negativa | `sentido="tras"` |
| Girar X graus | `girar(X, sentido="direita"/"esquerda")` + `aguardar_parada()` |
| Andar sem distância | Dentro de um laço: `andar(1, ...)` + `aguardar_parada()` (anda de 1 em 1 cm conferindo os sensores). Fora de laço: `andar_continuo()` |
| Parar | `parar()` |
| Esperar X ms | `time.sleep_ms(X)` |
| Mostrar texto / número | `mostrar_mensagem(...)` / `mostrar_numero(...)` |
| Distância do ultrassom (cm / mm) | `ler_distancia_cm()` / `ler_distancia_mm()` |
| Cor comparada com preto ou branco | `ler_cor()["centro"]` (sensor IR de linha) |
| Cor comparada com vermelho, verde ou azul | `coloracao()["cor"]` (média dos 2 sensores de cor) |
| Luz refletida | `ler_percentual("centro")` |
| Luz ambiente | `luminosidade()` (em lux, não em %) |
| Botão do hub / sensor de toque | `botao_apertado()` |
| Variáveis `___nome` | `nome` |
| Repetir N vezes | `for ... in range(N)` |

**Por que o `aguardar_parada()`?** No Open Roberta, cada movimento termina antes do próximo bloco começar. Na `eva_lib` os movimentos não esperam, então o conversor coloca `aguardar_parada()` depois de cada um para manter o mesmo comportamento.

### Sem equivalente na EVA

Ficam marcados com `# NAO CONVERTIDO`:

- som, luzes e ícones do hub;
- mover um motor sozinho (`run_angle`, etc.);
- curva com raio e "andar fazendo curva";
- cores que a EVA não reconhece (amarelo, laranja, ciano, etc.).

A calibração de cores do sensor LEGO e as medidas do robô no Open Roberta (diâmetro da roda e distância entre rodas) são ignoradas: a EVA usa os valores do `eva_lib/config.py`.

---

## Limitações

- O conversor foi feito para o código que o Open Roberta gera para o **SPIKE**. Código escrito à mão ou de outros robôs pode não converter corretamente.
- A conversão não substitui o teste no robô: depois de converter, confira os avisos e rode o programa para verificar se o comportamento é o esperado.
