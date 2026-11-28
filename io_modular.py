# ==============================================================================
# MÓDULOS DE CONEXÕES REMOVÍVEIS (SLIDE-IN COM FOLGA DE 0.20 MM):
# - 10_Modulo_Slide_Topo_IO_Botoes (Power 16.3mm + ASW-07D 12.2mm + USB/P2/LEDs)
# - 11_Modulo_Slide_Espelho_Traseiro_IO (RJ45 7mm + USB-C + HDMI + USB 3.0 + SD)
# - 16_Trava_Formato_L_Placa_USB_P2
# ==============================================================================
import bpy
import math
from config import (
    ESP_PAREDE, FOLGA_SLIDE_MODULO, PROF_TRILHO_SLIDE, ESP_TRILHO_SLIDE,
    RAIO_BOTAO, X_BOTAO_POWER,
    DIAM_FURO_SWITCH_FAN, LARG_REBAIXO_SWITCH_X, COMP_REBAIXO_SWITCH_Y,
    PAREDE_Z_SWITCH_FAN, X_SWITCH_FANS,
    LARG_USB2, ALT_USB2, DIST_ENTRE_BORDAS_USB2, DIST_BORDA_USB2_P2,
    LARG_CORPO_QUAD_P2_X, ALT_CORPO_QUAD_P2_Y, DIST_INICIO_QUAD_P2_Z,
    COMP_FPC_CAUDA_X, ALT_FPC_CAUDA_Y, DIST_BORDA_PCB_FPC_Z,
    COMP_TOTAL_PLACA_USB_X, COMP_CAUDA_L_USB_X, COMP_BERCO_ANTES_DESC,
    DEGRAU_DESCIDA_L_USB_Y, LARG_CORPO_USB_Y,
    LARG_PECA_LED_X, PROF_PECA_LED_Y, LARG_JANELA_LED, ALT_JANELA_LED,
    DIST_JANELAS_LED, PROF_REBAIXO_LED,
    ESP_PILAR_ESQ_USB, ESP_PILAR_DIR_USB,
    COMP_CARCACA_RJ45, ALT_CARCACA_RJ45_PLACA, COMP_FURO_CABO_RJ45,
    BORDA_BASE_CARCACA_RJ45, ALT_BASE_FURO_RJ45, ALT_CLIP_FURO_RJ45,
    COMP_CLIP_FURO_RJ45, PROF_CASINHA_RJ45_Y,
    ALT_USBC, LARG_USBC, ALT_HDMI, ACIMA_PCB_HDMI, AFUNDADO_PCB_HDMI,
    ALT_USB3, ACIMA_PCB_USB3, AFUNDADO_PCB_USB3, ALT_SD, LARG_SD,
    X_FACE_PCB, ESP_PCB_PLACA, ESP_RASGO_PCB, PROF_RASGO_PCB,
    z_junta_topo, z_topo_c, x_junta_dir, y_junta_tras, y_ext_tras, y_tras_c,
    z_base_pcb_real, y_borda_dir_pcb,
    z_rj45_real, z_usbc_real, z_hdmi_real, z_usb3_real, z_sd_real,
    y_io_topo, LARG_MOD_TOPO_Y, X_INI_MOD_TOPO, X_FIM_MOD_TOPO,
    X_INI_ESPELHO_TRAS, X_FIM_ESPELHO_TRAS, Z_INI_ESPELHO_TRAS, Z_FIM_ESPELHO_TRAS,
    rot_z, rot_x,
)
from utils import (
    unir_objetos, extrudar_perfil_2d_xz, extrudar_perfil_2d_xy,
    aplicar_booleana, criar_pino, criar_furo,
)


# ==============================================================================
# 1. FUNÇÕES DE CORTE E TRAVA DO PAINEL SUPERIOR (BOTÕES + USB/P2/LEDs)
# ==============================================================================
def cortar_usb2_p2_caderno_exato(
    painel_alvo, x_fim_pcb_alvo, y_ref_io, z_face_ext_topo, z_face_int_baixo,
    incluir_botao=True, x_bot=X_BOTAO_POWER, x_sw=X_SWITCH_FANS, pino_dir_na_parede=True
):
    cortes = []
    esp_total_z = abs(z_face_ext_topo - z_face_int_baixo)
    dir_ext_para_int = -1.0 if z_face_ext_topo > z_face_int_baixo else 1.0

    dist_topo_usb_ate_pcb  = 2.0
    esp_rasgo_pcb_folga    = 2.0   # Calibrado p/ PETG receber o PCB sem travar
    dist_baixo_usb_ate_pcb = 2.8
    alt_total_usb_y        = dist_topo_usb_ate_pcb + esp_rasgo_pcb_folga + dist_baixo_usb_ate_pcb

    x_fim_pcb_u = x_fim_pcb_alvo
    x_ini_pcb_u = x_fim_pcb_u - COMP_TOTAL_PLACA_USB_X  # Exatos 82.10 mm
    x_degrau_l  = x_ini_pcb_u + COMP_CAUDA_L_USB_X      # Exatos 21.50 mm de cauda e 60.60 mm de corpo

    x_centro_leds = x_fim_pcb_u - (LARG_PECA_LED_X / 2.0) - 0.5
    borda_dir_usb2 = x_fim_pcb_u - LARG_PECA_LED_X - 1.5
    c_usb2_x = borda_dir_usb2 - (LARG_USB2 / 2.0)
    borda_esq_usb2 = borda_dir_usb2 - LARG_USB2
    borda_dir_usb1 = borda_esq_usb2 - DIST_ENTRE_BORDAS_USB2
    c_usb1_x = borda_dir_usb1 - (LARG_USB2 / 2.0)
    borda_esq_usb1 = borda_dir_usb1 - LARG_USB2
    borda_dir_p2 = borda_esq_usb1 - DIST_BORDA_USB2_P2
    c_p2_x = borda_dir_p2 - (6.0 / 2.0)

    y_topo_usb = y_ref_io + (alt_total_usb_y / 2.0)
    y_eixo_pcb = y_topo_usb - dist_topo_usb_ate_pcb - (esp_rasgo_pcb_folga / 2.0)

    # 1. Furo Ø 4.2mm + Rebaixo circular do bocal + Rebaixo retangular do corpo quadrado do P2
    #    (7.1 mm x 5.0 mm reais -> 7.6 x 6.2 mm com folga, começando 1.5 mm atrás da boca do P2!)
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=36, radius=4.2 / 2.0, depth=esp_total_z * 3.0,
        location=(c_p2_x, y_ref_io, (z_face_ext_topo + z_face_int_baixo) / 2.0)
    )
    cortes.append(bpy.context.active_object)

    parede_z_p2 = 1.0
    prof_rebaixo_p2 = esp_total_z - parede_z_p2
    z_c_reb_p2 = z_face_int_baixo - dir_ext_para_int * (prof_rebaixo_p2 / 2.0)
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=36, radius=6.4 / 2.0, depth=prof_rebaixo_p2 + 0.4,
        location=(c_p2_x, y_ref_io, z_c_reb_p2)
    )
    cortes.append(bpy.context.active_object)

    # Rebaixo do corpo quadrado do P2 (inicia 1.5 mm após a parede externa do bocal: parede_z_p2 + 1.5 = 2.5 mm)
    prof_reb_quad_p2 = esp_total_z - (parede_z_p2 + DIST_INICIO_QUAD_P2_Z) + 0.3  # 3.8 mm de prof. interna
    z_c_reb_quad_p2 = z_face_int_baixo - dir_ext_para_int * (prof_reb_quad_p2 / 2.0)
    bpy.ops.mesh.primitive_cube_add(
        size=1, location=(c_p2_x, y_ref_io, z_c_reb_quad_p2)
    )
    quad_p2 = bpy.context.active_object
    quad_p2.scale = (LARG_CORPO_QUAD_P2_X, ALT_CORPO_QUAD_P2_Y, prof_reb_quad_p2 + 0.5)
    cortes.append(quad_p2)

    # 2. Furos e rebaixos (parede de 2.0mm) para os 2 USBs 2.0
    parede_z_usb = 2.0
    prof_rebaixo_usb = esp_total_z - parede_z_usb
    z_c_reb_usb = z_face_int_baixo - dir_ext_para_int * (prof_rebaixo_usb / 2.0)

    for cx_u in [c_usb1_x, c_usb2_x]:
        bpy.ops.mesh.primitive_cube_add(
            size=1, location=(cx_u, y_ref_io, (z_face_ext_topo + z_face_int_baixo) / 2.0)
        )
        u_pass = bpy.context.active_object
        u_pass.scale = (LARG_USB2, 6.0, esp_total_z * 3.0)
        cortes.append(u_pass)

        bpy.ops.mesh.primitive_cube_add(
            size=1, location=(cx_u, y_ref_io, z_c_reb_usb)
        )
        u_reb = bpy.context.active_object
        u_reb.scale = (LARG_USB2 + 1.4, alt_total_usb_y, prof_rebaixo_usb + 0.4)
        cortes.append(u_reb)

    # 3. Furinhos dos LEDs alinhados com a BORDA INFERIOR (-Y) dos USBs (lado real da placa!)
    dx_janela_led = (ALT_JANELA_LED + DIST_JANELAS_LED) / 2.0
    y_janela_led = y_ref_io - (6.0 / 2.0) + (LARG_JANELA_LED / 2.0)
    for s_led in [-1.0, 1.0]:
        bpy.ops.mesh.primitive_cube_add(
            size=1, location=(x_centro_leds + s_led * dx_janela_led, y_janela_led, (z_face_ext_topo + z_face_int_baixo) / 2.0)
        )
        j_led = bpy.context.active_object
        j_led.scale = (ALT_JANELA_LED, LARG_JANELA_LED, esp_total_z * 3.0)
        cortes.append(j_led)

    z_c_berco_led = z_face_int_baixo - dir_ext_para_int * (PROF_REBAIXO_LED / 2.0)
    bpy.ops.mesh.primitive_cube_add(
        size=1, location=(x_centro_leds, y_janela_led - 0.5, z_c_berco_led)
    )
    berco_led = bpy.context.active_object
    berco_led.scale = (LARG_PECA_LED_X + 1.0, PROF_PECA_LED_Y + 1.0, PROF_REBAIXO_LED + 0.6)
    cortes.append(berco_led)

    # 4. Rasgo contínuo de 2.0mm para o PCB (entra 2.8mm no corpo e 3.5mm na região da cauda/P2)
    prof_pcb_baixo = 2.8
    z_c_pcb_baixo = z_face_int_baixo - dir_ext_para_int * (prof_pcb_baixo / 2.0)
    bpy.ops.mesh.primitive_cube_add(
        size=1, location=((x_ini_pcb_u - 0.4 + x_fim_pcb_u) / 2.0, y_eixo_pcb, z_c_pcb_baixo)
    )
    rasgo_pcb_geral = bpy.context.active_object
    rasgo_pcb_geral.scale = (COMP_TOTAL_PLACA_USB_X + 0.4, esp_rasgo_pcb_folga, prof_pcb_baixo + 0.45)
    cortes.append(rasgo_pcb_geral)

    # 4B. Rebaixo extra de profundidade do PCB na região da cauda (alivia a elevação da borda após o P2)
    prof_pcb_cauda = 3.5
    z_c_pcb_cauda = z_face_int_baixo - dir_ext_para_int * (prof_pcb_cauda / 2.0)
    x_fim_cauda_pcb = c_p2_x - 3.0
    comp_pcb_cauda_x = x_fim_cauda_pcb - (x_ini_pcb_u - 0.4)
    bpy.ops.mesh.primitive_cube_add(
        size=1, location=(((x_ini_pcb_u - 0.4) + x_fim_cauda_pcb) / 2.0, y_eixo_pcb, z_c_pcb_cauda)
    )
    rasgo_pcb_cauda = bpy.context.active_object
    rasgo_pcb_cauda.scale = (comp_pcb_cauda_x, esp_rasgo_pcb_folga, prof_pcb_cauda + 0.55)
    cortes.append(rasgo_pcb_cauda)

    # 4C. Rebaixo específico para o Conector Branco do Cabo Flat (FPC):
    #     5.0 mm de comprimento (6.2 mm c/ folga), 2.0 mm de altura na face +Y do PCB (2.8 mm c/ folga),
    #     começa 1.0 mm abaixo da borda do PCB -> entra ~2.4 mm na face interna do módulo.
    prof_reb_fpc = max(2.4, prof_pcb_cauda - DIST_BORDA_PCB_FPC_Z)
    z_c_reb_fpc = z_face_int_baixo - dir_ext_para_int * (prof_reb_fpc / 2.0)
    x_c_fpc = (x_ini_pcb_u - 0.4) + (COMP_FPC_CAUDA_X / 2.0)
    y_face_mais_pcb = y_eixo_pcb + (esp_rasgo_pcb_folga / 2.0)
    y_c_fpc = y_face_mais_pcb + (ALT_FPC_CAUDA_Y / 2.0) - 0.3
    bpy.ops.mesh.primitive_cube_add(
        size=1, location=(x_c_fpc, y_c_fpc, z_c_reb_fpc)
    )
    reb_fpc = bpy.context.active_object
    reb_fpc.scale = (COMP_FPC_CAUDA_X, ALT_FPC_CAUDA_Y + 0.6, prof_reb_fpc + 0.6)
    cortes.append(reb_fpc)

    # Furo de encaixe do pilar esquerdo no módulo superior (com 0.4 mm de folga p/ o PCB)
    x_pilar_esq_c = (x_ini_pcb_u - 0.4) - (ESP_PILAR_ESQ_USB / 2.0)
    x_pilar_dir_c = x_fim_pcb_u + (ESP_PILAR_DIR_USB / 2.0)
    cortes.append(criar_furo((x_pilar_esq_c, y_ref_io, z_face_int_baixo), rot_z, orientar_em_y=True))

    if not pino_dir_na_parede:
        cortes.append(criar_furo((x_pilar_dir_c, y_ref_io, z_face_int_baixo), rot_z, orientar_em_y=True))

    if incluir_botao:
        # 5. Furo do Botão Power de 16.3mm (em X = -53.5mm)
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=48, radius=RAIO_BOTAO, depth=esp_total_z * 3.0,
            location=(x_bot, y_ref_io, (z_face_ext_topo + z_face_int_baixo) / 2.0)
        )
        cortes.append(bpy.context.active_object)

        # 6. Furo Ø 12.3mm + Chaveta + Rebaixo Interno p/ o Interruptor Caça 12V 20A das Ventoinhas (em X = -36.0mm)
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=40, radius=DIAM_FURO_SWITCH_FAN / 2.0, depth=esp_total_z * 3.0,
            location=(x_sw, y_ref_io, (z_face_ext_topo + z_face_int_baixo) / 2.0)
        )
        cortes.append(bpy.context.active_object)

        # Rasgo guia anti-rotação (chaveta de 3.2mm da trava da tampa de segurança)
        bpy.ops.mesh.primitive_cube_add(
            size=1, location=(x_sw, y_ref_io + (DIAM_FURO_SWITCH_FAN / 2.0), (z_face_ext_topo + z_face_int_baixo) / 2.0)
        )
        chaveta_sw = bpy.context.active_object
        chaveta_sw.scale = (3.2, 2.6, esp_total_z * 3.0)
        cortes.append(chaveta_sw)

        # Rebaixo interno deixando parede de 2.4mm para a rosca M12 curta prender com folga
        prof_reb_sw = esp_total_z - PAREDE_Z_SWITCH_FAN
        z_c_reb_sw = z_face_int_baixo - dir_ext_para_int * (prof_reb_sw / 2.0)
        bpy.ops.mesh.primitive_cube_add(
            size=1, location=(x_sw, y_ref_io, z_c_reb_sw)
        )
        reb_sw = bpy.context.active_object
        reb_sw.scale = (LARG_REBAIXO_SWITCH_X, COMP_REBAIXO_SWITCH_Y, prof_reb_sw + 0.4)
        cortes.append(reb_sw)

    # Aplicar os cortes de forma limpa
    aplicar_booleana(painel_alvo, unir_objetos(cortes), 'DIFFERENCE')
    return (x_ini_pcb_u, x_degrau_l, x_fim_pcb_u, y_ref_io, y_eixo_pcb)


def criar_trava_usb_p2_medidas_caderno(
    nome, x_ini_pcb, x_degrau_l, x_fim_pcb, y_io, y_pcb,
    z_encosto_painel, dir_altura_z, pino_dir_na_parede=True,
    painel_lat_dir=None, furos_map=None
):
    """
    Constrói a trava em 'L' como um ÚNICO perfil contínuo 2D em XZ (eliminando qualquer
    separação/desconexão na parede da descida), com:
    - Folga axial (+0.4 mm na ponta da cauda e +1.2 mm no degrau sob o P2).
    - Abertura lateral total na face +Y do pilar esquerdo para o conector branco do cabo flat (FPC).
    """
    larg_y_trava = 11.5
    esp_ponte = 3.5
    esp_parede_degrau = 4.5

    alt_int_corpo_17cm  = LARG_CORPO_USB_Y - 2.4                        # 14.6 mm (com folga real p/ encaixe do pino)
    alt_int_cauda_305cm = alt_int_corpo_17cm + DEGRAU_DESCIDA_L_USB_Y   # 28.1 mm

    x_ini_real    = x_ini_pcb - 0.4
    x_pil_esq_ext = x_ini_real - ESP_PILAR_ESQ_USB
    x_pil_dir_ext = x_fim_pcb + ESP_PILAR_DIR_USB
    x_deg_real    = x_degrau_l + 1.2

    def _z(h):
        return z_encosto_painel + dir_altura_z * h

    # Perfil 2D contínuo em XZ (12 vértices -> sólido monolítico sem costuras internas)
    pts_trava_xz = [
        (x_pil_esq_ext,                    _z(0.0)),
        (x_ini_real,                       _z(0.0)),
        (x_ini_real,                       _z(alt_int_cauda_305cm)),
        (x_deg_real,                       _z(alt_int_cauda_305cm)),
        (x_deg_real,                       _z(alt_int_corpo_17cm)),
        (x_fim_pcb,                        _z(alt_int_corpo_17cm)),
        (x_fim_pcb,                        _z(0.0)),
        (x_pil_dir_ext,                    _z(0.0)),
        (x_pil_dir_ext,                    _z(alt_int_corpo_17cm + esp_ponte)),
        (x_deg_real + esp_parede_degrau,   _z(alt_int_corpo_17cm + esp_ponte)),
        (x_deg_real + esp_parede_degrau,   _z(alt_int_cauda_305cm + esp_ponte)),
        (x_pil_esq_ext,                    _z(alt_int_cauda_305cm + esp_ponte)),
    ]
    trava = extrudar_perfil_2d_xz(nome, pts_trava_xz, y_io, larg_y_trava)

    # 1. Pinos de fixação unidos via booleana UNION real
    x_pil_esq = x_ini_real - (ESP_PILAR_ESQ_USB / 2.0)
    pinos = [criar_pino((x_pil_esq, y_io, z_encosto_painel), rot_z, orientar_em_y=True)]

    if pino_dir_na_parede:
        z_pino_lat = _z(alt_int_corpo_17cm * 0.55)
        x_face_parede_dir = x_fim_pcb + ESP_PILAR_DIR_USB
        pinos.append(criar_pino((x_face_parede_dir, y_io, z_pino_lat), rot_x, orientar_em_y=False))
        if painel_lat_dir is not None and furos_map is not None:
            furos_map[painel_lat_dir].append(
                criar_furo((x_face_parede_dir, y_io, z_pino_lat), rot_x, orientar_em_y=False)
            )
    else:
        x_pil_dir = x_fim_pcb + (ESP_PILAR_DIR_USB / 2.0)
        pinos.append(criar_pino((x_pil_dir, y_io, z_encosto_painel), rot_z, orientar_em_y=True))

    aplicar_booleana(trava, unir_objetos(pinos), 'UNION')

    # 2. Abertura lateral livre no pilar esquerdo (face +Y do PCB) p/ encaixe do cabo flat (FPC)
    #    Mantém a coluna estrutural traseira (-Y, atrás do PCB liso) e a base do pino superior intactas!
    h_ini_jan_fpc = 2.8
    h_fim_jan_fpc = alt_int_cauda_305cm - 0.5
    z_c_jan_fpc   = _z((h_ini_jan_fpc + h_fim_jan_fpc) / 2.0)
    alt_jan_fpc   = abs(h_fim_jan_fpc - h_ini_jan_fpc)
    y_ini_jan_fpc = y_pcb - 0.8
    y_fim_jan_fpc = y_io + larg_y_trava
    bpy.ops.mesh.primitive_cube_add(
        size=1,
        location=(x_pil_esq, (y_ini_jan_fpc + y_fim_jan_fpc) / 2.0, z_c_jan_fpc)
    )
    c_jan_fpc = bpy.context.active_object
    c_jan_fpc.scale = (ESP_PILAR_ESQ_USB + 2.4, y_fim_jan_fpc - y_ini_jan_fpc, alt_jan_fpc)
    aplicar_booleana(trava, c_jan_fpc, 'DIFFERENCE')

    # 3. Rasgos guia de 2.0 mm no fundo dos dois patamares (corpo e cauda) para assentar o PCB
    bpy.ops.mesh.primitive_cube_add(
        size=1, location=((x_deg_real + x_fim_pcb) / 2.0, y_pcb, _z(alt_int_corpo_17cm + 0.6))
    )
    rc1 = bpy.context.active_object
    rc1.scale = (x_fim_pcb - x_deg_real + 0.4, 2.05, 1.6)
    aplicar_booleana(trava, rc1, 'DIFFERENCE')

    bpy.ops.mesh.primitive_cube_add(
        size=1, location=((x_ini_real + x_deg_real) / 2.0, y_pcb, _z(alt_int_cauda_305cm + 0.6))
    )
    rc2 = bpy.context.active_object
    rc2.scale = (x_deg_real - x_ini_real + 0.4, 2.05, 1.6)
    aplicar_booleana(trava, rc2, 'DIFFERENCE')

    return trava


def cortar_trilho_femea_modulo_topo(topo_frontal):
    """
    Corta no painel 02A_Topo_Frontal a abertura + ranhuras/trilhos guia para a
    placa deslizante 10_Modulo_Slide_Topo_IO_Botoes (entrada lateral por +X).
    """
    comp_vao_x = (X_FIM_MOD_TOPO - X_INI_MOD_TOPO) + 2.0
    x_c_vao = (X_INI_MOD_TOPO + X_FIM_MOD_TOPO) / 2.0 + 1.0

    # 1. Vão passante principal
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x_c_vao, y_io_topo, z_topo_c))
    c_vao = bpy.context.active_object
    c_vao.scale = (comp_vao_x, LARG_MOD_TOPO_Y, ESP_PAREDE * 3.0)
    aplicar_booleana(topo_frontal, c_vao, 'DIFFERENCE')

    # 2. Ranhura interna de deslizamento (trilho fêmea nas paredes frontal, traseira e batente esquerdo)
    x_ini_ranhura = X_INI_MOD_TOPO - PROF_TRILHO_SLIDE
    comp_ranhura_x = (X_FIM_MOD_TOPO - x_ini_ranhura) + 2.0
    x_c_ranhura = (x_ini_ranhura + X_FIM_MOD_TOPO) / 2.0 + 1.0
    larg_ranhura_y = LARG_MOD_TOPO_Y + 2.0 * PROF_TRILHO_SLIDE

    bpy.ops.mesh.primitive_cube_add(size=1, location=(x_c_ranhura, y_io_topo, z_topo_c))
    c_ranhura = bpy.context.active_object
    c_ranhura.scale = (comp_ranhura_x, larg_ranhura_y, ESP_TRILHO_SLIDE)
    aplicar_booleana(topo_frontal, c_ranhura, 'DIFFERENCE')

    # 3. Alívio inferior de 23.5 mm p/ o corpo do Interruptor Caça 12V 20A sob o painel 02A
    prof_reb_sw = ESP_PAREDE - PAREDE_Z_SWITCH_FAN
    z_c_reb_sw = z_junta_topo + (prof_reb_sw / 2.0)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(X_SWITCH_FANS, y_io_topo, z_c_reb_sw))
    c_alivio_sw = bpy.context.active_object
    c_alivio_sw.scale = (LARG_REBAIXO_SWITCH_X, COMP_REBAIXO_SWITCH_Y, prof_reb_sw + 0.4)
    aplicar_booleana(topo_frontal, c_alivio_sw, 'DIFFERENCE')


def criar_modulo_slide_topo_io(
    nome, x_ini_mod, x_fim_mod, y_centro, z_centro,
    x_fim_pcb_alvo, x_bot=X_BOTAO_POWER, pino_dir_na_parede=True
):
    """
    Cria a placa modular deslizante (slide-in) contendo Power (16.3mm),
    chave alavanca ASW-07D (12.2mm c/ parede 3.0mm), USBs, P2 e LEDs,
    com folga de 0.20 mm nos trilhos.
    """
    folga = FOLGA_SLIDE_MODULO  # 0.20 mm
    x_ini_corpo = x_ini_mod + folga
    comp_corpo_x = x_fim_mod - x_ini_corpo
    x_c_corpo = (x_ini_corpo + x_fim_mod) / 2.0
    larg_corpo_y = LARG_MOD_TOPO_Y - 2.0 * folga

    # Perfil YZ (escada com linguetas laterais em Y) extrudado em X, mais lingueta frontal esquerda
    meia_y_corpo = larg_corpo_y / 2.0
    meia_y_ling  = (LARG_MOD_TOPO_Y / 2.0) + (PROF_TRILHO_SLIDE - folga)
    meia_z_corpo = ESP_PAREDE / 2.0
    meia_z_ling  = (ESP_TRILHO_SLIDE / 2.0) - folga

    bpy.ops.mesh.primitive_cube_add(size=1, location=(x_c_corpo, y_centro, z_centro))
    mod_obj = bpy.context.active_object
    mod_obj.name = nome
    mod_obj.scale = (comp_corpo_x, larg_corpo_y, ESP_PAREDE)
    bpy.ops.object.transform_apply(scale=True)

    x_ini_ling = x_ini_mod - PROF_TRILHO_SLIDE + folga
    comp_ling_x = x_fim_mod - x_ini_ling
    x_c_ling = (x_ini_ling + x_fim_mod) / 2.0
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x_c_ling, y_centro, z_centro))
    ling_obj = bpy.context.active_object
    ling_obj.scale = (comp_ling_x, meia_y_ling * 2.0, meia_z_ling * 2.0)
    bpy.ops.object.transform_apply(scale=True)
    aplicar_booleana(mod_obj, ling_obj, 'UNION')

    z_face_ext = z_centro + meia_z_corpo
    z_face_int = z_centro - meia_z_corpo

    coords_usb = cortar_usb2_p2_caderno_exato(
        mod_obj, x_fim_pcb_alvo, y_centro,
        z_face_ext_topo=z_face_ext,
        z_face_int_baixo=z_face_int,
        incluir_botao=True, x_bot=x_bot, pino_dir_na_parede=pino_dir_na_parede
    )
    return mod_obj, coords_usb


# ==============================================================================
# 2. FUNÇÕES DOS CONECTORES TRASEIROS E MÓDULO SLIDE-IN DO ESPELHO TRASEIRO I/O
# ==============================================================================
def pts_perfil_rj45_xz(x_face_pcb, z_centro, folga_extra=0.0):
    x_ini_rj = x_face_pcb - (ALT_CARCACA_RJ45_PLACA - BORDA_BASE_CARCACA_RJ45) - folga_extra
    meia_comp = (COMP_FURO_CABO_RJ45 / 2.0) + folga_extra
    alt_base = ALT_BASE_FURO_RJ45 + folga_extra
    meia_clip = (COMP_CLIP_FURO_RJ45 / 2.0) + folga_extra
    alt_clip = ALT_CLIP_FURO_RJ45 + folga_extra
    return [
        (x_ini_rj, z_centro + meia_comp),
        (x_ini_rj, z_centro - meia_comp),
        (x_ini_rj + alt_base, z_centro - meia_comp),
        (x_ini_rj + alt_base, z_centro - meia_clip),
        (x_ini_rj + alt_base + alt_clip, z_centro - meia_clip),
        (x_ini_rj + alt_base + alt_clip, z_centro + meia_clip),
        (x_ini_rj + alt_base, z_centro + meia_clip),
        (x_ini_rj + alt_base, z_centro + meia_comp),
    ]


def cortar_rj45_corrigido(x_face_pcb, y_ref, z_centro, prof):
    pts = pts_perfil_rj45_xz(x_face_pcb, z_centro, 0.0)
    return extrudar_perfil_2d_xz("Corte_RJ45_Corrigido", pts, y_ref, prof)


def cortar_usbc_exato(x_face_pcb, y_ref, z_centro, prof):
    larg, alt = LARG_USBC, ALT_USBC
    raio = larg / 2.0
    x_c = x_face_pcb - raio
    dz_reto = (alt / 2.0) - raio
    pts = []
    for i in range(13):
        ang = math.pi * (i / 12.0)
        pts.append((x_c + raio * math.cos(ang), (z_centro + dz_reto) + raio * math.sin(ang)))
    for i in range(13):
        ang = math.pi + math.pi * (i / 12.0)
        pts.append((x_c + raio * math.cos(ang), (z_centro - dz_reto) + raio * math.sin(ang)))
    return extrudar_perfil_2d_xz("Corte_USBC", pts, y_ref, prof)


def cortar_hdmi_afundado_exato(x_face_pcb, y_ref, z_centro, prof):
    x_reta_ext = x_face_pcb - ACIMA_PCB_HDMI
    x_chanfro_int = x_face_pcb + AFUNDADO_PCB_HDMI
    meia_a = ALT_HDMI / 2.0
    degrau_x, degrau_z = 1.5, 2.2
    pts = [
        (x_reta_ext, z_centro + meia_a),
        (x_reta_ext, z_centro - meia_a),
        (x_chanfro_int - degrau_x, z_centro - meia_a),
        (x_chanfro_int, z_centro - meia_a + degrau_z),
        (x_chanfro_int, z_centro + meia_a - degrau_z),
        (x_chanfro_int - degrau_x, z_centro + meia_a),
    ]
    return extrudar_perfil_2d_xz("Corte_HDMI", pts, y_ref, prof)


def cortar_usb3_afundado_exato(x_face_pcb, y_ref, z_centro, prof):
    x_ext = x_face_pcb - ACIMA_PCB_USB3
    x_int = x_face_pcb + AFUNDADO_PCB_USB3
    meia_a = ALT_USB3 / 2.0
    pts = [
        (x_ext, z_centro + meia_a),
        (x_ext, z_centro - meia_a),
        (x_int, z_centro - meia_a),
        (x_int, z_centro + meia_a),
    ]
    return extrudar_perfil_2d_xz("Corte_USB3", pts, y_ref, prof)


def cortar_sdcard_3mm_exato(x_face_pcb, y_ref, z_centro, prof):
    larg, meia_a = LARG_SD, ALT_SD / 2.0
    pts = [
        (x_face_pcb - larg, z_centro + meia_a),
        (x_face_pcb - larg, z_centro - meia_a),
        (x_face_pcb + 0.3,  z_centro - meia_a),
        (x_face_pcb + 0.3,  z_centro + meia_a),
    ]
    return extrudar_perfil_2d_xz("Corte_SDCard_3mm", pts, y_ref, prof)


def cortar_trilho_femea_espelho_traseiro(traseiro_inf, traseiro_sup):
    """
    Corta nos painéis 04A_Traseiro_Inferior e 04B_Traseiro_Superior a janela e as
    ranhuras guia para o módulo deslizante 11_Modulo_Slide_Espelho_Traseiro_IO.
    """
    larg_vao_x = X_FIM_ESPELHO_TRAS - X_INI_ESPELHO_TRAS
    x_c_vao = (X_INI_ESPELHO_TRAS + X_FIM_ESPELHO_TRAS) / 2.0
    alt_vao_z = Z_FIM_ESPELHO_TRAS - Z_INI_ESPELHO_TRAS
    z_c_vao = (Z_INI_ESPELHO_TRAS + Z_FIM_ESPELHO_TRAS) / 2.0

    prof_esq = 1.4  # Evita os furos dos pinos da parede esquerda (X = -67.0 mm)
    prof_dir = PROF_TRILHO_SLIDE  # 1.8 mm
    x_ini_ranhura = X_INI_ESPELHO_TRAS - prof_esq
    x_fim_ranhura = X_FIM_ESPELHO_TRAS + prof_dir
    larg_ranhura_x = x_fim_ranhura - x_ini_ranhura
    x_c_ranhura = (x_ini_ranhura + x_fim_ranhura) / 2.0

    z_ini_ranhura = Z_INI_ESPELHO_TRAS - PROF_TRILHO_SLIDE
    z_fim_ranhura = Z_FIM_ESPELHO_TRAS + PROF_TRILHO_SLIDE
    alt_ranhura_z = z_fim_ranhura - z_ini_ranhura
    z_c_ranhura = (z_ini_ranhura + z_fim_ranhura) / 2.0

    for painel_alvo in [traseiro_inf, traseiro_sup]:
        bpy.ops.mesh.primitive_cube_add(size=1, location=(x_c_vao, y_tras_c, z_c_vao))
        c_v = bpy.context.active_object
        c_v.scale = (larg_vao_x, ESP_PAREDE * 3.0, alt_vao_z)
        aplicar_booleana(painel_alvo, c_v, 'DIFFERENCE')

        bpy.ops.mesh.primitive_cube_add(size=1, location=(x_c_ranhura, y_tras_c, z_c_ranhura))
        c_r = bpy.context.active_object
        c_r.scale = (larg_ranhura_x, ESP_TRILHO_SLIDE, alt_ranhura_z)
        aplicar_booleana(painel_alvo, c_r, 'DIFFERENCE')


def criar_modulo_slide_espelho_traseiro():
    """
    Cria o módulo deslizante vertical 11_Modulo_Slide_Espelho_Traseiro_IO
    com folga de 0.20 mm nos trilhos dos painéis 04A e 04B.
    """
    folga = FOLGA_SLIDE_MODULO  # 0.20 mm
    prof_esq = 1.4
    prof_dir = PROF_TRILHO_SLIDE

    x_ini_corpo = X_INI_ESPELHO_TRAS + folga
    x_fim_corpo = X_FIM_ESPELHO_TRAS - folga
    larg_corpo_x = x_fim_corpo - x_ini_corpo
    x_c_corpo = (x_ini_corpo + x_fim_corpo) / 2.0

    z_ini_corpo = Z_INI_ESPELHO_TRAS + folga
    z_fim_corpo = Z_FIM_ESPELHO_TRAS - folga
    alt_corpo_z = z_fim_corpo - z_ini_corpo
    z_c_corpo = (z_ini_corpo + z_fim_corpo) / 2.0

    bpy.ops.mesh.primitive_cube_add(size=1, location=(x_c_corpo, y_tras_c, z_c_corpo))
    espelho = bpy.context.active_object
    espelho.name = "11_Modulo_Slide_Espelho_Traseiro_IO"
    espelho.scale = (larg_corpo_x, ESP_PAREDE, alt_corpo_z)
    bpy.ops.object.transform_apply(scale=True)

    # Linguetas do trilho com folga de 0.20 mm
    x_ini_ling = X_INI_ESPELHO_TRAS - prof_esq + folga
    x_fim_ling = X_FIM_ESPELHO_TRAS + prof_dir - folga
    larg_ling_x = x_fim_ling - x_ini_ling
    x_c_ling = (x_ini_ling + x_fim_ling) / 2.0

    z_ini_ling = Z_INI_ESPELHO_TRAS - PROF_TRILHO_SLIDE + folga
    z_fim_ling = Z_FIM_ESPELHO_TRAS + PROF_TRILHO_SLIDE - folga
    alt_ling_z = z_fim_ling - z_ini_ling
    z_c_ling = (z_ini_ling + z_fim_ling) / 2.0
    esp_ling_y = ESP_TRILHO_SLIDE - 2.0 * folga

    bpy.ops.mesh.primitive_cube_add(size=1, location=(x_c_ling, y_tras_c, z_c_ling))
    ling = bpy.context.active_object
    ling.scale = (larg_ling_x, esp_ling_y, alt_ling_z)
    bpy.ops.object.transform_apply(scale=True)
    aplicar_booleana(espelho, ling, 'UNION')

    # Casinha túnel de 7.0 mm do RJ45 acoplada ao módulo do espelho
    y_frente_casinha_rj = y_borda_dir_pcb - PROF_CASINHA_RJ45_Y  # +140.5 mm
    y_tras_casinha_rj   = y_junta_tras + 1.0                     # +147.0 mm
    comp_casinha_y      = y_tras_casinha_rj - y_frente_casinha_rj
    y_centro_casinha    = (y_frente_casinha_rj + y_tras_casinha_rj) / 2.0

    pts_casinha_ext = pts_perfil_rj45_xz(X_FACE_PCB, z_rj45_real, folga_extra=1.6)
    # Limitar x_min da casinha externa a x_ini_corpo para deslizar livremente sem colidir na parede esquerda
    pts_casinha_clip = [(max(px, x_ini_corpo), pz) for px, pz in pts_casinha_ext]
    casinha_ext = extrudar_perfil_2d_xz("Casinha_RJ45_7mm", pts_casinha_clip, y_centro_casinha, comp_casinha_y)

    bpy.ops.mesh.primitive_cube_add(
        size=1, location=(X_FACE_PCB - 1.2, y_centro_casinha, z_rj45_real)
    )
    alivio_con_placa_rj = bpy.context.active_object
    alivio_con_placa_rj.scale = (7.6, comp_casinha_y + 4.0, COMP_CARCACA_RJ45 + 6.0)
    aplicar_booleana(casinha_ext, alivio_con_placa_rj, 'DIFFERENCE')
    aplicar_booleana(espelho, casinha_ext, 'UNION')

    # Cortes das 5 portas (RJ45, USB-C, HDMI, USB 3.0, SD Card) + Rasgo contínuo do PCB
    prof_corte = ESP_PAREDE * 4.5
    prof_tunel_rj = y_ext_tras - y_frente_casinha_rj - 1.2
    y_c_tunel_rj  = y_ext_tras - (prof_tunel_rj / 2.0)

    # Aplicar os cortes das portas e alívios internos
    for cortador in [
        cortar_rj45_corrigido(X_FACE_PCB, y_c_tunel_rj, z_rj45_real, prof_tunel_rj + 0.4),
        cortar_usbc_exato(X_FACE_PCB, y_tras_c, z_usbc_real, prof_corte),
        cortar_hdmi_afundado_exato(X_FACE_PCB, y_tras_c, z_hdmi_real, prof_corte),
        cortar_usb3_afundado_exato(X_FACE_PCB, y_tras_c, z_usb3_real, prof_corte),
        cortar_sdcard_3mm_exato(X_FACE_PCB, y_tras_c, z_sd_real, prof_corte),
    ]:
        aplicar_booleana(espelho, cortador, 'DIFFERENCE')

    # Alívio amplo da borda/carcaça de 16.0mm do RJ45 (2.4mm de profundidade na face interna!)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(X_FACE_PCB - 1.2, y_junta_tras + 1.0, z_rj45_real))
    rel_rj = bpy.context.active_object
    rel_rj.scale = (7.4, 2.4, COMP_CARCACA_RJ45 + 2.0)
    aplicar_booleana(espelho, rel_rj, 'DIFFERENCE')

    bpy.ops.mesh.primitive_cube_add(size=1, location=(X_FACE_PCB - 2.0, y_junta_tras + 0.75, z_usbc_real))
    rel_uc = bpy.context.active_object
    rel_uc.scale = (4.8, 1.8, ALT_USBC + 3.0)
    aplicar_booleana(espelho, rel_uc, 'DIFFERENCE')

    z_ini_degrau = 124.0
    z_fim_degrau = z_base_pcb_real - 6.0  # 41.0 mm
    bpy.ops.mesh.primitive_cube_add(
        size=1, location=(X_FACE_PCB - 0.3, y_junta_tras + 0.7, (z_ini_degrau + z_fim_degrau) / 2.0)
    )
    rel_pcb_cont = bpy.context.active_object
    rel_pcb_cont.scale = (7.4, 1.6, abs(z_ini_degrau - z_fim_degrau))
    aplicar_booleana(espelho, rel_pcb_cont, 'DIFFERENCE')

    # Canal guia contínuo de 1.95 mm para a borda de 1.5 mm da placa-mãe (cobre abaixo do SD até acima do RJ45)
    z_ini_rasgo_pcb = z_fim_degrau - 1.5  # 39.5 mm (2.5 mm além do fim real da placa abaixo do SD!)
    z_fim_rasgo_pcb = 155.0               # 1.0 mm além da borda superior do RJ45!
    bpy.ops.mesh.primitive_cube_add(
        size=1,
        location=(
            X_FACE_PCB + (ESP_PCB_PLACA / 2.0),
            y_junta_tras + (PROF_RASGO_PCB / 2.0),
            (z_ini_rasgo_pcb + z_fim_rasgo_pcb) / 2.0,
        ),
    )
    rasgo_pcb_unico = bpy.context.active_object
    rasgo_pcb_unico.scale = (ESP_RASGO_PCB, PROF_RASGO_PCB + 0.4, abs(z_fim_rasgo_pcb - z_ini_rasgo_pcb))
    aplicar_booleana(espelho, rasgo_pcb_unico, 'DIFFERENCE')

    return espelho
