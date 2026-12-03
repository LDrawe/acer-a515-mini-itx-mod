# DOSSIÊ TÉCNICO — PROJETO GABINETE 3D MINI PC / CONSOLE

> **Fonte da Verdade do Projeto (`gabinete3D/`)** — Última atualização: 2026-12-03  
> **Placa-Mãe de Referência:** Acer Aspire A515-51G (Compal C5V01 LA-E892P)  
> **Inspiração Estética:** DeepCool CH160 (torre compacta estreita, sem vidro lateral e sem alça superior)  
> **Material:** PETG | **Envelope da Impressora:** `256 × 256 × 256 mm`

---

## 1. Estrutura Modular do Código (Blender 5.3 / `bpy` + `bmesh`)

Para rodar no Blender, basta abrir ou colar [main.py](file:///c:/Users/Eduardo/Desktop/Pessoal/gabinete3D/main.py) na aba *Scripting* e executar (`Alt + P`). Ele adiciona a pasta ao `sys.path` e faz `importlib.reload()` de todos os módulos automaticamente:

| Arquivo | Responsabilidade |
| :--- | :--- |
| [main.py](file:///c:/Users/Eduardo/Desktop/Pessoal/gabinete3D/main.py) | Orquestrador, auto-reload e organização das 5 coleções no Outliner. |
| [config.py](file:///c:/Users/Eduardo/Desktop/Pessoal/gabinete3D/config.py) | Parâmetros globais, tolerâncias, coordenadas de juntas, portas, parafusos (`P1, P2, P5, P6`), switch frontal e Step-Down. |
| [utils.py](file:///c:/Users/Eduardo/Desktop/Pessoal/gabinete3D/utils.py) | Setup da cena em `mm`, coleções, materiais, extrusões 2D BMesh, booleanas `EXACT`, espigas, travas borboleta e malha quadrada. |
| [paineis.py](file:///c:/Users/Eduardo/Desktop/Pessoal/gabinete3D/paineis.py) | 16 painéis estruturais (`01A`–`06D`), malhas quadradas, trilhos fêmea *slide-in*, espigas e 16 cavidades cegas de travas borboleta. |
| [io_modular.py](file:///c:/Users/Eduardo/Desktop/Pessoal/gabinete3D/io_modular.py) | Módulos deslizantes (`10_Modulo_Slide_Topo_IO_Botoes`, `11_Modulo_Slide_Espelho_Traseiro_IO`) e trava em "L" (`16_Trava_Formato_L_Placa_USB_P2`). |
| [modulos_internos.py](file:///c:/Users/Eduardo/Desktop/Pessoal/gabinete3D/modulos_internos.py) | Pés (`08A–D`), suportes de fans (`09A–D`), 2 abraçadeiras parafusadas da fonte com enrolador "T" (`07A/07B`), suporte do Step-Down (`18`), standoffs (`12_P1/P2/P5/P6`), prendedores (`14A/B`), suporte de chão DC (`15`) e 16 travas borboleta (`17A–P`). |
| [referencias.py](file:///c:/Users/Eduardo/Desktop/Pessoal/gabinete3D/referencias.py) | Modelos 3D não impressos: `REF_01_Placa_Mae_Completa_Unica`, `REF_02_Interruptor_Fans_12V` e `REF_03_StepDown_DC_Visor`. |
| [testes.py](file:///c:/Users/Eduardo/Desktop/Pessoal/gabinete3D/testes.py) | Peças de teste finas/econômicas em `Z = 0` (`TESTE_01` a `TESTE_08`, substituindo a caixa antiga da fonte por aro fino `6 mm` e deixando `TESTE_07` só com 3 hastes mínimas), em `X = +320 mm` e `X = +530 mm`. |
| [gerar_gabarito_a4.py](file:///c:/Users/Eduardo/Desktop/Pessoal/gabinete3D/gerar_gabarito_a4.py) | Gerador do gabarito 1:1 em folha A4 ([gabarito_placa_A4_1x1.pdf](file:///c:/Users/Eduardo/Desktop/Pessoal/gabinete3D/gabarito_placa_A4_1x1.pdf)) com plano cartesiano milimétrico p/ aferição física dos furos da placa-mãe. |

---

## 2. Dimensões Gerais, Juntas e Ventilação

* **Dimensões externas:** `140,0 mm (X)` × `304,0 mm (Y)` × `216,0 mm (Z, sem pés de 14 mm)`. Internos: `128,0 mm (X)` × `204,0 mm (Z)`.
* **Espessura das paredes:** `6,0 mm` em todos os 16 painéis.
* **Cortes simétricos:** Vertical em `Y = 0,0 mm`; horizontal mediano em `Z = 122,0 mm`.
* **Espigas (pinos estruturais):** `8,0 × 3,6 mm`, profundidade `3,2 mm`, folga justa `0,08 mm`.
* **Travas Borboleta (Press-Fit sem cola):**
  * 16 cavidades cegas de `3,2 mm` apenas na face interna da parede de `6,0 mm` (mantendo `2,8 mm` intactos por fora).
  * Peças separadas (`17A`–`17P`) deitadas no plano `XY` (`3,0 mm` de espessura), folga radial de `0,12 mm` e chanfro de entrada de `0,5 mm`.
* **Malha quadrada unificada:** furos `3,2 × 3,2 mm`, passo `4,8 mm`. Aplicada na Base, Topo, Frontal (agora 100% preenchido em `03A` e `03B`), Traseira e Lateral Direita (`06A–D`). Apenas a Lateral Esquerda (`05A–D`) é 100% lisa para montar a placa-mãe.
* **Refrigeração:** 4 ventoinhas `120 × 120 × 25 mm` (2 Base, 2 Topo em `Y = ±62,0 mm`) + 19 frestas de exaustão do radiador no topo frontal (`02A`, `iy = -11` a `+7`, alinhadas na frente com o mesh da fan).
  * *Folga validada:* `5,95 mm` livres entre `16_Trava_Formato_L_Placa_USB_P2` (`Y_max = -128,75 mm`) e `09C_Plataforma_Fan` (`Y_min = -122,80 mm`); `6,75 mm` livres até a ventoinha física (`Y_min = -122,00 mm`).

---

## 3. Hardware Interno, Fonte e Roteamento DC

* **Placa-Mãe (`LA-E892P`):** `246,5 × 144,0 mm` (calibrada no gabarito A4 1:1 com traçado real da placa: borda inferior reta = `130,0 mm`, degrau traseiro = `17,5 mm`, altura acima de `Z=0` = `139,0 mm`).
  * **4 Standoffs calibrados pelo traçado na micro-grade de 1 mm (`P1, P2, P5, P6` — `P3` e `P4` removidos):** base `Ø 5,5 × 4,5 mm` (obrigatório `4,5 mm` para os conectores traseiros de até `4,0 mm` na face `-X` não colidirem na parede esquerda), rosca M2.0 `Ø 2,0 mm`.
  * **`P1` e `P2` (furos superiores de `Ø 3,0 mm` na placa):** topo plano **sem colarinho** (`(54,3; 135,4)` e `(111,5; 135,5) mm` a partir da borda traseira e `Z=0`).
  * **`P5` e `P6` (furos inferiores de `Ø 4,0 mm` na placa):** com **colarinho centralizador `Ø 3,65 × 1,0 mm`** (`(117,2; 4,0)` e `(184,5; 46,6) mm`).
  * **`TESTE_07_Grafo_4_Parafusos`:** caminho mínimo puro com apenas **3 hastes finas** (`2,0 × 1,8 mm`) ligando `P6-P5-P2-P1` (removido o braço extra do I/O).
* **Suporte da Fonte em 2 Abraçadeiras em "U" Parafusadas (`07A` e `07B` — `4× M2.5 × 7 mm`):**
  * Substituiu a caixa fechada por 2 aros em "U" parafusados através da parede direita `06B` (cabeças embutidas por fora `Ø 5,6 × 3,5 mm` + passante `Ø 2,9 mm` + rosca direta `Ø 2,2 mm` no PETG), garantindo ventilação 360° e resistência total ao peso e ao tira-e-bota do cabo AC.
  * **`07A_Abracadeira_Fonte_Frontal_Enrolador`:** possui batente frontal de `5,0 mm` com rasgo em "U" (`Ø 11,2 mm`) + **enrolador de cabos em "T"** integrado em peça única.
  * **`07B_Abracadeira_Fonte_Traseira`:** segundo aro em "U" próximo à tomada AC (alinhado com o rebaixo traseiro de `3,4 mm` em `04A`, total `109,0 mm`).
* **Suporte do Módulo Step-Down DC-DC (`18_Suporte_StepDown_DC` — `2× M2.5 × 7 mm`):**
  * Fixado na parede direita frente-cima **`06C_Lat_Dir_Sup_Frontal`** (`Y = -68,0 mm`, `Z = 160,0 mm`, abaixo da fan superior `09C`) para módulo `51,0 × 20,0 × 26,2 mm` (cavidade `51,6 × 20,4 × 26,8 mm`).
  * **Janelinha externa em `06C`** (`36,0 × 16,0 mm`) para visualizar o visor de voltagem de fora, com aberturas amplas nas duas pontas para os fios IN/OUT e ventilação traseira.
* **Mapa de Parafusos do Notebook (Estoque Disponível):**
  * `2× M2 × 4 mm` → `P1` e `P2` da placa-mãe.
  * `2× M2.5 × 5 mm` → `P5` e `P6` da placa-mãe (sobram `3× M2.5 × 5 mm` + `4× M2 × 3 mm`).
  * `8× M2.5 × 7 mm` → `4×` Abraçadeiras da Fonte (`07A/07B`) + `2×` Trava em "L" da Plaquinha USB (`16`) + `2×` Suporte do Step-Down (`18`) — sobram `8× M2.5 × 7 mm` reservas!
* **Prendedores de cabo (`14A/14B`):** na parede direita `06A` (`Y = -55` e `-105 mm`, `Z = 59,5 mm`) para cabo `4,2 mm`.
* **Suporte de Chão do DC Jack + Plugue L 90° (`15_Suporte_Chao_DC_Jack_33mm`):**
  * Fixado no chão (`01A_Base_Frontal`, `Y = -135,0 mm`, entre o painel frontal `-146,0 mm` e a fan `-123,4 mm`), encostado na **parede direita (`X = +28,0` a `+64,0 mm`)** e rotacionado 180°:
  * Cotovelo 90° apoiado contra `X = +64,0 mm` (saída do cabo da fonte em `Y` alinhada aos prendedores `14A/B`).
  * Pino aponta para `-X` encaixado no DC Jack (`13,4 × 11,4 × 9,0 mm`, abinhas de trava `2,3 mm` a `4,0 mm` da saída).
  * **Saída dos fios em `-X` 100% aberta** (removida a parede final com quinas a 90° que danificava os fios no teste físico).

---

## 4. Módulos de I/O Removíveis (*Slide-In*, folga `0,20 mm`)

### A. Módulo Superior (`10_Modulo_Slide_Topo_IO_Botoes`) + Trava em "L" Parafusada (`16`) + Switch Frontal (`03B`)
* **Deslizamento:** entra pela lateral direita (`+X`) nos trilhos de `02A_Topo_Frontal` e é travado mecanicamente pela peça `16_Trava_Formato_L_Placa_USB_P2` via parafusos.
* **Botão Power (`X = -50,0 mm` em `10`):** furo passante justo `Ø 16,0 mm` (folga ampla agora que o switch foi para a frente).
* **Interruptor Caça 12V 20A com tampa vermelha (`03B_Frontal_Superior`, `X = 0,0 mm`, `Z = 178,0 mm`):** realocado para a frente superior (estilo painel de caça, 100% abaixo da fan `09C` com `>140 mm` livres atrás!), furo `Ø 12,3 mm`, chaveta `3,2 × 2,6 mm` (capa abre p/ cima), rebaixo interno **`16,4 × 28,8 mm`** (`15,7 × 28,0 × 20,0 mm` reais + folga), parede frontal de **`1,8 mm`** para a porca M12 dar rosca firme.
* **Plaquinha USB 2.0 + P2 + LEDs (`82,1 mm` totais = `60,6 mm` corpo + `21,5 mm` cauda):**
  * **P2:** furo `Ø 4,2 mm` (parede `1,0 mm`), rebaixo circular `Ø 6,4 mm`, e **rebaixo retangular do corpo quadrado** (`7,6 × 6,2 mm`, baseado nos `7,1 × 5,0 mm` medidos, iniciando `1,5 mm` após a boca do P2).
  * **Conector branco do cabo flat (FPC) na cauda:** `5,0 mm` (comprimento) × `2,0 mm` (altura na face `+Y` do PCB), iniciando `1,0 mm` abaixo da borda do PCB → rebaixo interno `6,2 × 2,8 mm` no módulo superior + **janela lateral totalmente aberta na face `+Y` do pilar esquerdo** da trava em "L" para entrada livre do cabo flat.
  * **LEDs indicadores:** furinhos `1,5 × 3,0 mm` (espaçamento `2,7 mm`) e berço (`12,5 × 8,0 mm`, prof. `4,2 mm`) posicionados na **borda inferior (`-Y`)** dos USBs.
  * **Trava em "L" (`16` / `TESTE_03B`):** perfil 2D único contínuo em `XZ`, **parafusada com `2× M2.5 × 7 mm`** (1 vertical pela coluna traseira `-Y` do pilar esquerdo de `7,0 mm` + 1 horizontal pela parede direita `06C` no pilar direito de `6,0 mm`).

### B. Espelho Traseiro da Placa-Mãe (`11_Modulo_Slide_Espelho_Traseiro_IO`)
* **Deslizamento:** desliza verticalmente nos trilhos de `04A_Traseiro_Inferior` e `04B_Traseiro_Superior` (`folga 0,20 mm`).
* **Portas (de cima para baixo):** RJ45 (casinha túnel `7,0 mm` + alívio interno `18,0 × 7,4 × 2,4 mm` para a borda de `16 mm`) → USB-C → HDMI (*mid-mount* `2,3 mm`) → USB 3.0 (*mid-mount* `2,5 mm`) → SD Card (`28,2 × 3,6 mm`, centro preservado em `82,70 mm`).
* **Rasgo guia do PCB:** largura **`1,95 mm`** (calibrado para PETG), estendido `18,6 mm` além do fim do SD Card na `TESTE_02` (`128,0 mm` totais) e de `Z = 39,5` a `155,0 mm` no módulo `11`.

---

## 5. Pendências / Conferências Finais antes da Próxima Impressão
- [ ] Medir o bloquinho preto dos 2 LEDs na ponta da plaquinha USB (validar se cabe com folga no berço `12,5 × 8,0 × 4,2 mm` na face `-Y`).
- [ ] Conferir na plaquinha USB encaixada na `TESTE_03A` quantos `mm` ficam sobrando para fora da régua (corpo `14,6 mm` / cauda `28,1 mm` + `1,6 mm` canaleta na trava) e se a elevação do PCB após o P2 passa de `0,7 mm`.
- [ ] Conferir se a boca metálica do leitor de SD Card passa com folga em `28,2 × 3,6 mm`.
