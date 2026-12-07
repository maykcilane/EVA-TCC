# EVA — Robô educacional com ESP32

Este repositório reúne o trabalho de conclusão de curso sobre o robô educacional **EVA**:

1. **Biblioteca `eva_lib`**: biblioteca em MicroPython que controla o robô (motores de passo, display, sensores e botão).
2. **Conversor Open Roberta → EVA**: transforma programas feitos em blocos no Open Roberta Lab em código para a `eva_lib`.
3. **Testes no robô físico**: códigos usados para validar a biblioteca no robô.

**Autora:** Maykcilane Fernandes Miguel
**Trabalho de Conclusão de Curso:** Engenharia elétrica — Ifes Campus Guarapari, 2026

---

## Como as partes se ligam

```mermaid
flowchart LR
    A["Open Roberta Lab<br/>(blocos, robô SPIKE)"] -->|Source Code View| B["Código Python<br/>gerado"]
    B --> C["Conversor<br/>Open Roberta → EVA"]
    C --> D["main.py<br/>com a eva_lib"]
    D -->|"Thonny (cabo ou WebREPL)"| E["Robô EVA<br/>(ESP32)"]
```

O aluno programa em blocos no Open Roberta, o conversor traduz o código para a `eva_lib`, e o programa é enviado para o robô pelo Thonny.

---

## Estrutura do repositório

```
├── README.md            ← este arquivo
├── biblioteca/          ← tudo que vai para a ESP32
│   ├── README.md
│   ├── boot.py
│   ├── main.py
│   ├── secrets.py
│   ├── webrepl_cfg.py
│   └── eva_lib/
├── conversor/           ← roda no navegador do computador
│   ├── README.md
│   └── conversor_openroberta_eva.html
└── testes/              ← validação no robô físico
```

| Parte | Documentação |
|---|---|
| Biblioteca `eva_lib` (instalação, Wi‑Fi, WebREPL, funções) | [biblioteca/README.md](biblioteca/README.md) |
| Conversor Open Roberta → EVA | [conversor/README.md](conversor/README.md) |
| Testes no robô físico | [testes/README.md](testes/README.md) |

---

## Começando

1. **Prepare o robô:** instale o MicroPython e a `eva_lib` na ESP32 e configure o Wi‑Fi ([biblioteca/README.md](biblioteca/README.md)).

   **Atenção:** o Wi‑Fi só funciona com um firmware MicroPython específico: **Generic ESP32 module with OTA** (firmware ESP32_GENERIC, variante OTA). Ele está em [micropython.org/download/esp32](https://micropython.org/download/esp32/), na seção "Support for OTA". Grave esse firmware na ESP32, não uma versão qualquer do MicroPython: com outro firmware, o Wi‑Fi e o envio sem cabo pelo WebREPL não funcionam. Para conferir, conecte pelo Thonny: o Shell mostra `Generic ESP32 module with OTA with ESP32` na linha de abertura.

2. **Programe em blocos:** crie o programa no [Open Roberta Lab](https://lab.open-roberta.org) com o robô **SPIKE Prime**.
3. **Converta:** copie o código da aba **Source Code View**, cole no conversor e copie o resultado ([conversor/README.md](conversor/README.md)).
4. **Envie para o robô:** cole o código convertido no `main.py` (ou em um arquivo novo) e envie pelo Thonny. Para rodar, digite no Shell do Thonny: `exec(open('main.py').read())`
