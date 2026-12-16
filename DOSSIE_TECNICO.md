# DOSSIÊ TÉCNICO — PROJETO GABINETE 3D MINI PC / CONSOLE

> **Fonte da Verdade do Projeto (`gabinete3D/`)** — Última atualização: 2026-12-06  
> **Placa-Mãe de Referência:** Acer Aspire A515-51G (Compal C5V01 LA-E892P)  
> **Inspiração Estética:** DeepCool CH160 (torre compacta estreita, sem vidro lateral e sem alça superior)  
> **Material:** PETG | **Envelope da Impressora:** `256 × 256 × 256 mm`

---

## 1. Estrutura Modular do Código (Blender 5.3 / `bpy` + `bmesh`)

Para rodar no Blender, basta abrir ou colar [main.py](file:///c:/Users/Eduardo/Desktop/Pessoal/gabinete3D/main.py) na aba _Scripting_ e executar (`Alt + P`). Ele adiciona a pasta ao `sys.path` e faz `importlib.reload()` de todos os módulos automaticamente:

| Arquivo                                                                                          | Responsabilidade                                                                                                                                                                                                                                           |
| :----------------------------------------------------------------------------------------------- | :--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| [main.py](file:///c:/Users/Eduardo/Desktop/Pessoal/gabinete3D/main.py)                           | Loader permanente de ~20 linhas para o Blender (`Alt + P`) que recarrega [builder.py](file:///c:/Users/Eduardo/Desktop/Pessoal/gabinete3D/builder.py) automaticamente do disco sem precisar re-colar. |
| [builder.py](file:///c:/Users/Eduardo/Desktop/Pessoal/gabinete3D/builder.py)                     | Orquestrador completo da cena, auto-reload de todos os submódulos e organização das 5 coleções no Outliner. |
| [config.py](file:///c:/Users/Eduardo/Desktop/Pessoal/gabinete3D/config.py)                       | Parâmetros globais, tolerâncias, coordenadas de juntas, portas, parafusos (`P1, P2, P5, P6`), switch frontal e Step-Down.                                                                                                                                  |
| [utils.py](file:///c:/Users/Eduardo/Desktop/Pessoal/gabinete3D/utils.py)                         | Setup da cena em `mm`, coleções, materiais (PETG Preto Fosco), extrusões 2D BMesh, booleanas `EXACT`, espigas, travas borboleta e malha quadrada.                                                                                                         |
| [decoracao.py](file:///c:/Users/Eduardo/Desktop/Pessoal/gabinete3D/decoracao.py)                 | Acabamento estético: tema **Assassin's Creed IV: Black Flag** nas 6 faces (alternável p/ topografia/GTA6/liso em `config.py`), ícones curvos + `HDMI / 1.4` em TrueType (sem USB-C), badge plana compacta 4 cores (`19A–D`, `34 × 10,5 mm`) e chanfros 45° (`2,0 mm`). |
| [paineis.py](file:///c:/Users/Eduardo/Desktop/Pessoal/gabinete3D/paineis.py)                     | 16 painéis estruturais (`01A`–`06D`), malhas quadradas, trilhos fêmea _slide-in_, espigas e 16 cavidades cegas de travas borboleta.                                                                                                                        |
| [io_modular.py](file:///c:/Users/Eduardo/Desktop/Pessoal/gabinete3D/io_modular.py)               | Módulos deslizantes (`10_Modulo_Slide_Topo_IO_Botoes`, `11_Modulo_Slide_Espelho_Traseiro_IO`) e trava em "L" (`16_Trava_Formato_L_Placa_USB_P2`).                                                                                                          |
| [modulos_internos.py](file:///c:/Users/Eduardo/Desktop/Pessoal/gabinete3D/modulos_internos.py)   | Pés (`08A–D`), suportes de fans (`09A–D` com 4 travas *snap-fit* em `-Y/+Y`), 2 suportes superiores compactos p/ controles Xbox 360 (`20A/20B` em `02A/02B`), abraçadeiras da fonte (`07A/B`), suporte Step-Down (`18`), standoffs monolíticos (`P1, P2, P5, P6, P7`), prendedores (`14`), suporte DC (`15`) e 16 borboletas (`17`). |
| [referencias.py](file:///c:/Users/Eduardo/Desktop/Pessoal/gabinete3D/referencias.py)             | Modelos 3D não impressos: `REF_01_Placa_Mae_Completa_Unica`, `REF_02_Interruptor_Fans_12V`, `REF_03_StepDown_DC_Visor` e `REF_04_Plaquinha_USB_P2_LEDs`.                                                                                                   |
| [testes.py](file:///c:/Users/Eduardo/Desktop/Pessoal/gabinete3D/testes.py)                       | Peças de teste finas/econômicas em `Z = 0` (`TESTE_01` a `TESTE_09`, sem `TESTE_04` já validado; `TESTE_02` gerado pela mesma função do espelho `11`; `TESTE_07` grafo 5 parafusos; `TESTE_09` unifica em "L" rígido os 5 standoffs + espelho traseiro I/O nas coordenadas exatas do gabinete). |
| [exportar_stls.py](file:///c:/Users/Eduardo/Desktop/Pessoal/gabinete3D/exportar_stls.py)         | Exportador automático de todos os STLs prontos para fatiar em `stl_impressao/`, já girados na orientação ótima de impressão (sem suportes e badges face-down). |
| [gerar_gabarito_a4.py](file:///c:/Users/Eduardo/Desktop/Pessoal/gabinete3D/gerar_gabarito_a4.py) | Gerador do gabarito 1:1 em folha A4 ([gabarito_placa_A4_1x1.pdf](file:///c:/Users/Eduardo/Desktop/Pessoal/gabinete3D/gabarito_placa_A4_1x1.pdf)) com plano cartesiano milimétrico p/ aferição física dos furos da placa-mãe.                               |

---

## 2. Dimensões Gerais, Juntas e Ventilação

- **Dimensões externas:** `140,0 mm (X)` × `304,0 mm (Y)` × `216,0 mm (Z, sem pés de 14 mm)`. Internos: `128,0 mm (X)` × `204,0 mm (Z)`.
- **Espessura das paredes:** `6,0 mm` em todos os 16 painéis.
- **Cortes simétricos:** Vertical em `Y = 0,0 mm`; horizontal mediano em `Z = 122,0 mm`.
- **Espigas (pinos estruturais):** `8,0 × 3,6 mm`, profundidade `3,2 mm`, folga justa `0,08 mm`.
- **Travas Borboleta (Press-Fit sem cola):**
  - 16 cavidades cegas de `3,2 mm` apenas na face interna da parede de `6,0 mm` (mantendo `2,8 mm` intactos por fora).
  - Peças separadas (`17A`–`17P`) deitadas no plano `XY` (`3,0 mm` de espessura), folga radial de `0,12 mm` e chanfro de entrada de `0,5 mm`.
  - **Espaçamento estrutural otimizado:** ampliado em `01A/B`, `02A/B` e `03A/B` de `X = ±16 mm` para **`X = ±50,0 mm`** (fora dos pinos centrais em `±34 mm`, maximizando rigidez torcional nos cantos); em `04A/B` ampliado para **`X = -20,0 mm` e `+50,0 mm`** (livre do espelho traseiro `11`); laterais `05/06` mantidas no ótimo (`Y = ±62 mm`, `Z = 72 / 172 mm`).
- **Malha quadrada unificada:** furos `3,2 × 3,2 mm`, passo `4,8 mm`. Aplicada na Base (`01A/B`), Topo (`02A/B` 100% mesh contínuo), Traseira, Lateral Direita (`06A–D`, com `06C` 100% mesh contínuo) e Frente (`03A/03B` redimensionado na escala de uma fan de `140 mm` enquadrando o Step-Down no meio). Apenas a Lateral Esquerda (`05A–D`) é fechada para montar a placa-mãe.
- **Acabamento externo (Linhas Topográficas + 2 Badges Planas Simétricas):** PETG Preto Fosco (`Mat_Gabinete_PETG_Preto`), sem nome gravado na frente, **linhas topográficas contínuas e suavizadas (`0,6 mm`)** nas áreas lisas das 6 faces, **2 badges 100% planas do mesmo tamanho (`34,0 × 10,5 mm`)** em 4 cores na base da frente (`03A`, espelhadas em `X = ±46,0 mm`): à direita a **badge assinatura (`19A–D`: `Made by` / `Eduardo Portilho`)** e à esquerda a **badge Neofetch de specs (`21A–D`: `i5-8250U`, `MX130`, `4GB`, `CachyOS` com ícones vermelhos)**. **Chanfros 45° de `2,0 mm` nas 12 arestas externas** e snap desativado por padrão (`use_snap = False`).
- **Refrigeração e Suportes de Controles:** 4 ventoinhas `120 × 120 × 25 mm` com **molduras leves *snap-fit* fundidas monoliticamente em `01A`, `01B`, `02A` e `02B`** (zero pinos soltos, zero cola, recortes de `12 mm` em `X = ±50 mm` para as travas borboleta) — 4 garras elásticas posicionadas nas bordas `-Y/+Y` (intercaladas em `X` na junta central `Y = 0` com `1,75 mm` de espessura sem cruzar o módulo vizinho, e `2,0 mm` na borda externa), ficando 100% livres da placa-mãe, cooler do notebook e fonte, com `>= 3,7 mm` de folga das pás giratórias e sustentação `> 4 kg` em PETG + 19 frestas de exaustão do radiador no topo frontal (`02A`).
- **2 Suportes Superiores Compactos de Controles Xbox 360 / One / Series (`20A/20B`):** berços duplos discretos (`52 × 32 × 26 mm`, vão central aberto de `34 mm` para o pack de pilhas AA do Xbox 360!) parafusados por cima na ilha sólida central (`54,4 × 35,2 mm`) sobre o cubo morto das fans em `02A/02B` (`Y = ±62 mm`, `0%` perda de fluxo de ar) com `2× M2.5 × 7 mm` cada em rosca cega de `4,0 mm` (zero invasão nas fans!).
  - _Folga validada:_ `5,95 mm` livres entre `16_Trava_Formato_L_Placa_USB_P2` (`Y_max = -128,75 mm`) e `09C_Encaixe_SnapFit_Fan_Topo_Frontal` (`Y_min = -122,80 mm`); `6,75 mm` livres até a ventoinha física (`Y_min = -122,00 mm`).

---

## 3. Hardware Interno, Fonte e Roteamento DC

- **Placa-Mãe (`LA-E892P`):** `246,5 × 144,0 mm` (calibrada no gabarito A4 1:1 com traçado real da placa: borda inferior reta = `130,0 mm`, degrau traseiro = `17,5 mm`, altura acima de `Z=0` = `139,0 mm`).
  - **5 Standoffs fundidos monoliticamente em `05A/05B/05D` (`P1, P2, P5, P6, P7` — calibrados em escala 1:1 verdadeira na folha A4, compensados `× 0,995`):** base `Ø 5,5 × 4,5 mm` com raiz cônica reforçada (`Ø 6,8 mm` em `1,0 mm`), impressos retos para cima sem suportes! Rosca `Ø 2,0 mm` em `P1/P2` (`M2 × 4 mm`) e `Ø 2,2 mm` em `P5/P6/P7` (`M2.5 × 5 mm`).
  - **`P1` e `P2` (furos superiores `Ø 3,0 mm` em `05D`):** topo plano **sem colarinho** (`(52,7; 129,3)` e `(107,4; 129,4) mm`).
  - **`P5` e `P6` (furos inferiores `Ø 4,0 mm` em `05B`/`05A`):** com **colarinho centralizador `Ø 3,50 × 1,0 mm`** (`(113,2; 4,0)` e `(177,3; 44,9) mm`).
  - **`P7` (5º furo `Ø 3,0 mm` acima do HDMI em `05B`):** topo plano **sem colarinho** (`(11,6; 70,2) mm`, reforço mecânico direto no I/O traseiro!).
  - **`TESTE_07_Grafo_4_Parafusos`:** caminho mínimo com 4 hastes ultra-finas (`1,2 × 1,2 mm`) ligando `P6-P5-P2-P1-P7`.
- **Suporte da Fonte em 2 Abraçadeiras em "U" Parafusadas (`07A` e `07B` — `4× M2.5 × 7 mm`):**
  - Substituiu a caixa fechada por 2 aros em "U" parafusados através da parede direita `06B` (cabeças embutidas por fora `Ø 5,6 × 3,5 mm` + passante `Ø 2,9 mm` + rosca direta `Ø 2,2 mm` no PETG), garantindo ventilação 360° e resistência total ao peso e ao tira-e-bota do cabo AC.
  - **`07A_Abracadeira_Fonte_Frontal_Enrolador`:** possui batente frontal de `5,0 mm` com rasgo em "U" (`Ø 11,2 mm`) + **enrolador de cabos em "T"** integrado em peça única.
  - **`07B_Abracadeira_Fonte_Traseira`:** segundo aro em "U" próximo à tomada AC (alinhado com o rebaixo traseiro de `3,4 mm` em `04A`, total `109,0 mm`).
- **Suporte do Módulo Step-Down DC-DC `HW-035 V3.0.0` (`18_Suporte_StepDown_DC` — `2× M2.5 × 7 mm`):**
  - Realocado para o **painel frontal `03B_Frontal_Superior`** (`X = 0,0 mm`, `Z = 148,0 mm`, horizontal no meio dos dois meshes frontais, livre das borboletas em `128,8` e da fan `09C` em `194,6`).
  - **Janelinha frontal em `03B`** (`36,0 × 20,5 mm` + rebaixo interno de `2,5 mm`) mostrando os dois visores de 7 segmentos (`2481BS-2`) e escondendo os conectores brancos JST atrás da moldura; aberturas laterais (`-X/+X`) para os bornes azuis de parafuso IN/OUT, fenda inferior para os 2 trimpots de latão e ventilação traseira.
- **Mapa de Parafusos do Notebook (Estoque Disponível):**
  - `2× M2 × 4 mm` → `P1` e `P2` da placa-mãe.
  - `3× M2.5 × 5 mm` → `P5`, `P6` e `P7` da placa-mãe (sobram `2× M2.5 × 5 mm` + `4× M2 × 3 mm`).
  - `12× M2.5 × 7 mm` → `4×` Abraçadeiras da Fonte (`07A/07B`) + `2×` Trava em "L" da Plaquinha USB (`16`) + `2×` Suporte do Step-Down (`18`) + `4×` Suportes Superiores de Controle Xbox 360 (`20A/20B` em `02A/02B`) — sobram `4× M2.5 × 7 mm` reservas!
- **Prendedores de cabo (`14A/14B`):** na parede direita `06A` (`Y = -55` e `-105 mm`, `Z = 59,5 mm`) para cabo `4,2 mm`.
- **Suporte de Chão do DC Jack + Plugue L 90° (`15_Suporte_Chao_DC_Jack_33mm`):**
  - Fixado no chão (`01A_Base_Frontal`, `Y = -135,0 mm`, entre o painel frontal `-146,0 mm` e a fan `-123,4 mm`), encostado na **parede direita (`X = +28,0` a `+64,0 mm`)** e rotacionado 180°:
  - Cotovelo 90° apoiado contra `X = +64,0 mm` (saída do cabo da fonte em `Y` alinhada aos prendedores `14A/B`).
  - Pino aponta para `-X` encaixado no DC Jack (`13,4 × 11,4 × 9,0 mm`, abinhas de trava `2,3 mm` a `4,0 mm` da saída).
  - **Saída dos fios em `-X` 100% aberta** (removida a parede final com quinas a 90° que danificava os fios no teste físico).

---

## 4. Módulos de I/O Removíveis (_Slide-In_, folga `0,20 mm`)

### A. Módulo Superior (`10_Modulo_Slide_Topo_IO_Botoes`) + Trava em "L" Parafusada (`16`) + Switch no Topo Traseiro (`02B`)

- **Deslizamento:** entra pela lateral direita (`+X`) nos trilhos de `02A_Topo_Frontal` e é travado mecanicamente pela peça `16_Trava_Formato_L_Placa_USB_P2` via parafusos.
- **Botão Power (`X = -50,0 mm` em `10`):** furo passante justo `Ø 16,0 mm`.
- **Interruptor Caça 12V 20A com tampa vermelha (`02B_Topo_Traseiro`, `X = 0,0 mm`, `Y = +134,5 mm`):** posicionado no topo traseiro (atrás da fan `09D`, girado 90° com comprimento em `X`), mantendo o painel frontal `03B` 100% em mesh limpo! Furo passante **`Ø 11,9 mm`** (calibrado para rosca real de `11,5 mm` deslizar direto sem precisar rosquear no PETG), chaveta `2,6 × 3,0 mm`, rebaixo interno **`28,8 × 16,4 mm`** e parede superior de **`1,8 mm`**.
- **Plaquinha USB 2.0 + P2 + LEDs (`82,1 mm` totais = `60,6 mm` corpo + `21,5 mm` cauda — modelada em `REF_04_Plaquinha_USB_P2_LEDs`):**
  - **Relevo real do PCB (validado em 3D):** cabeças dos USBs a `2,0 mm` da face externa (`Z = 228,0 mm`); PCB à esquerda do USB1 e à direita do USB2 (lado LEDs) a `1,5 mm` abaixo das cabeças; vão reto de `3,5 mm` **apenas entre USB1 e USB2**; **ilha elevada de `15,0 mm` centrada na cabeça do P2** (`+1,2 mm` acima do nível lateral dos USBs) com entalhe de `1,5 mm` à esquerda (`2,5 mm` parede direita / `1,0 mm` parede esquerda). Rasgo geral `3,2 mm` + rebaixo dedicado `rasgo_pcb_ilha_p2` de `4,3 mm` centrado em `c_p2_x`!
  - **P2:** furo `Ø 4,2 mm` (parede `1,0 mm`), rebaixo circular `Ø 6,4 mm`, e rebaixo retangular do corpo quadrado (`7,6 × 6,2 mm`, `4,0 mm` de prof., iniciando `1,5 mm` após a boca do P2).
  - **Conector branco do cabo flat (FPC) na face `-Y` (frente da cauda):** `5,0 × 2,0 mm` (`1,0 mm` abaixo da borda) → rebaixo interno `6,2 × 2,8 mm` na face `-Y` do módulo superior + janela lateral totalmente aberta na face `-Y` do pilar esquerdo da trava em "L" (parafuso M2.5 do pilar esquerdo deslocado para a coluna sólida `+Y`).
  - **LEDs indicadores na face `+Y` (oposta aos USBs/FPC):** 2 pinos reais de `1,5 × 3,0 mm` espaçados por `4,0 mm` (pitch exato `5,5 mm`, peça plástica `12,4 mm` c/ abas de `2,7 mm`, ombro `7,0 mm`, alt. total `11,5 mm`). Janelas ampliadas para **`2,0 × 3,5 mm`** (`+0,5 mm` folga) e berço de **`13,4 × 7,6 × 4,2 mm`** na face `+Y`.
  - **Trava em "L" (`16` / `TESTE_03B`):** perfil 2D contínuo em `XZ` com **canto interno arredondado `R = 6,0 mm`** (concêntrico na parede externa + canaleta curva contínua de `2,05 mm` acompanhando o `L`), **parafusada com `2× M2.5 × 7 mm`**.

### B. Espelho Traseiro da Placa-Mãe (`11_Modulo_Slide_Espelho_Traseiro_IO`)

- **Deslizamento:** desliza verticalmente nos trilhos de `04A_Traseiro_Inferior` e `04B_Traseiro_Superior` (`folga 0,20 mm`).
- **Fidelidade com `TESTE_02`:** tanto `11_Modulo_Slide_Espelho_Traseiro_IO` quanto `TESTE_02_Regua_Portas_Placa_Mae` são gerados pela mesma função `construir_espelho_traseiro_io`.
- **Portas reais da placa calibradas na folha A4 1:1 verdadeira (`c_rj45=13,2 / c_hdmi=46,8 / c_usb3=66,7 / c_sd=90,5 mm`; entrada e ícone USB-C removidos):**
  - **RJ45:** janela do cabo `13,0 × 7,4 mm` + clipe `7,2 × 3,4 mm`, casinha túnel `7,0 mm` (fundo fechado `1,2 mm`) + cavidade interna da carcaça da placa **`20,0 × 8,4 × 3,7 mm`** (`+2,0 mm` de folga de cada lado sobre a carcaça real de `16,0 mm`).
  - **HDMI:** janela `16,4 × 6,7 mm` (_mid-mount_ `3,8` / `2,9 mm`) + **USB 3.0:** janela `15,0 × 7,2 mm` (_mid-mount_ `4,1` / `3,1 mm`) + **SD Card:** `28,8 × 4,2 mm` (ponte sólida de `1,9 mm` entre USB 3.0 e SD) — todos com alívio interno contínuo aprofundado para **`3,1 mm`** (`8,6 mm` de largura), alinhado com `PROF_RASGO_PCB = 3,2 mm` para nenhuma borda de conector bater antes do PCB.
- **Rasgo guia do PCB:** largura **`1,95 mm`**, de `Z = 39,5` a `155,0 mm`.

---

## 5. Pendências / Conferências Finais antes da Próxima Impressão

- [ ] Conferir visualmente no Blender o encaixe de `REF_04_Plaquinha_USB_P2_LEDs` dentro de `10_Modulo_Slide_Topo_IO_Botoes` e `16_Trava_Formato_L_Placa_USB_P2`.
- [ ] Decidir se mantém o interruptor caça grande no topo traseiro (`02B`) ou se prefere trocar por um mini-switch compacto (ex.: KCD11 `15 × 10 mm` ou MTS-102 `Ø 6 mm`) ao lado do botão Power em `10`.
- [ ] Conferir se a boca metálica do leitor de SD Card passa com folga em `28,2 × 3,6 mm`.
