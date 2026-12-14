# Controle Pod Racer — Unidade direita v1 (teste de encaixe)

Projeto paramétrico (`right_unit.py`, CadQuery). Para mudar medidas, edite os parâmetros no topo do arquivo e rode `python right_unit.py out`.
`unidade_direita_montagem.step` abre no Fusion, FreeCAD ou Blender (com add-on STEP) para ver tudo montado.

## Peças a imprimir (Bambu A1, bico 0.4)

| Arquivo | Qtd | Material | Orientação / observações |
|---|---|---|---|
| R01_base_bandeja | 1 | PLA | Piso na mesa. |
| R02_base_tampa | 1 | PLA | Aberta para baixo; suporte em árvore só a partir da mesa (para o teto interno). |
| R03_alavanca_braco | 1 | **PETG** | Deitada sobre a face lisa (face com o cubo e a orelha da mola). 5 paredes, 40% gyroid. |
| R04_mancal_externo / R05_mancal_interno | 1 cada | **PETG** | Deitados, alojamento do rolamento para cima. 5 paredes. |
| R06_espacador_x2 | 2 | PETG | — |
| R07_tampa_do_ima | 1 | PETG | Bolso do ímã para baixo. |
| R08_suporte_sensor | 1 | PETG | Pé na mesa. |
| R09_bloco_friccao, R10_pastilha_friccao | 1 cada | PETG | Bloco em pé. |
| R11_knob_friccao | 1 | PLA | Plano. |
| R12_manopla | 1 | PLA | **Em pé** (eixo vertical), sem suporte; brim de 5 mm. |
| R13_caixa_polegar | 1 | PLA | Aberta para baixo. |
| R14_tampa_caixa | 1 | PLA | — |
| R15_gatilho_RB | 1 | PLA | Flange na mesa. |
| R16_tecla_A/B/X/Y | 1 cada | PLA | Flange na mesa. Letras rebaixadas: use o AMS só aqui (troca de cor nos últimos 0,6 mm) ou pinte. |

Ajuste de folga: os encaixes estão com 0,2–0,4 mm. Se o rolamento 608 entrar frouxo, mude `B608_D` (22.2) para 22.0.

## Componentes (unidade direita)

- 2× rolamento 608ZZ; 1× parafuso M8×65 + 1 porca M8 + 2 arruelas M8
- 1× sensor **AS5600** (placa breakout) + 1× ímã **diametral** 6×2,5 mm (vem com o módulo)
- 1× mola de tração ~Ø6 × 25 mm (comprimento livre)
- 1× parafuso M6×30 + 1 porca M6 (fricção) + tira de borracha ou feltro de 1 mm colada na pastilha
- 1× analógico Hall (câmera) — **confira as medidas do seu módulo**: a tampa tem furo Ø26 e 4 colunas em quadrado de 30 mm para M2
- 1× botão de painel 12 mm (Menu)
- 4× tactile 6×6×7 mm (A B X Y) numa plaquinha perfurada + 1× tactile para o botão de boost
- 1× microswitch (gatilho RB)
- 1× motor de vibração (ERM, reposição de controle Xbox) dentro da manopla (furo de Ø22)
- 1× keystone RJ45 fêmea (ligação com a unidade esquerda)
- Parafusos M3 (autoatarraxantes): 4×16 mm para a tampa, 8×8 mm para os mancais, bloco e suporte, 2×10 mm para as travas da manopla e 2×8 mm para a tampa da caixa
- 4 pés de borracha Ø12

## Montagem do eixo (de +X para −X)

cabeça do M8 → arruela → **mancal externo** (rolamento) → espaçador → **cubo da alavanca** → espaçador → **mancal interno** (rolamento) → arruela → porca M8 (aperte firme: o conjunto inteiro gira junto com a alavanca) → **tampa do ímã** rosqueada na ponta do parafuso (com cola) → ímã colado no bolso.

O AS5600 fica no suporte, com o chip alinhado às marcas de centro, a cerca de 1 mm do ímã. O rasgo no pé do suporte permite ajustar essa distância.

## Ordem de montagem

1. Mancais, bloco de fricção, suporte do sensor e mola na bandeja.
2. Passe o cabo pelas fendas de abraçadeira na traseira do braço.
3. Desça a tampa pela alavanca. A fenda da tampa também é o batente: 10° para trás em repouso e 50° para frente.
4. Encaixe a manopla na cabeça do braço e a caixa do polegar na outra ponta, travando com os parafusos M3 radiais.
