# Imperial Pod

Controle de duas alavancas para PC, com visual "imperial vintage". Cada unidade tem uma base presa na mesa, uma
alavanca que vai de 10° para trás a 40° para frente e, em cima dela, um manche em pé no estilo HOTAS sobre uma extensão
em Z regulável. O PC enxerga um **controle de Xbox 360** (XInput), então funciona em jogos que não deixam remapear os
comandos, como o Star Wars Galactic Racer.

O projeto é original. A forma do manche foi inspirada nos manches de simulador de voo (o Virpil Constellation Alpha
serviu de referência de ergonomia), mas nenhuma peça foi copiada.

![Manche direito da v6](capturas/manche_v6.png)

> Esta é a **v6**: manche com corpo octogonal de ranhuras, cabeça compacta e um gatilho só. As versões anteriores
> continuam no histórico: a v5 (manche estilo Constellation Alpha, com gatilho duplo) na tag `v5` e a v2 (manche
> deitado, com painel de botões na ponta) na tag `v2`.

## Situação

**Em desenvolvimento.** O modelo está completo e foi verificado por software: não há colisão entre as peças, as
alavancas e os gatilhos giram livres em todo o curso, e as malhas dos STLs estão fechadas. **Nada da v6 foi impresso
ainda.** Comece pela metade de dentro do manche direito (`R12_manopla`) para sentir a pegada antes do resto.

## Como funciona

| Controle do Xbox | Onde fica |
|---|---|
| Alavancas | Sensor magnético AS5600 no eixo de cada alavanca. No modo Pod, a média das duas vai para o acelerador e a diferença vira direção. No modo Corrida, esquerda = LT e direita = RT. |
| LT / RT | Gatilho único de cada manche (indicador), com ímã e sensor Hall linear SS49E e mola de tração escondida na cabeça (vale o maior entre gatilho e alavanca) |
| LB / RB | Botão de 12 mm na frente do braço, no topo das ranhuras, para o dedo médio |
| Analógicos L e R + L3/R3 | Analógicos Hall de reposição de controle de Xbox, no painel atrás da cabeça de cada manche |
| X / Y | Botão de 12 mm no painel, abaixo do analógico, do lado de fora (X no direito, Y no esquerdo) |
| B / E2 | Botão de 12 mm no painel, abaixo do analógico, do lado do polegar |
| A / E1 | Botão de 12 mm no topo do toco inclinado do lado do polegar, logo abaixo da cabeça |
| D-pad e View | Chave de 5 vias e botão de 12 mm no topo da base esquerda |
| Menu | Botão de 12 mm no topo da base direita |
| Xbox | Botão de 16 mm na base esquerda, sob uma tampa basculante de "ignição" |
| Vibração | Motor 130 com peso excêntrico dentro de cada manche |
| Modo Pod / Corrida | Chave alavanca na base esquerda |

E1 e E2 são botões extras, para uma segunda função no firmware. O dedo mínimo fica livre.

![Manche direito em corte: painel, gatilho, placas, RB e motor](capturas/manche_v6_corte.png)

**Eletrônica:** um Arduino Pro Micro (ATmega32U4) com a biblioteca
[ArduinoXInput](https://github.com/dmadison/ArduinoXInput) fica na base direita. Cada manche tem um MCP23017 (botões)
e um ADS1115 (analógico e gatilho), então só 6 fios descem pela extensão e pela alavanca: 5 V, GND, SDA, SCL, o negativo
do motor e o INT do MCP (opcional). Esses fios chegam na base por um JST-XH de 6 vias, sempre na mesma ordem: o conjunto
alavanca + extensão + manche se solta da base e pode ser reaproveitado numa outra base no futuro (um HOTAS, por
exemplo). As duas bases se ligam por um cabo de 4 vias com conectores aviação GX20 (5 V, GND, SDA e SCL). O motor do
manche esquerdo, o AS5600 da alavanca esquerda, o D-pad, o View e o botão Xbox são lidos pelos módulos I²C da base
esquerda.

**Mecânica:**
- **Alavanca:** reta, gira em 3 rolamentos 6802-2RS sobre um eixo M8. Uma mola de tração faz o retorno, e um knob
  atrás da base regula a fricção. Com ela solta, a alavanca funciona como pedal; apertada, fica onde você soltar.
- **Extensão em Z:** o garfo fica em cima da alavanca, como continuação dela (o R40 entra pelo espigão na face de fora
  e cobre o topo; um M3 × 20 por trás trava o espigão). O cotovelo tem dentes a cada 10°: afrouxa o manípulo do M8,
  muda a inclinação do manche e aperta. Vai de 60° para fora até 90° para dentro (deitado, paralelo à mesa; 30° de
  fábrica). Deitado, o tubo apoia num batente do R40, e um pino inox 3 × 30 atravessa o garfo e o cotovelo para travar
  em 0°, 30° ou 90°. Um colar rosqueado (R42) prende o pé do manche e deixa girá-lo para ajustar. Montagem: com as metades do
  manche fechadas, enfie o colar por baixo no pescoço do pé; depois parafuse a aba R44 embaixo do pé (2 M3 × 12, cabeça
  embutida) e rosqueie o colar no tubo do cotovelo. A aba fica entre o colar e a ponta do tubo. Com os manches deitados,
  deixe as bases a uns 42 cm de centro a centro. Os movimentos e limites estão em `animacoes/conjunto_movimentos.mp4`.
- **Manche:** é oco e dividido em duas metades, unidas por 5 parafusos M3 × 16 com porca. O gatilho gira num M3 × 25
  entre as metades, e o painel do polegar é uma placa presa por 4 M2 × 8.
- **Fechamentos magnéticos:** a tampa das bases e a moldura da ignição fecham com ímãs de neodímio
  de 4 × 2 mm, sem parafuso.
- **Fixação na mesa:** cada base prende na mesa com um sargento impresso, para mesas de 12 a 40 mm.

![Topo das bases: D-pad, View, ignição e chave de modo na esquerda; Menu na direita](capturas/bases_topo.png)

## Arquivos

| Caminho | O que é |
|---|---|
| `ControlePod.FCStd` | Modelo completo no FreeCAD (as duas unidades montadas, com a planilha `Params`) |
| `freecad/` | Scripts Python que geram o modelo do zero (`run.py` é o ponto de entrada; o manche está em `build_v6.py`) |
| `stl/` | Um STL por peça impressa, já na posição de impressão, separado em `PETG/` e `PLA/` e por cor. `R*` = unidade direita, `L*` = esquerda |
| `impressao/imperial_pod_A1.3mf` | Projeto do Bambu Studio para a A1: 11 mesas, uma por filamento e cor, peças já orientadas e configuradas |
| `lista_materiais.html` | Lista de materiais com links de busca (Mercado Livre e AliExpress) e marcação do que já foi comprado |
| `diagrama_eletrico.html` | Diagrama elétrico completo, com a pinagem de cada módulo e os cuidados de montagem |
| `PROJETO_CONTROLE_POD.md` | Briefing com as decisões do projeto e as medidas (da v2) |
| `capturas/` | Imagens do modelo |
| `referencia/` | Referência geométrica original da unidade direita (CadQuery e STEP) |

Os arquivos `.html` abrem em qualquer navegador. No GitHub eles aparecem como código: baixe o arquivo ou abra o
repositório clonado.

## Impressão

Feito para uma Bambu Lab A1 (mesa de 256 mm). Todas as peças cabem na mesa; a maior é a metade do manche, com
169 × 97 mm deitada.

- **Material e cor:** cada STL já está na pasta do filamento certo:
  - `PETG/cinza_chumbo`: as 2 alavancas (~155 g).
  - `PETG/preto`: metades dos manches, extensões em Z, presilhas, knobs, manípulos, sapatas, calços e tampas do ímã (~505 g).
  - `PETG/branco`: mecânica escondida na base: mancais, buchas, fricção, suportes do sensor e do analógico (~110 g).
  - `PLA/preto`: bandejas e tampas das bases (~400 g).
  - `PLA/cinza_escuro`: painéis do polegar, moldura da ignição e chapéu do D-pad (~13 g).
  - `PLA/vermelho`: os 2 gatilhos e a tampa de ignição (~10 g).
  - O PETG vai onde há força ou onde a mão segura.
- **Orientação:** as metades do manche saem deitadas na face de corte, os gatilhos deitados de lado, o cotovelo com a
  rosca na vertical e o manípulo com a face do garfo para baixo. As metades do manche, o cotovelo e o painel precisam
  de suporte (já ligado no projeto do Bambu Studio).
- **Quantidades diferentes de 1:**
  - `R33` (suporte do analógico): 2, serve para os dois lados.
  - `R22`/`L22` (calços dos pés): 3 de cada.
  - **Só existem na esquerda:** `L25`, `L26` e `L27` (ignição e chapéu do D-pad).

## Reconstruir o modelo

Sem abrir a janela do FreeCAD (refaz só as partes cujos scripts mudaram; ver `freecad/DEPENDENCIAS.md`):

```bash
nice -n 19 flatpak run --command=FreeCADCmd org.freecad.FreeCAD -c \
  "exec(open('/home/will/workspace/anakin_v6/freecad/atualizar.py').read()); atualizar()"
```

`atualizar(tudo=True)` refaz tudo do zero; `atualizar(stl=True)` também regrava os STL das peças refeitas. Arquivo
gerado sem janela abre sem cores: rode a macro `ImperialPod_cores` (menu Macro) depois de abrir.

No console Python do FreeCAD, do jeito antigo (tudo do zero):

```python
exec(open('freecad/run.py').read())    # ajuste o caminho PROJ no início do run.py
doc = rebuild(TODOS)
atualizar_fenda(doc)                   # recalcula a fenda da tampa pelo curso da alavanca
exportar_stl(doc)                      # opcional: regrava stl/
```

As medidas principais estão na planilha `Params`. A forma do manche (seções do cabo e do pescoço, cabeça e sua inclinação, painel,
gatilho, posição dos comandos) está em constantes no início de `freecad/build_v6.py`; a extensão em Z, em
`freecad/build_alpha.py`. Mudanças feitas à mão na
interface se perdem na próxima reconstrução.

## Próximos passos

1. Imprimir a metade de dentro do manche direito e testar a pegada e o alcance do polegar.
2. Imprimir o painel e a outra metade e testar o gatilho (mola de tração, ímã e SS49E).
3. Imprimir a alavanca, a extensão e a base e montar a eletrônica.
4. Escrever o firmware XInput (modos Pod e Corrida, calibração das alavancas e dos gatilhos, limite de corrente da vibração).
