# Testes no robô EVA

Estes testes validaram a `eva_lib` e o conversor Open Roberta → EVA no robô físico. Os programas foram extraídos das aulas do projeto de extensão **Meninas/Jovens Programadores** do Ifes Campus Guarapari.

Todos os testes foram gravados em vídeo, e as conversões têm print da tela do conversor.

---

## Como os testes foram feitos

1. O programa foi criado em blocos no **Open Roberta Lab** (robô SPIKE), como nas aulas do projeto.
2. O código gerado foi convertido com o [conversor Open Roberta → EVA](../conversor/README.md).
3. O código convertido foi enviado para o robô EVA e executado.
4. Alguns programas passaram por ajustes depois da conversão para funcionar como deveriam.

Os **seguidores de linha** `TESTE7.1`, `teste8`, `linha1_0.6`, `seguidor_2_1` e `seguidor_linha_desvio` foram escritos direto com a `eva_lib`, sem passar pelo conversor. Eles poderiam ter sido convertidos; foram escritos à mão apenas para dar andamento ao projeto.

---

## Lista de testes

| Arquivo | O que testa | Funções da eva_lib | Origem | Evidências |
|---|---|---|---|---|
| `TESTE1.py` | Botão e display: mostra no display se o botão está pressionado ou não | `botao_apertado()`, `mostrar_mensagem()` | Convertido | Vídeo + print |
| `TESTE2.py` | Andar sem parar (bloco "andar" sem distância dentro de um laço) | `andar()`, `aguardar_parada()` | Convertido | Vídeo + print |
| `TESTE2.1.py` | Andar 15 cm, repetidamente | `andar()`, `aguardar_parada()` | Convertido | Vídeo + print |
| `TESTE_2.3.py` | Andar 15 cm uma vez (conferir a distância) | `andar()`, `aguardar_parada()` | Convertido | Vídeo + print |
| `teste_3.py` | Girar 180° para a direita, repetidamente | `girar()`, `aguardar_parada()` | Convertido | Vídeo + print |
| `TESTE4.py` | Sequência de movimentos: andar 10 cm, girar 180°, andar 10 cm (vai e volta) | `andar()`, `girar()`, `aguardar_parada()` | Convertido | Vídeo + print |
| `teste5.py` | Leitura de luz refletida do sensor IR do centro, mostrada no display. As cores calibradas do sensor LEGO ficam marcadas como `# NAO CONVERTIDO` | `ler_percentual()`, `mostrar_mensagem()` | Convertido | Vídeo + print |
| `TESTE6.py` | Desviar de obstáculo: anda até achar algo a menos de 15 cm, contorna e segue; para com o botão | `ler_distancia_cm()`, `andar()`, `girar()`, `botao_apertado()`, `parar()` | Convertido | Vídeo + print |
| `TESTE7.py` | Seguidor de linha com 1 sensor: anda 1 cm e gira 5° para um lado ou para o outro, conforme vê branco ou preto | `ler_cor()`, `andar()`, `girar()`, `botao_apertado()` | Convertido | Vídeo + print |
| `TESTE7.1.py` | Seguidor de linha com 1 sensor e curva suave (uma roda mais rápida que a outra) | `ler_cor()`, `motor1()`, `motor2()`, `botao_apertado()` | Escrito à mão | Vídeo |
| `teste8.py` | Mesmo código do `TESTE7.1` | `ler_cor()`, `motor1()`, `motor2()`, `botao_apertado()` | Escrito à mão | Vídeo |
| `linha1_0.6.py` | Seguidor de linha proporcional com 3 sensores, ganho KP = 0,6 | `ler_percentual()`, `motor1()`, `motor2()`, `botao_foi_apertado()` | Escrito à mão | Vídeo |
| `seguidor_2_1.py` | Seguidor de linha proporcional com 3 sensores, ganho KP = 1 | `ler_percentual()`, `motor1()`, `motor2()`, `botao_foi_apertado()` | Escrito à mão | Vídeo |
| `seguidor_linha_desvio.py` | Seguidor de linha proporcional com desvio de obstáculo: com um objeto a menos de 10 cm, para, contorna e volta para a linha. Teste final, usado no vídeo de demonstração | `ler_percentual()`, `ler_distancia_cm()`, `motor1()`, `motor2()`, `andar()`, `girar()`, `parar()`, `mostrar_mensagem()`, `botao_foi_apertado()` | Escrito à mão | Vídeo |

---

## Seguidores de linha

Foram testadas três formas de seguir a linha, da mais simples para a mais suave:

| Teste | Sensores | Como corrige |
|---|---|---|
| `TESTE7` | 1 (centro) | Para a cada 1 cm e gira 5° para a direita (no branco) ou para a esquerda (no preto) |
| `TESTE7.1` / `teste8` | 1 (centro) | Não para: faz curva mudando a velocidade das rodas (40 e 15). Limiar do preto: 1000 no ADC (`ler_cor(1000)`) |
| `linha1_0.6` / `seguidor_2_1` | 3 | Correção proporcional ao erro: `correcao = KP × (direita − esquerda)`. Se perder a linha, gira para o último lado em que a viu |

Nos seguidores proporcionais, os parâmetros ficam no começo do arquivo:

| Parâmetro | Valor | Significado |
|---|---|---|
| `BASE` | 50 | Velocidade das duas rodas na reta (1 a 100) |
| `KP` | 0,6 ou 1 | Ganho: quanto maior, mais forte a correção |
| `PRETO` | 25 % | Abaixo disso, o sensor está vendo a linha (equivale a `ler_cor(1000)`) |
| `PASSOS` | 20 | Passos de motor em cada comando |

Os dois arquivos são iguais, exceto pelo `KP`, para comparar o efeito do ganho no comportamento do robô.

### Seguidor com desvio de obstáculo

O `seguidor_linha_desvio` é o teste final, usado no vídeo de demonstração. Ele junta o seguidor proporcional do `linha1_0.6` (KP = 0,6) com o contorno de obstáculo do `TESTE6`. A cada 5 voltas do laço o robô lê o ultrassom; com um objeto a menos de 10 cm, ele para, mostra "Obstaculo!" no display, contorna o objeto e volta a seguir a linha.

| Parâmetro | Valor | Significado |
|---|---|---|
| `DISTANCIA` | 10 cm | Com o objeto mais perto que isso, o robô contorna |
| `LADO` | 20 cm | Quanto anda para o lado ao sair e ao voltar para a linha |
| `FRENTE` | 40 cm | Quanto anda para passar o objeto |

O contorno tem quatro etapas:

1. Gira 90° para a direita e anda 20 cm, saindo da linha.
2. Gira 90° para a esquerda e anda 40 cm, passando o objeto.
3. Gira 90° para a esquerda e anda 20 cm, voltando para a linha.
4. Gira 90° para a direita e continua seguindo a linha.

---

## Como rodar um teste

1. Deixe o robô com a `eva_lib` instalada e conectado ao Thonny, pelo cabo ou pelo WebREPL (veja o [README da biblioteca](../biblioteca/README.md)).
2. Cole o código do teste no `main.py` e envie para a ESP32.
3. Para rodar, digite no Shell do Thonny:

   ```python
   exec(open('main.py').read())
   ```

4. Para parar:
   - testes com `while not botao_apertado()` ou `botao_foi_apertado()`: aperte o botão do robô;
   - testes com `while True`: clique em **Parar** no Thonny.

Lembre que o `main.py` também roda sozinho toda vez que o robô liga.

Os testes `TESTE6` e `TESTE7` em diante precisam de pista: um obstáculo à frente do robô no `TESTE6`, uma linha preta em fundo branco nos seguidores de linha, e os dois juntos (um obstáculo sobre a linha) no `seguidor_linha_desvio`.
