# ==============================================================================
# CONFIGURAÇÕES E PARÂMETROS GLOBAIS DO PROJETO (Unidades em mm)
# Gabinete 3D Mini PC / Console — Placa-Mãe Acer Aspire A515-51G (LA-E892P)
# ==============================================================================
import math

# 1. Dimensões Externas e Estrutura Principal
LARGURA_X = 140.0         # Largura externa (128.0 mm livres internos)
PROFUNDIDADE_Y = 304.0    # 30,4 cm externos (divididos simetricamente em Y = 0.0 mm)
ALTURA_Z = 216.0          # Altura estrutural sem os pés (204.0 mm internos entre base e topo)
ESP_PAREDE = 6.0          # Paredes estruturais de 6.0 mm
ALTURA_PE = 14.0          # Altura dos 4 pés modulares

Y_CORTE_UNICO = 0.0       # Corte vertical central 100% simétrico

# 2. Conectores Estruturais Retangulares (Espigas)
LARG_PINO_LONGO = 8.0
ESP_PINO_CURTO = 3.6
COMP_PINO = 3.2
TOLERANCIA_JUSTA = 0.08   # Folga justa de 0.08 mm a 0.10 mm

# 3. Travas Borboleta (Butterfly / Dovetail Keys) nos Painéis Divididos
COMP_MEIO_BORBOLETA = 6.8       # 6.8 mm para cada lado da junta (13.6 mm totais)
LARG_MAX_BORBOLETA = 9.6        # Largura máxima na ponta da cauda de andorinha
LARG_CINTURA_BORBOLETA = 5.2    # Largura estreita no centro (cintura)
PROF_CAVIDADE_BORBOLETA = 3.2   # Cavidade cega de 3.2 mm (mantém 2.8 mm intactos na face externa)
ESP_PECA_BORBOLETA = 3.0        # Espessura da trava macho impressa deitada
TOLERANCIA_RADIAL_BORBOLETA = 0.12  # Folga radial Press-Fit p/ PETG
CHANFRO_ENTRADA_BORBOLETA = 0.5     # Bevel de 0.5 mm nas bordas de inserção

# 4. Módulos Deslizantes Removíveis (Slide-In: Topo e Espelho Traseiro I/O)
FOLGA_SLIDE_MODULO = 0.20       # Folga de 0.2 mm nos trilhos/ranhuras deslizantes
PROF_TRILHO_SLIDE = 1.8         # Profundidade da ranhura do trilho (lingueta = 1.6 mm)
ESP_TRILHO_SLIDE = 2.2          # Espessura da ranhura no centro da parede de 6 mm (lingueta = 1.8 mm)

# 5. Ventoinhas de 120 mm (4 unidades: 2 Base, 2 Topo)
TAM_FAN_120 = 120.0
ESP_FAN_120 = 25.0
VAO_ENCAIXE_FAN = 120.4
ESP_PAREDE_MOLDURA_FAN = 3.8
ABA_APOIO_FAN = 6.5
X_CENTRO_FANS = 0.0
CENTROS_Y_FANS = [-62.0, 62.0]
Y_PINOS_ALINHADOS_FRENTE = [-96.0, -28.0]
Y_PINOS_ALINHADOS_TRAS   = [ 28.0,  96.0]

# 6. Malha de Ventilação (Mesh Quadrado Unificado)
LADO_MESH_QUADRADO_FAN = 110.0
TAM_FURO_MESH_PAREDE = 3.2
PASSO_MESH_PAREDE = 4.8

# 7. Fonte de Alimentação Integrada à Parede Direita (06B)
LARGURA_FONTE_X = 30.6
ALTURA_FONTE_Z = 46.8
PROF_REBAIXO_TRASEIRO_FONTE = 3.4
COMP_TOTAL_ENCAIXE_FONTE = 109.0
COMP_FONTE_Y = COMP_TOTAL_ENCAIXE_FONTE - PROF_REBAIXO_TRASEIRO_FONTE  # 105.6 mm
ESP_PAREDE_FONTE = 4.2
Z_ELEVACAO_FONTE = 30.0
DIAM_CABO_FONTE = 11.2

# Enrolador em "T" integrado na face frontal externa do suporte da fonte
COMP_HASTE_ENROLADOR_Y = 12.0
LARG_HASTE_ENROLADOR_X = 18.0
ALT_HASTE_ENROLADOR_Z  = 6.5
ESP_ABA_ENROLADOR_Y    = 3.0
LARG_ABA_ENROLADOR_X   = 24.0
ALT_ABA_ENROLADOR_Z    = 15.0

# 7B. Parafusos de Notebook (M2.5 x 7 mm p/ suportes internos através de paredes de 6.0 mm)
DIAM_CABECA_M25   = 5.6         # Bolso escareado na face externa (cabeça fica 100% embutida)
PROF_EMBUTIDO_M25 = 3.5         # Deixa 2.5 mm de parede -> sobra 4.5 mm de rosca ativa no suporte!
DIAM_PASSANTE_M25 = 2.9         # Furo passante no restante da parede de 2.5 mm
DIAM_ROSCA_M25    = 2.2         # Furo de rosca direta no PETG (imprime ~1.9 mm -> trava firme M2.5)

# 7C. Módulo Step-Down DC-DC com Visor (na Parede Direita Superior Frontal 06C com Janelinha!)
COMP_STEPDOWN_Y = 51.6          # 51.0 mm reais + 0.6 mm folga
LARG_STEPDOWN_X = 20.4          # 20.0 mm reais (com visor) + 0.4 mm folga
ALT_STEPDOWN_Z  = 26.8          # 26.2 mm reais + 0.6 mm folga
Y_STEPDOWN      = -68.0         # Centralizado na parede direita 06C (perto do switch e da fan topo)
Z_STEPDOWN      = 160.0         # Abaixo da plataforma 09C (194.6 mm) e acima do corte (122.0 mm)
JANELA_VISOR_SD_Y = 36.0        # Janelinha em 06C p/ enxergar o visor LED e ajustar o potenciômetro
JANELA_VISOR_SD_Z = 16.0

# Prendedor de Fio para cabo de 4.2 mm
DIAM_FIO_FONTE = 4.8
BOCA_FIO_FONTE = 4.3

# 8. Suporte de Chão do DC Jack + Plugue em "L" (90°) da Fonte
LARG_CORRIGIDA_JACK_X = 11.4    # Largura horizontal do DC Jack
COMP_CORRIGIDO_JACK_Z = 13.4    # Comprimento do DC Jack ao longo do eixo de encaixe
COMP_CORPO_L_ABAIXO_Z = 20.4    # Comprimento do corpo do plugue 90° ao longo do eixo de encaixe
PROF_DC_JACK_Y = 9.0            # Altura vertical do DC Jack apoiado no chão
ALT_ABINHA_DC_Z = 2.3           # Espessura das abinhas laterais de trava do DC Jack
DIAM_PLUG_L_FONTE = 11.5        # Diâmetro do plugue em "L" da fonte

# 9. Botão Power no Topo (02A) + Interruptor Caça 12V 20A no Painel Frontal Superior (03B)
DIAM_FURO_POWER = 16.0          # Exatos 16.0 mm (encaixe firme)
RAIO_BOTAO = DIAM_FURO_POWER / 2.0  # 8.00 mm
X_BOTAO_POWER = -50.0           # Centralizado no espaço livre esquerdo do módulo superior (sem switch!)

# Interruptor Caça 12V 20A (real: 28.0 mm comp x 15.7 mm larg x 20.0 mm alt) -> montado em 03B!
DIAM_FURO_SWITCH_FAN = 12.3     # Rosca M12 padrão (12.0 mm + tolerância)
LARG_REBAIXO_SWITCH_X = 16.4    # 15.7 mm reais + 0.7 mm folga PETG
ALT_REBAIXO_SWITCH_Z  = 28.8    # 28.0 mm reais + 0.8 mm folga PETG
PROF_CORPO_SWITCH_Y   = 20.0    # Altura/profundidade real do corpo preto do switch
PAREDE_Z_SWITCH_FAN   = 1.8     # Parede de 1.8 mm na frente (03B) p/ a porca M12 dar rosca c/ folga
X_SWITCH_FRONTAL      = 0.0     # Centralizado na frente superior (03B) — estilo painel de caça!
Z_SWITCH_FRONTAL      = 178.0   # 100% abaixo da plataforma da fan 09C (194.6 mm) -> >140 mm livres atrás!

# 10. Standoffs Fêmea da Placa-Mãe (4 pontos calibrados pela foto c/ régua: P1, P2, P5, P6 — sem P3 e sem P4)
DIAM_BASE_STANDOFF = 5.5
ALT_BASE_STANDOFF  = 4.5          # OBRIGATÓRIO 4.5 mm (conectores na face -X avançam até 4.0 mm!)
DIAM_TOPO_STANDOFF = 3.65         # Colarinho p/ P5/P6 (furos de 4.0 mm na placa, mais justo que 3.5 mm)
ALT_TOPO_STANDOFF  = 1.0          # P1 e P2 (furos de 3.0 mm) usam topo plano SEM colarinho
DIAM_FURO_PARAFUSO = 2.0          # Imprime ~1.6 mm no PETG -> rosca firme p/ parafusos M2.0
RAIO_FURO_PLACA    = 2.0
STANDOFFS_COM_COLARINHO = {"P5", "P6"}

X_JUNTA_ESQ_INTERNA = -LARGURA_X / 2.0 + ESP_PAREDE        # -64.0 mm
X_FACE_PCB = X_JUNTA_ESQ_INTERNA + ALT_BASE_STANDOFF       # -59.5 mm
ESP_PCB_PLACA = 1.5
ESP_RASGO_PCB = 1.95      # Folga calibrada p/ PETG receber o PCB de 1.5 mm sem travar
PROF_RASGO_PCB = 3.2

MOSTRAR_MODELOS_REFERENCIA = True

# 11. Conectores Traseiros da Placa-Mãe (RJ45 -> USB-C -> HDMI -> USB 3.0 -> SD Card)
COMP_CARCACA_RJ45 = 16.0
ALT_CARCACA_RJ45_PLACA = 4.0
COMP_FURO_CABO_RJ45 = 12.0
BORDA_LAT_CARCACA_RJ45 = 2.0
BORDA_BASE_CARCACA_RJ45 = 1.25
ALT_BASE_FURO_RJ45 = 6.8
ALT_CLIP_FURO_RJ45 = 3.0
COMP_CLIP_FURO_RJ45 = 6.5
PROF_CASINHA_RJ45_Y = 7.0

DIST_CARCACA_RJ45_USBC = 3.0
ALT_USBC = 9.0
LARG_USBC = 3.4

DIST_USBC_HDMI = 5.6
ALT_HDMI = 14.2
LARG_TOTAL_HDMI = 5.5
ACIMA_PCB_HDMI = 3.2
AFUNDADO_PCB_HDMI = LARG_TOTAL_HDMI - ACIMA_PCB_HDMI  # 2.3 mm

DIST_HDMI_USB3 = 6.0
ALT_USB3 = 13.2
LARG_TOTAL_USB3 = 6.0
ACIMA_PCB_USB3 = 3.5
AFUNDADO_PCB_USB3 = LARG_TOTAL_USB3 - ACIMA_PCB_USB3  # 2.5 mm

DIST_USB3_SD = 4.0
ALT_SD_NOMINAL = 27.4
ALT_SD = 28.2             # +0.8 mm de folga no comprimento do leitor SD Card
LARG_SD = 3.6             # +0.6 mm de folga na largura do leitor SD Card

pos_borda_sup_buraco_rj45 = 0.0
c_rj45 = pos_borda_sup_buraco_rj45 + (COMP_FURO_CABO_RJ45 / 2.0)                        # 6.00 mm
pos_borda_usbc = COMP_FURO_CABO_RJ45 + BORDA_LAT_CARCACA_RJ45 + DIST_CARCACA_RJ45_USBC  # 17.00 mm
c_usbc = pos_borda_usbc + (ALT_USBC / 2.0)                                              # 21.50 mm
pos_borda_hdmi = pos_borda_usbc + ALT_USBC + DIST_USBC_HDMI                             # 31.60 mm
c_hdmi = pos_borda_hdmi + (ALT_HDMI / 2.0)                                              # 38.70 mm
pos_borda_usb3 = pos_borda_hdmi + ALT_HDMI + DIST_HDMI_USB3                             # 51.80 mm
c_usb3 = pos_borda_usb3 + (ALT_USB3 / 2.0)                                              # 58.40 mm
pos_borda_sd = pos_borda_usb3 + ALT_USB3 + DIST_USB3_SD                                 # 69.00 mm
c_sd = pos_borda_sd + (ALT_SD_NOMINAL / 2.0)                                            # 82.70 mm (centro preservado!)

# 12. Plaquinha USB 2.0 + P2 em formato de "L" + LEDs Indicadores
LARG_USB2, ALT_USB2 = 13.2, 6.2
DIST_ENTRE_BORDAS_USB2 = 7.7
DIST_BORDA_USB2_P2 = 9.5
DIAM_P2 = 6.0
LARG_CORPO_QUAD_P2_X = 7.6    # 7.1 mm reais + 0.5 mm folga PETG
ALT_CORPO_QUAD_P2_Y  = 6.2    # 5.0 mm reais + folga nos dois lados
DIST_INICIO_QUAD_P2_Z = 1.5   # Corpo quadrado começa 1.5 mm abaixo da boca do P2

# Conector branco do cabo flat (FPC) na extremidade da cauda em "L"
COMP_FPC_CAUDA_X      = 6.2   # 5.0 mm reais + folga lateral
ALT_FPC_CAUDA_Y       = 2.8   # 2.0 mm reais acima da face +Y do PCB + folga
DIST_BORDA_PCB_FPC_Z  = 1.0   # Começa 1.0 mm abaixo da borda frontal do PCB

COMP_TOTAL_PLACA_USB_X = 82.1
COMP_CAUDA_L_USB_X     = 21.5
COMP_BERCO_ANTES_DESC  = 60.6
LARG_CAUDA_L_USB_Y     = 30.5
DEGRAU_DESCIDA_L_USB_Y = 13.5
LARG_CORPO_USB_Y       = 17.0

LARG_PECA_LED_X  = 11.5
PROF_PECA_LED_Y  = 7.0
LARG_JANELA_LED  = 3.0        # Comprimento em Y (alinhado na parte de baixo -Y dos USBs)
ALT_JANELA_LED   = 1.5        # Largura em X
DIST_JANELAS_LED = 2.7
PROF_REBAIXO_LED = 4.2

ESP_PILAR_ESQ_USB = 7.0         # Pilar robusto p/ rosca vertical M2.5 x 7 mm (sem pino frágil!)
ESP_PILAR_DIR_USB = 6.0         # Pilar robusto p/ rosca horizontal M2.5 x 7 mm na parede 06C!

# ==============================================================================
# 13. COORDENADAS DERIVADAS DE JUNTAS, CORTES E PARAFUSOS DA PLACA
# ==============================================================================
z_junta_base = ALTURA_PE + ESP_PAREDE               # 20.0 mm
z_junta_topo = ALTURA_PE + ALTURA_Z - ESP_PAREDE    # 224.0 mm

altura_vert_total = z_junta_topo - z_junta_base     # 204.0 mm
Z_OFFSET_CORTE_HORIZ = altura_vert_total / 2.0      # 102.0 mm
z_corte_horiz = z_junta_base + Z_OFFSET_CORTE_HORIZ # 122.0 mm

alt_inf = z_corte_horiz - z_junta_base              # 102.0 mm
z_inf_c = z_junta_base + (alt_inf / 2.0)
alt_sup = z_junta_topo - z_corte_horiz              # 102.0 mm
z_sup_c = z_corte_horiz + (alt_sup / 2.0)

y_ext_frente = -PROFUNDIDADE_Y / 2.0                # -152.0 mm
y_ext_tras = PROFUNDIDADE_Y / 2.0                   # +152.0 mm
y_junta_frente = y_ext_frente + ESP_PAREDE          # -146.0 mm
y_junta_tras = y_ext_tras - ESP_PAREDE              # +146.0 mm

comp_tb_frente = Y_CORTE_UNICO - y_ext_frente       # 152.0 mm
y_c_tb_frente = (y_ext_frente + Y_CORTE_UNICO) / 2.0
comp_tb_tras = y_ext_tras - Y_CORTE_UNICO           # 152.0 mm
y_c_tb_tras = (Y_CORTE_UNICO + y_ext_tras) / 2.0

comp_lat_frente = Y_CORTE_UNICO - y_junta_frente    # 146.0 mm
y_c_lat_frente = (y_junta_frente + Y_CORTE_UNICO) / 2.0
comp_lat_tras = y_junta_tras - Y_CORTE_UNICO        # 146.0 mm
y_c_lat_tras = (Y_CORTE_UNICO + y_junta_tras) / 2.0

x_junta_esq = X_JUNTA_ESQ_INTERNA                   # -64.0 mm
x_junta_dir = LARGURA_X / 2.0 - ESP_PAREDE          # +64.0 mm
x_esq_c = -LARGURA_X / 2.0 + ESP_PAREDE / 2.0       # -67.0 mm
x_dir_c = LARGURA_X / 2.0 - ESP_PAREDE / 2.0        # +67.0 mm

z_base_c = ALTURA_PE + ESP_PAREDE / 2.0             # 17.0 mm
z_topo_c = ALTURA_PE + ALTURA_Z - ESP_PAREDE / 2.0  # 227.0 mm

y_f_c = y_ext_frente + ESP_PAREDE / 2.0             # -149.0 mm
y_tras_c = y_ext_tras - ESP_PAREDE / 2.0            # +149.0 mm

rot_z = (0.0, 0.0, 0.0)
rot_y = (math.pi / 2.0, 0.0, 0.0)
rot_x = (0.0, math.pi / 2.0, 0.0)

z_base_pcb_real = z_junta_base + 27.0               # 47.0 mm (borda reta inferior de 130 mm)
z_fundo_degrau_177 = z_base_pcb_real - 5.0          # 42.0 mm (degrau traseiro de 17.5 mm)
z_topo_borda_112 = z_fundo_degrau_177 + 112.0       # 154.0 mm
z_topo_pcb_real = z_base_pcb_real + 139.0           # 186.0 mm (altura real validada no gabarito A4)
z_vale_59cm = z_base_pcb_real + 4.4                 # 51.4 mm

y_borda_dir_pcb = y_junta_tras + 1.5                # +147.5 mm (borda reta traseira do I/O)

z_topo_rj45 = z_topo_borda_112 - BORDA_LAT_CARCACA_RJ45  # 152.0 mm
z_rj45_real = z_topo_rj45 - c_rj45                  # 146.00 mm
z_usbc_real = z_topo_rj45 - c_usbc                  # 130.50 mm
z_hdmi_real = z_topo_rj45 - c_hdmi                  # 113.30 mm
z_usb3_real = z_topo_rj45 - c_usb3                  #  93.60 mm
z_sd_real   = z_topo_rj45 - c_sd                    #  69.30 mm

# Coordenadas reais extraídas diretamente das marcações de caneta na micro-grade 1 mm do gabarito A4:
#   P1:  54.3 mm da borda traseira | 135.4 mm acima de Z=0 (furo Ø 3.0 mm)
#   P2: 111.5 mm da borda traseira | 135.5 mm acima de Z=0 (furo Ø 3.0 mm)
#   P5: 117.2 mm da borda traseira |   4.0 mm acima de Z=0 (furo Ø 4.0 mm)
#   P6: 184.5 mm da borda traseira |  46.6 mm acima de Z=0 (furo Ø 4.0 mm)
y_p1 = y_borda_dir_pcb - 54.3                       #  93.20 mm
z_p1 = z_base_pcb_real + 135.4                      # 182.40 mm

y_p2 = y_borda_dir_pcb - 111.5                      #  36.00 mm
z_p2 = z_base_pcb_real + 135.5                      # 182.50 mm

y_p5 = y_borda_dir_pcb - 117.2                      #  30.30 mm
z_p5 = z_base_pcb_real + 4.0                        #  51.00 mm

y_p6 = y_borda_dir_pcb - 184.5                      # -37.00 mm
z_p6 = z_base_pcb_real + 46.6                       #  93.60 mm

COORDENADAS_PARAFUSOS_PLACA = {
    "P1": (y_p1, z_p1),
    "P2": (y_p2, z_p2),
    "P5": (y_p5, z_p5),
    "P6": (y_p6, z_p6),
}

# Coordenadas da Fonte
x_centro_fonte = x_junta_dir - (LARGURA_FONTE_X / 2.0)                  # +48.7 mm
x_parede_esq_fonte = x_junta_dir - LARGURA_FONTE_X - (ESP_PAREDE_FONTE / 2.0)
z_base_ext_suporte = z_junta_base + Z_ELEVACAO_FONTE                    # 50.0 mm
z_chao_interno_fonte = z_base_ext_suporte + ESP_PAREDE_FONTE            # 54.2 mm
z_centro_fonte = z_chao_interno_fonte + (ALTURA_FONTE_Z / 2.0)          # 77.6 mm

larg_suporte_sem_parede_dir = LARGURA_FONTE_X + ESP_PAREDE_FONTE        # 34.8 mm
x_c_bloco_suporte = x_junta_dir - (larg_suporte_sem_parede_dir / 2.0)   # 46.6 mm
comp_ext_suporte = COMP_FONTE_Y + ESP_PAREDE_FONTE                      # 109.8 mm
alt_ext_suporte = ESP_PAREDE_FONTE + ALTURA_FONTE_Z                     # 51.0 mm

y_centro_suporte = y_junta_tras - (comp_ext_suporte / 2.0)              # 91.1 mm
z_centro_bloco_suporte = z_base_ext_suporte + (alt_ext_suporte / 2.0)   # 75.5 mm
y_parede_frente_suporte = y_junta_tras - COMP_FONTE_Y - (ESP_PAREDE_FONTE / 2.0)  # 38.3 mm
y_face_ext_frente_fonte = y_junta_tras - comp_ext_suporte               # 36.2 mm
z_furo_cabo = z_chao_interno_fonte + (ALTURA_FONTE_Z * 0.45)            # 75.26 mm

# Coordenadas do Módulo Superior de I/O e Botões
y_io_topo = -134.5
LARG_MOD_TOPO_Y = 21.0
X_INI_MOD_TOPO  = -64.0
X_FIM_MOD_TOPO  = LARGURA_X / 2.0   # +70.0 mm (entra deslizando pela direita)

# Coordenadas do Módulo Espelho Traseiro de I/O
X_INI_ESPELHO_TRAS = -63.6
X_FIM_ESPELHO_TRAS = -46.0
Z_INI_ESPELHO_TRAS = 39.0
Z_FIM_ESPELHO_TRAS = 156.0

# Posição base da Grade Organizada de Peças de Teste (+250 mm além da borda externa do gabinete)
X_GRADE_TESTES_COL1 = 320.0   # +250 mm além da borda direita externa (X = +70 mm) do gabinete
X_GRADE_TESTES_GRAFO = 530.0  # Coluna exclusiva para o Grafo de Parafusos (zero sobreposição)
