# Imperial Pod

Controle de duas alavancas no estilo pod racer, para PC, com visual "imperial vintage". Cada unidade tem uma
base presa na mesa, uma alavanca que vai de 10° para trás a 50° para frente e um manche com gatilho, botões, analógico
e motor de vibração. O PC enxerga um **controle de Xbox 360** (XInput), então funciona em jogos que não deixam
remapear os comandos, como o Star Wars Galactic Racer.

O projeto é original: a inspiração vem dos pods de corrida da ficção, mas nenhuma peça foi copiada de filme ou jogo.

![As duas unidades, vistas do lado do jogador](capturas/v2_26_conjunto.png)

![Giro de 360°](capturas/v2_giro_360.gif)

*O GIF é de 16/12/2026, de antes do manche ficar oco. Por fora, mudou pouco.*

## Situação

**Em desenvolvimento.** O modelo está completo e foi verificado por software: não há colisão entre as peças, as
alavancas e os gatilhos giram livres em todo o curso, e as malhas dos STLs estão fechadas. **Nada foi impresso ainda.**
Algumas medidas das peças compradas ainda são estimativas (giro do peso do motor, porca do botão de 12 mm, capa do
analógico). Imprima primeiro o teste do gatilho, em `stl/teste_gatilho/`.

## Como funciona

| Controle do Xbox | Onde fica |
|---|---|
| Alavancas | Sensor magnético AS5600 no eixo de cada alavanca. No modo Pod, a média das duas vai para o acelerador e a diferença vira direção. No modo Corrida, esquerda = LT e direita = RT. |
| LT / RT | Gatilho de cada manche, com ímã e sensor Hall linear SS49E (vale o maior entre gatilho e alavanca) |
| A, B, X, Y | Botões metálicos de 12 mm no painel do manche direito |
| RB / LB | Botões de 16 mm no ombro de cada manche |
| Analógicos L e R + L3/R3 | Analógicos Hall de reposição de controle de Xbox, no painel de cada manche |
| D-pad | Chave de 5 vias no manche esquerdo |
| Menu / View | Botões de 12 mm no colar de cada manche |
| Xbox | Botão de 16 mm na base esquerda, sob uma tampa basculante de "ignição" |
| Vibração | Motor 130 com peso excêntrico dentro de cada manche |
| Modo Pod / Corrida | Chave alavanca na base esquerda |

**Eletrônica:** um Arduino Pro Micro (ATmega32U4) com a biblioteca
[ArduinoXInput](https://github.com/dmadison/ArduinoXInput) fica na base direita. Cada manche tem um MCP23017 (botões e
LEDs) e um ADS1115 (analógico e gatilho), então só 6 fios passam pelo braço da alavanca: 5 V, GND, SDA, SCL, o negativo
do motor e um de reserva. As duas bases se ligam por um cabo de 4 vias com conectores aviação GX20 (5 V, GND, SDA e
SCL). O motor do manche esquerdo e o AS5600 da alavanca esquerda são lidos e acionados pelos módulos I²C da base esquerda.

![Manche direito por dentro: motor 130 no cabo, gatilho, analógico no suporte R33 e botões no painel](capturas/v2_27_manche_por_dentro.png)

| | |
|---|---|
| ![Gatilho por dentro: ímã, mola e sensor](capturas/v2_22_gatilho_por_dentro.png) | ![Placas MCP23017 e ADS1115 na metade de cima](capturas/v2_25_placas_metade_de_cima.png) |

**Mecânica:**
- **Alavanca:** gira em 3 rolamentos 6802-2RS sobre um eixo M8. Uma mola de tração faz o retorno, e um knob atrás da
  base regula a fricção. Com ela solta, a alavanca funciona como pedal; apertada, fica onde você soltar.
- **Manche:** é oco e dividido em duas metades, unidas por 4 parafusos M3 × 20 escareados com porca. O gatilho gira num
  pino de aço de 3 × 30 mm preso entre as metades.
- **Fechamentos magnéticos:** a tampa das bases, o painel do polegar e a moldura da ignição fecham com ímãs de neodímio
  de 4 × 2 mm, sem parafuso.
- **Fixação na mesa:** cada base prende na mesa com um sargento impresso, para mesas de 12 a 40 mm.

## Arquivos

| Caminho | O que é |
|---|---|
| `ControlePod.FCStd` | Modelo completo no FreeCAD (as duas unidades montadas, com a planilha `Params`) |
| `freecad/` | Scripts Python que geram o modelo do zero (`run.py` é o ponto de entrada) |
| `stl/` | Um STL por peça impressa, já apoiado na mesa, separado em `PETG/` e `PLA/` e por cor. `R*` = unidade direita, `L*` = esquerda |
| `impressao/imperial_pod_A1.3mf` | Projeto do Bambu Studio para a A1: 11 mesas, uma por filamento e cor, peças já orientadas e configuradas |
| `stl/teste_gatilho/` | Pedaço da cabeça do manche com o gatilho, para testar mola, pino e sensor antes de imprimir tudo |
| `lista_materiais.html` | Lista de materiais com links de busca (Mercado Livre e AliExpress) e marcação do que já foi comprado |
| `diagrama_eletrico.html` | Diagrama elétrico completo, com a pinagem de cada módulo e os cuidados de montagem |
| `PROJETO_CONTROLE_POD.md` | Briefing com as decisões do projeto e as medidas |
| `capturas/` | Imagens do modelo |
| `referencia/` | Referência geométrica original da unidade direita (CadQuery e STEP) |

Os arquivos `.html` abrem em qualquer navegador. No GitHub eles aparecem como código: baixe o arquivo ou abra o
repositório clonado.

## Impressão

Feito para uma Bambu Lab A1 (mesa de 256 mm). Todas as peças cabem na mesa, e a maior é a metade do manche, com 193 × 85 mm.

- **Material e cor:** cada STL já está na pasta do filamento certo:
  - `PETG/cinza_chumbo`: as 2 alavancas (~155 g).
  - `PETG/preto`: metades dos manches, presilhas, knobs, manípulos, sapatas, calços e tampas do ímã (~490 g).
  - `PETG/branco`: mecânica escondida na base: mancais, buchas, fricção, suportes do sensor e do analógico (~115 g).
  - `PLA/preto`: bandejas e tampas das bases (~615 g).
  - `PLA/cinza_escuro`: painéis do polegar, placa de console, moldura da ignição e chapéu do D-pad (~27 g).
  - `PLA/vermelho`: gatilhos e tampa de ignição (~15 g).
  - O PETG vai onde há força ou onde a mão segura. Nas metades do manche, capriche no suporte e na retração.
- **Orientação:** as metades do manche (`*12`, `*31`), a placa de console (`R14`) e o suporte do analógico (`R33`) já
  saem na posição de impressão. As metades do manche precisam de suporte por dentro, sob o teto da cabeça. As outras
  peças saem como foram modeladas: ajuste no fatiador, principalmente o braço da alavanca (`*03`).
- **Quantidades diferentes de 1:**
  - **Por unidade:** `R14` e `R33` (servem para os dois lados) e `R22`/`L22` (3 de cada).
  - **Só existem na esquerda:** `L25`, `L26` e `L27` (ignição e D-pad).

## Reconstruir o modelo

No console Python do FreeCAD:

```python
exec(open('freecad/run.py').read())    # ajuste o caminho PROJ no início do run.py
doc = rebuild(TODOS)
atualizar_fenda(doc)                   # recalcula a fenda da tampa pelo curso da alavanca
exportar_stl(doc)                      # opcional: regrava stl/
```

As medidas principais estão na planilha `Params`. As formas do manche, como seções, suportes, parafusos e ímãs, estão em
constantes no início de `freecad/build_manche.py`. Mudanças feitas à mão na interface se perdem na próxima reconstrução.

## Próximos passos

1. Imprimir o teste do gatilho e ajustar a mola e a distância do ímã ao sensor.
2. Conferir as medidas reais das peças que estão chegando e ajustar o modelo.
3. Imprimir um manche completo e montar a eletrônica.
4. Escrever o firmware XInput (modos Pod e Corrida, calibração das alavancas e dos gatilhos, limite de corrente da vibração).
