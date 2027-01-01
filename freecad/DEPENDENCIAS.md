# Partes do projeto e o que uma afeta na outra

Atualização: `atualizar.py` (sem janela) refaz só os grupos cujos scripts mudaram. Ver o cabeçalho dele para o comando.

## Grupos (o que cada um constrói e de que scripts depende)

| Grupo | Peças | Scripts |
|---|---|---|
| base | R00 casca, R01 bandeja, R02 tampa (base direita) | build_base |
| mecanismo | R04–R11, R16, C09 (mancais, buchas, ímã, sensor, fricção) | build_mecanismo |
| alavanca | R03 braço da alavanca | build_alavanca |
| manopla | manche direito: R12/R31 metades, R13 painel, R17 gatilho, R33, R40–R43 extensão em Z, C01/C02 botões, C10 motor | build_v6, build_alpha, build_manche, build_sela, build_manopla |
| presilha | R19–R22 (presilha de mesa) | build_presilha |
| esquerda | E00–E02 base esquerda, E25/E26 ignição, E27 D-pad, C03–C05 | build_esquerda, build_base, build_manche, build_manopla |
| montagem | links das duas unidades; o lado L é espelho (Part::Mirroring) das peças R/E | montagem, build_v6, build_alpha |

`params.py` (planilha Params) e `lib_pd.py` valem para todos: mudar um deles refaz tudo.

## Interfaces (onde mudar um lado exige olhar o outro)

- **manche ↔ alavanca**: colar R42 e encaixe no topo do braço (arm_dX, head_Y/Z, parafuso M8 do cotovelo).
  Conector de 6 pinos JST-XH (5V, GND, SDA, SCL, MOT−, INT) fixo: o módulo alavanca+manche é destacável.
- **alavanca ↔ base**: pivô (piv_Y, piv_Z) e a fenda da tampa R02/E02, que é varrida com a forma da R03
  (`atualizar_fenda`, roda sozinho quando base ou alavanca mudam).
- **mecanismo ↔ base**: mancais e bloco de fricção parafusados na bandeja (posições na planilha Params).
- **manche esquerdo**: é o espelho do direito, não tem script próprio. Só os nomes dos botões mudam (NOMES_ESQ).
- **base direita ↔ esquerda**: mesma casca (build_base com lado "R"/"E"); o que muda é o topo
  (LEDs nas duas; D-pad, ignição e chave de modo só na esquerda).
- **presilha ↔ base**: usa os parafusos dos mancais e do bloco de fricção.

## Cache

- `freecad/.cache/estado.json`: hash dos scripts e nomes dos objetos de cada grupo.
- `freecad/.cache/casca_<hash>.brep`: casca do manche (a forma mais pesada); recalculada só quando
  build_v6, build_alpha, build_manche, build_sela, params ou lib_pd mudam.
