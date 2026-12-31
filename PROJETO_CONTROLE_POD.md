# Projeto: Controle Pod Racer (PC / Steam) — briefing para modelagem no FreeCAD

> **Versão 2 (em desenvolvimento)**, copiada da v1 em 14/12/2026. A v1 congelada está em `/home/will/workspace/anakin`.

Este documento resume todas as decisões tomadas até agora. A referência geométrica exata da unidade direita está em `referencia/right_unit.py` (CadQuery) e em `referencia/unidade_direita_montagem.step`. As imagens `preview_*.png` mostram como ela ficou.

## 1. Objetivo
Controle de duas alavancas no estilo pod racer, inspirado no pod do Anakin (Episódio I), mas com **design original** (sem copiar peças do filme). Uso principal: Star Wars Galactic Racer (Steam). Uso secundário: jogos de corrida em geral.

## 2. Eletrônica (já decidida)
- **Arduino Pro Micro (ATmega32U4)** com a biblioteca **ArduinoXInput** (dmadison). O PC enxerga um **controle de Xbox 360**, então a vibração funciona nativamente. O Galactic Racer não permite remapear controles, por isso o modo Xbox é obrigatório.
- **Alavancas:** sensor magnético **AS5600** (I²C, 12 bits) + ímã diametral 6×2,5 mm na ponta do eixo. Os dois têm o mesmo endereço: o direito vai pelo I²C e o esquerdo usa a saída analógica OUT, lida por um ADS1115 (0x4A) na base esquerda. Sem TCA9548A.
- **Botões:** um **MCP23017** em cada base (I²C).
- **Analógicos:** módulos com sensor **Hall**.
- **Freios analógicos (um em cada manopla):** sensor Hall linear **SS49E** (TO-92S) + ímã de neodímio **axial Ø4×2 mm** na cauda da manete, com capacitor de 100 nF entre 5 V e GND perto do sensor. O da direita vai no pino **A0** do Pro Micro; o da esquerda vai no ADS1115 da base esquerda. Calibração de mínimo/máximo no firmware.
- **Analógicos dos polegares:** o L fica na ponta da manopla esquerda e o R no topo da base direita. A base esquerda tem um **ADS1115** (ADC I²C de 4 canais) que lê o analógico L (X, Y) e o freio esquerdo, para não gastar fios no cabo. O analógico R vai em A1/A2 do Pro Micro.
- **Cabo entre as bases (4 vias, conector aviação GX20):** 5 V, GND, SDA e SCL. O MOSFET do motor forte fica na base esquerda e é ligado num pino do MCP23017 de lá (PWM por software, ~100 Hz).
- **Vibração:** motores ERM (reposição de controle Xbox), o forte na manopla esquerda e o leve na direita. Cada um acionado por MOSFET de nível lógico (AO3400) com diodo 1N4148, nos pinos PWM 9 e 10.
- **Ligação entre as bases:** GX20 de 4 pinos na parede interna de cada base (furo Ø19,5), cabo de até ~1 m.
- **Reset:** botão escondido ligando RST ao GND, necessário para fazer upload com o XInput.

## 3. Modos do firmware (chave na base esquerda)
| Modo | Alavancas | Freios | Analógico L |
|---|---|---|---|
| Pod | média das duas → RT; diferença → analógico L, eixo X | freio esquerdo → LT; freio direito → RT (vale o maior entre alavancas e freio) | o analógico físico soma com a direção das alavancas |
| Corrida | esquerda → LT, direita → RT | cada freio soma no gatilho do seu lado (vale o maior) | analógico físico |

Em todos os modos, todo controle do Xbox 360 tem uma entrada física:

| Xbox | Onde |
|---|---|
| A, B, X, Y | ponta direita: Y B na diagonal de cima, X A na face do jogador (metálicos M12) |
| RB | ponta direita, diagonal de baixo (plástico M16, o antigo "boost") |
| LB | ponta esquerda, diagonal de baixo (plástico M16) |
| LT, RT | freios esquerdo/direito e alavancas (ver tabela acima) |
| Analógico L + L3 | ponta esquerda, torre na diagonal de cima |
| Analógico R + R3 | topo da base direita |
| D-pad | ponta esquerda, cruz sobre chave de 5 vias na face do jogador (o clique central fica livre, ex.: segunda função) |
| View (Select) | topo da base esquerda (metálico M12) |
| Menu (Start) | topo da base direita (metálico M12) |
| Xbox (Home) | topo da base esquerda, botão M16 vermelho sob a tampa de ignição |

## 4. Distribuição dos botões
- **Manopla esquerda:** polegar no analógico L + L3 (torre na diagonal de cima), no D-pad (face do jogador) e no LB (diagonal de baixo); **indicador + médio no freio esquerdo (LT)**; motor forte dentro.
- **Manopla direita:** polegar em A/B/X/Y em duas fileiras (Y B em cima, X A embaixo) e no RB (diagonal de baixo); **indicador + médio no freio direito (RT)**; motor leve dentro.
- **Base esquerda:** botão Xbox (M16 vermelho) sob tampa basculante de "ignição", View (M12), chave de modo Pod/Corrida (alavanca mini MTS-102), knob de fricção.
- **Base direita:** analógico R + R3 (câmera), Menu, reset (botão metálico de 12 mm na lateral direita), knob de fricção, Pro Micro.

## 5. Mecânica (unidade direita, já modelada; a esquerda é espelhada em X)
- **Eixos:** X lateral (+X = lado de fora), Y frente (+Y = longe do jogador), Z para cima. Medidas em mm.
- **Base:** 170 × 170 mm, altura 60 atrás e 35 na frente; topo plano até y=15, depois uma rampa até a frente. Parede de 2,4 mm. Dividida em **bandeja** (z 0–12) e **tampa** (z>12), com lábio de alinhamento e 4 parafusos M3 nos cantos (±76, ±76).
- **Eixo da alavanca:** paralelo a X, em (y=−40, z=34). Usa **2 rolamentos 608ZZ** (alojamento Ø22,2 × 7,2) em mancais separados (x 20–29 e 61–70). Parafuso M8×65 fixo no cubo por aperto. Espaçadores Ø12 × 2,8 encostam só na pista interna. Na ponta, uma tampa rosqueada leva o ímã, a cerca de 1 mm do AS5600, que fica num suporte com ajuste por rasgo.
- **Alavanca (uma peça só, em PETG):** cubo R18 (x 30–60) + braço (x 30–52) com curva para frente + cabeça R20 com encaixe Ø22,4 para a manopla. Tem uma orelha de mola a 45° para baixo e para frente. Impressa deitada na face x=30.
- **Curso:** 10° para trás (repouso) até 50° para frente. A própria fenda da tampa faz o batente.
- **Retorno:** mola de tração presa num poste na bandeja.
- **Fricção ajustável:** knob atrás da base → M6 → pastilha côncava (R18,3) contra o cubo. Com a fricção solta a alavanca funciona como pedal; com ela apertada, fica parada onde você soltar.
- **Manopla:** Ø34 com anéis (núcleo Ø31) × 100 mm úteis, furo interno Ø22 para fiação e motor. Espigões Ø22 nas duas pontas, travados por parafuso M3 radial. Impressa em pé.
- **Ponta da manopla (R13):** prisma octogonal coaxial à manopla, 52 mm entre faces (apótema 26) × 66 mm, arestas R1,5. Aberta na ponta e fechada por uma tampa octogonal (R14) com 2 parafusos M3 autoatarraxantes. **Botões comprados:** ABXY são os metálicos 12 mm cabeça alta (rosca M12×0,75, furo Ø12,3, cabeça Ø16, corpo 20 mm); Y e B na diagonal de cima do lado do jogador, X e A na face do jogador logo abaixo, a fileira de baixo deslocada 11,5 mm para os corpos não se cruzarem por dentro (folga de 0,5 mm). O RB é o plástico M16 (furo Ø16,2, aro Ø19, porca 19 mm) na diagonal de baixo. Os apoios dos parafusos da tampa da ponta têm 9 mm (M3×8).
- **Freio (R17 manete + R18 suporte):** manete curta tipo freio de bicicleta para 2 dedos, na frente da manopla. Eixo vertical num garfo (R18) parafusado por dentro na face frontal da caixa do polegar (2× M3×10); pino M3×20. Manete com aparência de gatilho (pá de 20 mm de altura fora do suporte, face côncava para 2 dedos, ponta em gancho e bordas arredondadas R2), com 60 mm até a ponta e a face de trás a ~18 mm dos anéis da manopla, centrada na altura do eixo da manopla (cabe na face lateral do octógono, parafusos a ±6 mm), curso de 15° (batente na parede externa do suporte). Retorno por mola de compressão Ø4 × 10–12 mm (de caneta). O ímã na cauda se afasta ~3 mm do SS49E, que fica num bolso do suporte atrás de uma parede de 1,5 mm; os fios entram na caixa por uma janela na parede.
- **Presilha de mesa (R19–R22):** sargento em C sob o lado da alavanca. A placa de 6 mm fica entre a bandeja e a mesa e usa os 6 parafusos M3 dos mancais e do bloco de fricção (agora M3×12), então a força da alavanca vai direto para a presilha. A traseira da base fica rente à beirada da mesa; o C desce pela beirada e um M8×60 (porca embutida no mordente, manípulo R20 na cabeça, sapata R21 com borracha na ponta) aperta por baixo. Mesas de 12 a 40 mm (`desk_min`/`desk_max`). Três calços R22 de 6 mm nos outros pés mantêm a base nivelada; sem pés de borracha, ou com a mesma borracha sob a placa e os calços. Imprimir a R19 de lado (face x na mesa), em PETG.
- **Unidade esquerda (L01–L27):** espelho da direita em X (o arquivo modela tudo no referencial da direita e as peças L são `Part::Mirroring`; a montagem fica em x = −`unit_dx`, 350 mm entre os centros). Diferenças:
  - **Base (L01/L02):** sem Pro Micro, USB e reset; 4 colunas M2 para uma plaquinha perfurada (MCP23017 + ADS1115 + MOSFET do motor). No topo, o botão Xbox M16 no lugar do analógico R, o View M12 no lugar do Menu e a chave de modo (furo Ø6,2).
  - **Ignição (L25 moldura + L26 tampa):** moldura parafusada com 2× M3×10, tampa basculante com pino Ø2 (arame ou prego) que abre para trás até ~100°; aba na frente para levantar com o dedo.
  - **Ponta (L13):** mesma ponta octogonal com uma torre Ø30 na diagonal de cima para o analógico L (furo Ø22, colunas M2 para uma plaquinha 31×22 com o módulo Hall), recorte em cruz na face do jogador para a cruz L27 sobre uma chave de 5 vias 10×10 (plaquinha 28×16 em 2 colunas M2) e o LB M16 na diagonal de baixo.
  - **Freio esquerdo (L17/L18):** espelho do direito, vai para LT.
  - Analógico e chave de 5 vias com medidas genéricas na planilha (`ls_*`, `dpad_*`): conferir quando as peças chegarem.
- **Manche da v2 (substitui a manopla, a ponta e o suporte do freio descritos acima):** oco, dividido em duas metades no
  plano do meio: **R12** (de baixo, com os tocos do RB/LB e do Menu/View) e **R31** (de cima, com a placa de console).
  - Paredes: 2,8 mm no cabo, 3,3 mm na cabeça e 4,5 mm na frente do bico (menos nos sulcos decorativos).
  - União: 4 parafusos M3 × 20 escareados que entram por baixo (cabeça rente), com porca M3 presa numa fenda lateral de cada torre da metade de cima.
    O espigão também é dividido e o encaixe do braço abraça as duas metades. Cada metade é impressa com a face do corte na mesa.
  - Gatilho (R17): gira num pino de aço Ø3 × 30 preso entre as metades. Uma cauda acima do pino, dentro da cabeça, leva
    o ímã Ø4 × 2 (colado, lado de baixo) e a mola de compressão Ø4 × 12 (lado de cima). Puxar aproxima o ímã do SS49E:
    de 6,7 para 3,2 mm, cerca de 100 a 530 G (estimativa para ímã N35), uns 0,6 V de variação. O SS49E desliza num
    bolso da metade de baixo, com a face marcada para o ímã e 0,8 mm de plástico na frente. Batentes: 0° e cerca de 15,7°.
  - D-pad (manche esquerdo): chave 5 vias DIP 10 × 10 × 10 numa plaquinha perfurada de 28 × 16 mm, presa por 2 parafusos M2 em colunas que descem do painel E13. O chapéu L27 tem um furo quadrado justo na haste (□2,5 estimado; `DPAD` em `build_manche.py`).
  - Painel do polegar (R13/E13): fecha a abertura da cabeça com 3 pares de ímãs Ø4 × 2 (o 4º canto é do analógico) e tem um entalhe para levantar. O analógico Hall (Xbox One/Series, folha KS) vai no suporte impresso **R33** (31 × 22, simétrico, o mesmo nos dois manches), que desliza no rasgo da casca; o lado sem sensor fica virado para a parede da cabeça (o esquerdo gira 180°).
  - Fios: canto livre ao lado do motor, Ø10 pelo espigão e um recorte Ø9 no espigão alinhado com o furo Ø8 do braço; dali
    descem por trás do braço, presos com abraçadeiras nas 3 fendas. Passe os 6 fios **antes** de pôr o conector (o JST
    não passa no furo). Uma janela sob a placa de console leva os fios dos LEDs.
  - Suportes (u = distância da face da alavanca): motor 130 (corpo 20 × 15,3 × 25, peso excêntrico na ponta) em u 14–51,
    o mesmo nos dois manches, em duas nervuras com berço em D que travam o giro; o oco do cabo começa em u 9. Na metade de
    cima, ADS1115 (18 × 28) em u 54–82 (desliza no trilho) e MCP23017 (CJMCU-2317) em u 83–109 (encaixa a borda da frente,
    gira e leva um pingo de cola quente atrás). Regulador 3,3 V: HT7333 soldado no feixe.
  - Placa de console (R14): 4 pinos Ø2,4 em furos Ø2,7 da cabeça, num rebaixo raso; um pingo de cola segura. Uma por manche.
  - Trava no braço: a ponta de um M3 × 12 entra num rebaixo do espigão, para o manche não girar nem sair.
- **Mão do usuário:** 20 cm (do pulso à ponta do dedo médio).

## 6. Regras de fabricação
- **Impressora:** Bambu Lab A1 (mesa 256 × 256 × 256), bico 0,4.
- **Peças:** de **encaixe, magnéticas ou parafusadas**, para economizar filamento. Ímãs Ø4 × 2 fecham a tampa das bases (2 empilhados por bolso nos 4 cantos), o painel do polegar (3 pares, com entalhe para levantar) e a moldura da ignição (2 pares). Folgas de 0,2 a 0,4 mm.
- **Cor:** imprimir em **uma cor**. AMS só para detalhes pequenos.
- **Material:** PETG nas peças que fazem força e nos manches (alavancas cinza chumbo, manches e presilhas pretos, mecânica escondida branca); PLA nas bases (preto), nos painéis/console/moldura/chapéu (cinza escuro) e nos gatilhos/tampa de ignição (vermelho). Pastas em `stl/<material>/<cor>/` (`FILAMENTO` em `run.py`).
- **Orientação:** pensar na orientação de cada peça para evitar suporte sempre que possível.

## 7. Pendências / próximos passos
1. ~~Recriar a unidade direita no FreeCAD, de forma paramétrica~~ — feito (`ControlePod.FCStd`, scripts em `freecad/`), incluindo o freio R17/R18.
1b. Testar o freio impresso: se o SS49E saturar em repouso (leitura travada perto de 4,2 V), afastar o ímã (bolso mais fundo) ou usar um ímã mais fraco.
2. Confirmar as medidas reais do módulo de analógico Hall e da placa AS5600 antes de fixar os furos (hoje estão genéricos).
3. ~~Modelar a unidade esquerda~~ — feito (L01–L27). Falta conferir o analógico Hall e a chave de 5 vias reais (sugestão de compra: módulo analógico Hall de reposição de controle e chave de navegação 5 vias 10×10 THT), além do ADS1115.
4. Passada estética "pod racer": chapas sobrepostas, recortes no braço e uma caixa do polegar menos cúbica.
4b. Manche da v2: ~~esvaziar e dividir em metades~~ — feito. Gatilho por dentro (ímã, SS49E, mola e batentes) — feito. Suportes do motor e
   das placas e passagem dos fios — feito. Placa de console
   fixada e STLs da v2 exportados (`stl/`; o teste do gatilho da v2 foi removido na v5) — feito. Falta: conferir medidas reais e imprimir o teste.
5. Esquema elétrico e firmware XInput, seguindo as tabelas da seção 3 (freio direito em A0 → RT, freio esquerdo no ADS1115 → LT, valendo o maior entre freio e alavanca).
