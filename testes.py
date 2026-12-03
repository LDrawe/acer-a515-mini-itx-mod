# ==============================================================================
# PEÇAS DE TESTE ECONÔMICAS (FINAS P/ ECONOMIZAR FILAMENTO, EM Z = 0 A +250 MM DO GABINETE)
# Mantém 100% dos relevos, folgas e encaixes reais das placas/componentes!
# - TESTE_01_Aro_Fonte_Fino (fatia fina de 6 mm do novo aro em U da fonte — sem modelo antigo!)
# - TESTE_02_Regua_Portas_Placa_Mae (régua fina c/ trilha estendida pós-SD + alívio RJ45)
# - TESTE_03A_Regua_Topo_USB_P2_LEDs (régua estreita c/ todos os relevos de P2/FPC/LEDs/Power)
# - TESTE_03B_Trava_Formato_L_Placa_USB_P2 (versão fina de 10.0 mm c/ ponte de 2.4 mm)
# - TESTE_04_Suporte_DC_Jack_33mm (paredes afinadas mantendo encaixe real do Jack + Plug L)
# - TESTE_05_Prendedor_Fio_42mm (fatia fina de 6 mm)
# - TESTE_06A..06D (blocos compactos de espiga e trava borboleta)
# - TESTE_07_Grafo_4_Parafusos (CAMINHO MÍNIMO puro: só 3 hastes finas P6-P5-P2-P1, sem braço extra!)
# - TESTE_08_Aro_StepDown_Fino (fatia fina de 8 mm p/ testar encaixe do Step-Down 51.6 x 20.4 x 26.8 mm)
# ==============================================================================
import bpy
import math
from config import (
    LARGURA_FONTE_X, ALTURA_FONTE_Z,
    COMP_STEPDOWN_Y, LARG_STEPDOWN_X, ALT_STEPDOWN_Z,
    COMP_CARCACA_RJ45, ALT_CARCACA_RJ45_PLACA, COMP_FURO_CABO_RJ45,
    BORDA_BASE_CARCACA_RJ45, ALT_BASE_FURO_RJ45, ALT_CLIP_FURO_RJ45,
    COMP_CLIP_FURO_RJ45, PROF_CASINHA_RJ45_Y,
    ALT_USBC, LARG_USBC, ALT_HDMI, ACIMA_PCB_HDMI, AFUNDADO_PCB_HDMI,
    ALT_USB3, LARG_TOTAL_USB3, ACIMA_PCB_USB3, AFUNDADO_PCB_USB3,
    ALT_SD, LARG_SD,
    c_rj45, c_usbc, c_hdmi, c_usb3, c_sd,
    ESP_PCB_PLACA, ESP_RASGO_PCB, PROF_RASGO_PCB,
    DIAM_BASE_STANDOFF, ALT_BASE_STANDOFF, DIAM_TOPO_STANDOFF,
    ALT_TOPO_STANDOFF, DIAM_FURO_PARAFUSO,
    COORDENADAS_PARAFUSOS_PLACA, STANDOFFS_COM_COLARINHO,
    y_p6, z_base_pcb_real,
    X_INI_MOD_TOPO, X_FIM_MOD_TOPO,
    X_BOTAO_POWER, x_junta_dir, ESP_PILAR_DIR_USB,
    DIAM_FIO_FONTE, BOCA_FIO_FONTE,
    LARG_CORRIGIDA_JACK_X, COMP_CORRIGIDO_JACK_Z, COMP_CORPO_L_ABAIXO_Z,
    PROF_DC_JACK_Y, ALT_ABINHA_DC_Z, DIAM_PLUG_L_FONTE,
    rot_z, X_GRADE_TESTES_COL1, X_GRADE_TESTES_GRAFO,
)
from utils import (
    unir_objetos, extrudar_perfil_2d_xy,
    aplicar_booleana, criar_pino, criar_furo,
    criar_cavidade_borboleta, criar_peca_borboleta_plana,
)
from io_modular import (
    cortar_usb2_p2_caderno_exato, criar_trava_usb_p2_medidas_caderno,
)


def _criar_suporte_dc_teste_fino(nome, x_encosto_dir, y_centro):
    """Versão econômica (paredes finas) do suporte DC Jack + Plugue L mantendo 100% da cavidade real."""
    esp_batente_dir = 1.6
    esp_chao_berco  = 1.6

    x_fim_bloco     = x_encosto_dir
    x_ini_plug      = x_encosto_dir - esp_batente_dir
    x_jun_plug_jack = x_ini_plug - COMP_CORPO_L_ABAIXO_Z
    x_fim_jack      = x_jun_plug_jack - COMP_CORRIGIDO_JACK_Z
    x_ini_bloco     = x_fim_jack

    comp_total_x = x_fim_bloco - x_ini_bloco
    x_c_total    = (x_ini_bloco + x_fim_bloco) / 2.0
    larg_bloco_y = LARG_CORRIGIDA_JACK_X + 3.2   # Paredes laterais de 1.6 mm (economiza filamento!)
    alt_bloco_z  = esp_chao_berco + max(DIAM_PLUG_L_FONTE, PROF_DC_JACK_Y) + 0.8

    bpy.ops.mesh.primitive_cube_add(size=1, location=(x_c_total, y_centro, alt_bloco_z / 2.0))
    bloco = bpy.context.active_object
    bloco.name = nome
    bloco.scale = (comp_total_x, larg_bloco_y, alt_bloco_z)
    bpy.ops.object.transform_apply(scale=True)

    z_eixo_plug = esp_chao_berco + (DIAM_PLUG_L_FONTE / 2.0)
    z_base_jack = z_eixo_plug - (PROF_DC_JACK_Y / 2.0)
    alt_corte_z = alt_bloco_z + 4.0
    z_corte_c   = z_base_jack + (alt_corte_z / 2.0)

    sobre_x = 3.0
    bpy.ops.mesh.primitive_cube_add(
        size=1, location=(((x_fim_jack - sobre_x) + x_jun_plug_jack) / 2.0, y_centro, z_corte_c)
    )
    c_jack = bpy.context.active_object
    c_jack.scale = (COMP_CORRIGIDO_JACK_Z + sobre_x, LARG_CORRIGIDA_JACK_X, alt_corte_z)
    aplicar_booleana(bloco, c_jack, 'DIFFERENCE')

    x_abinha = x_fim_jack + 4.0 + (ALT_ABINHA_DC_Z / 2.0)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x_abinha, y_centro, z_corte_c))
    c_ab = bpy.context.active_object
    c_ab.scale = (ALT_ABINHA_DC_Z, LARG_CORRIGIDA_JACK_X + 6.0, alt_corte_z)
    aplicar_booleana(bloco, c_ab, 'DIFFERENCE')

    x_c_plug = (x_jun_plug_jack + x_ini_plug) / 2.0
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=36, radius=DIAM_PLUG_L_FONTE / 2.0, depth=COMP_CORPO_L_ABAIXO_Z + 0.8,
        location=(x_c_plug - 0.2, y_centro, z_eixo_plug),
        rotation=(0.0, math.pi / 2.0, 0.0)
    )
    aplicar_booleana(bloco, bpy.context.active_object, 'DIFFERENCE')

    bpy.ops.mesh.primitive_cube_add(
        size=1, location=(x_c_plug - 0.2, y_centro, z_eixo_plug + (alt_bloco_z / 2.0))
    )
    c_tp = bpy.context.active_object
    c_tp.scale = (COMP_CORPO_L_ABAIXO_Z + 0.8, DIAM_PLUG_L_FONTE - 0.6, alt_bloco_z)
    aplicar_booleana(bloco, c_tp, 'DIFFERENCE')

    x_eixo_cot = x_ini_plug - (DIAM_PLUG_L_FONTE / 2.0)
    diam_cabo_l = DIAM_PLUG_L_FONTE - 1.0
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=32, radius=diam_cabo_l / 2.0, depth=larg_bloco_y + 8.0,
        location=(x_eixo_cot, y_centro, z_eixo_plug),
        rotation=(math.pi / 2.0, 0.0, 0.0)
    )
    aplicar_booleana(bloco, bpy.context.active_object, 'DIFFERENCE')

    bpy.ops.mesh.primitive_cube_add(
        size=1, location=(x_eixo_cot, y_centro, z_eixo_plug + (alt_bloco_z / 2.0))
    )
    c_tc = bpy.context.active_object
    c_tc.scale = (diam_cabo_l, larg_bloco_y + 8.0, alt_bloco_z)
    aplicar_booleana(bloco, c_tc, 'DIFFERENCE')
    return bloco


def criar_pecas_de_teste():
    pecas_teste = []
    x_col = X_GRADE_TESTES_COL1  # +320.0 mm (+250 mm além da borda externa do gabinete)

    # --------------------------------------------------------------------------
    # PEÇA DE TESTE 01: ARO FINO (6 MM) DO NOVO MODELO DE ABRAÇADEIRA DA FONTE
    # (Substitui a caixa antiga pesada — testa a seção exata 30.6 x 46.8 mm com ~2g!)
    # --------------------------------------------------------------------------
    esp_aro_t01 = 2.4
    alt_z_t01   = 6.0
    y_t01       = 115.0
    larg_ext_x  = LARGURA_FONTE_X + 2.0 * esp_aro_t01
    comp_ext_y  = ALTURA_FONTE_Z + 2.0 * esp_aro_t01

    bpy.ops.mesh.primitive_cube_add(size=1, location=(x_col, y_t01, alt_z_t01 / 2.0))
    teste_01_aro = bpy.context.active_object
    teste_01_aro.name = "TESTE_01_Aro_Fonte_Fino"
    teste_01_aro.scale = (larg_ext_x, comp_ext_y, alt_z_t01)
    bpy.ops.object.transform_apply(scale=True)

    bpy.ops.mesh.primitive_cube_add(size=1, location=(x_col, y_t01, alt_z_t01 / 2.0))
    vao_aro = bpy.context.active_object
    vao_aro.scale = (LARGURA_FONTE_X, ALTURA_FONTE_Z, alt_z_t01 * 3.0)
    aplicar_booleana(teste_01_aro, vao_aro, 'DIFFERENCE')
    pecas_teste.append(teste_01_aro)

    # --------------------------------------------------------------------------
    # PEÇA DE TESTE 02: RÉGUA FINA DAS 5 CONEXÕES DA PLACA-MÃE (15 mm largura x 5 mm)
    # Mantém 100% dos relevos internos (RJ45, USB-C, HDMI, USB3, SD, rasgo 3.2 mm e casinha 7 mm)
    # --------------------------------------------------------------------------
    larg_t02_x = 126.0
    comp_t02_y = 15.0  # Reduzido de 22 -> 15 mm (economiza ~35% de material!)
    esp_t02_z  = 5.0   # Reduzido de 6 -> 5 mm (mantém rasgo de 3.2 mm + alívio 2.4 mm!)
    y_t02 = 62.0
    z_c_t02 = esp_t02_z / 2.0

    bpy.ops.mesh.primitive_cube_add(size=1, location=(x_col, y_t02, z_c_t02))
    teste_02_portas = bpy.context.active_object
    teste_02_portas.name = "TESTE_02_Regua_Portas_Placa_Mae"
    teste_02_portas.scale = (larg_t02_x, comp_t02_y, esp_t02_z)
    bpy.ops.object.transform_apply(scale=True)

    y_eixo_pcb_t02 = y_t02 - 1.5
    x_zero_rj_t02  = x_col - 54.0
    cx_rj_t = x_zero_rj_t02 + c_rj45

    def pts_rj45_xy_teste(folga=0.0):
        y_ini = y_eixo_pcb_t02 - (ALT_CARCACA_RJ45_PLACA - BORDA_BASE_CARCACA_RJ45) - folga
        mc = (COMP_FURO_CABO_RJ45 / 2.0) + folga
        ab = ALT_BASE_FURO_RJ45 + folga
        mcl = (COMP_CLIP_FURO_RJ45 / 2.0) + folga
        acl = ALT_CLIP_FURO_RJ45 + folga
        return [
            (cx_rj_t - mc,  y_ini),
            (cx_rj_t + mc,  y_ini),
            (cx_rj_t + mc,  y_ini + ab),
            (cx_rj_t + mcl, y_ini + ab),
            (cx_rj_t + mcl, y_ini + ab + acl),
            (cx_rj_t - mcl, y_ini + ab + acl),
            (cx_rj_t - mcl, y_ini + ab),
            (cx_rj_t - mc,  y_ini + ab),
        ]

    casinha_t02 = extrudar_perfil_2d_xy(
        "Casinha_T02", pts_rj45_xy_teste(folga=1.4), esp_t02_z - 0.5, PROF_CASINHA_RJ45_Y + 0.5
    )
    bpy.ops.mesh.primitive_cube_add(
        size=1, location=(cx_rj_t, y_eixo_pcb_t02 - 1.2, esp_t02_z + (PROF_CASINHA_RJ45_Y / 2.0))
    )
    alivio_rj_t02 = bpy.context.active_object
    alivio_rj_t02.scale = (COMP_CARCACA_RJ45 + 6.0, 7.6, PROF_CASINHA_RJ45_Y + 2.0)
    aplicar_booleana(casinha_t02, alivio_rj_t02, 'DIFFERENCE')
    aplicar_booleana(teste_02_portas, casinha_t02, 'UNION')

    cortes_t02 = []
    cortes_t02.append(
        extrudar_perfil_2d_xy("Furo_RJ45_T02", pts_rj45_xy_teste(0.0), -1.0, esp_t02_z + PROF_CASINHA_RJ45_Y + 3.0)
    )

    cx_uc_t = x_zero_rj_t02 + c_usbc
    r_uc_t = LARG_USBC / 2.0
    dx_uc_t = (ALT_USBC / 2.0) - r_uc_t
    yc_uc_t = y_eixo_pcb_t02 - r_uc_t
    pts_uc_t = []
    for i in range(13):
        ang = -math.pi / 2.0 + math.pi * (i / 12.0)
        pts_uc_t.append(((cx_uc_t + dx_uc_t) + r_uc_t * math.cos(ang), yc_uc_t + r_uc_t * math.sin(ang)))
    for i in range(13):
        ang = math.pi / 2.0 + math.pi * (i / 12.0)
        pts_uc_t.append(((cx_uc_t - dx_uc_t) + r_uc_t * math.cos(ang), yc_uc_t + r_uc_t * math.sin(ang)))
    cortes_t02.append(extrudar_perfil_2d_xy("Furo_USBC_T02", pts_uc_t, -1.0, esp_t02_z + 3.0))

    cx_hd_t = x_zero_rj_t02 + c_hdmi
    y_reta_t = y_eixo_pcb_t02 - ACIMA_PCB_HDMI
    y_ch_t   = y_eixo_pcb_t02 + AFUNDADO_PCB_HDMI
    mh_t = ALT_HDMI / 2.0
    pts_hd_t = [
        (cx_hd_t - mh_t,       y_reta_t),
        (cx_hd_t + mh_t,       y_reta_t),
        (cx_hd_t + mh_t,       y_ch_t - 1.5),
        (cx_hd_t + mh_t - 2.2, y_ch_t),
        (cx_hd_t - mh_t + 2.2, y_ch_t),
        (cx_hd_t - mh_t,       y_ch_t - 1.5),
    ]
    cortes_t02.append(extrudar_perfil_2d_xy("Furo_HDMI_T02", pts_hd_t, -1.0, esp_t02_z + 3.0))

    cx_u3_t = x_zero_rj_t02 + c_usb3
    yc_u3_t = y_eixo_pcb_t02 + ((AFUNDADO_PCB_USB3 - ACIMA_PCB_USB3) / 2.0)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(cx_u3_t, yc_u3_t, z_c_t02))
    u3_t = bpy.context.active_object
    u3_t.scale = (ALT_USB3, LARG_TOTAL_USB3, esp_t02_z * 3.0)
    cortes_t02.append(u3_t)

    cx_sd_t = x_zero_rj_t02 + c_sd
    bpy.ops.mesh.primitive_cube_add(size=1, location=(cx_sd_t, y_eixo_pcb_t02 - ((LARG_SD - 0.3) / 2.0), z_c_t02))
    sd_t = bpy.context.active_object
    sd_t.scale = (ALT_SD, LARG_SD + 0.3, esp_t02_z * 3.0)
    cortes_t02.append(sd_t)

    aplicar_booleana(teste_02_portas, unir_objetos(cortes_t02), 'DIFFERENCE')

    # Alívios internos idênticos ao espelho principal (borda do RJ45, USB-C e contorno HDMI/USB3/SD)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(cx_rj_t, y_eixo_pcb_t02 - 1.2, esp_t02_z - 1.0))
    rel_rj_t02 = bpy.context.active_object
    rel_rj_t02.scale = (COMP_CARCACA_RJ45 + 2.0, 7.4, 2.4)
    aplicar_booleana(teste_02_portas, rel_rj_t02, 'DIFFERENCE')

    bpy.ops.mesh.primitive_cube_add(size=1, location=(cx_uc_t, y_eixo_pcb_t02 - 2.0, esp_t02_z - 0.75))
    rel_uc_t02 = bpy.context.active_object
    rel_uc_t02.scale = (ALT_USBC + 3.0, 4.8, 1.8)
    aplicar_booleana(teste_02_portas, rel_uc_t02, 'DIFFERENCE')

    x_ini_rel_t02 = x_zero_rj_t02 + 28.0
    x_fim_rel_t02 = x_zero_rj_t02 + 114.0
    bpy.ops.mesh.primitive_cube_add(
        size=1, location=((x_ini_rel_t02 + x_fim_rel_t02) / 2.0, y_eixo_pcb_t02 - 0.3, esp_t02_z - 0.7)
    )
    rel_cont_t02 = bpy.context.active_object
    rel_cont_t02.scale = (x_fim_rel_t02 - x_ini_rel_t02, 7.4, 1.6)
    aplicar_booleana(teste_02_portas, rel_cont_t02, 'DIFFERENCE')

    x_ini_rasgo_t02 = x_zero_rj_t02 - 3.5
    x_fim_rasgo_t02 = x_zero_rj_t02 + 115.0
    bpy.ops.mesh.primitive_cube_add(
        size=1,
        location=(
            (x_ini_rasgo_t02 + x_fim_rasgo_t02) / 2.0,
            y_eixo_pcb_t02 + (ESP_PCB_PLACA / 2.0),
            esp_t02_z - (PROF_RASGO_PCB / 2.0) + 0.2,
        ),
    )
    rasgo_pcb_t02 = bpy.context.active_object
    rasgo_pcb_t02.scale = (x_fim_rasgo_t02 - x_ini_rasgo_t02, ESP_RASGO_PCB, PROF_RASGO_PCB + 0.4)
    aplicar_booleana(teste_02_portas, rasgo_pcb_t02, 'DIFFERENCE')
    pecas_teste.append(teste_02_portas)

    # --------------------------------------------------------------------------
    # PEÇAS DE TESTE 03A E 03B: RÉGUA TOPO ESTREITA + TRAVA EM "L" FINA (10.0 mm c/ ponte 2.4 mm)
    # --------------------------------------------------------------------------
    larg_t03_x = 132.0
    comp_t03_y = 18.5  # Estreita mantendo borda ao redor do furo de 16 mm do botão Power
    esp_t03_z  = 6.0   # Mantém exatamente todos os relevos (4.2 mm LED, 3.5 mm cauda, 1+1.5+3.5 P2)
    y_t03a = 20.0
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x_col, y_t03a, esp_t03_z / 2.0))
    teste_03a_regua = bpy.context.active_object
    teste_03a_regua.name = "TESTE_03A_Regua_Topo_USB_P2_LEDs"
    teste_03a_regua.scale = (larg_t03_x, comp_t03_y, esp_t03_z)
    bpy.ops.object.transform_apply(scale=True)

    dx_t03 = x_col - ((X_INI_MOD_TOPO + X_FIM_MOD_TOPO) / 2.0)
    x_ini_t03, x_deg_t03, x_fim_t03, y_io_t03, y_pcb_t03 = cortar_usb2_p2_caderno_exato(
        teste_03a_regua, (x_junta_dir - ESP_PILAR_DIR_USB) + dx_t03, y_t03a,
        z_face_ext_topo=0.0, z_face_int_baixo=esp_t03_z,
        incluir_botao=True, x_bot=X_BOTAO_POWER + dx_t03, pino_dir_na_parede=True
    )
    pecas_teste.append(teste_03a_regua)

    y_t03b = -16.0
    teste_03b_trava = criar_trava_usb_p2_medidas_caderno(
        "TESTE_03B_Trava_Formato_L_Placa_USB_P2",
        x_ini_t03, x_deg_t03, x_fim_t03, y_t03b, y_t03b + (y_pcb_t03 - y_io_t03),
        0.0, +1.0, pino_dir_na_parede=True,
        larg_y_custom=10.0, esp_ponte_custom=2.4
    )
    pecas_teste.append(teste_03b_trava)

    # --------------------------------------------------------------------------
    # PEÇA DE TESTE 04: SUPORTE FINO DO DC JACK + PLUGUE L (SAÍDA LIVRE EM -X)
    # --------------------------------------------------------------------------
    teste_04_dc = _criar_suporte_dc_teste_fino(
        "TESTE_04_Suporte_DC_Jack_33mm", x_col + 18.0, -56.0
    )
    pecas_teste.append(teste_04_dc)

    # --------------------------------------------------------------------------
    # PEÇA DE TESTE 08: ARO FINO (8 MM) DO STEP-DOWN (TESTA ENCAIXE 51.6 x 20.4 x 26.8 mm)
    # --------------------------------------------------------------------------
    esp_sd_t = 2.2
    alt_sd_t = 8.0
    y_t08    = -135.0
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x_col, y_t08, alt_sd_t / 2.0))
    teste_08_sd = bpy.context.active_object
    teste_08_sd.name = "TESTE_08_Aro_StepDown_Fino"
    teste_08_sd.scale = (COMP_STEPDOWN_Y + 2.0 * esp_sd_t, ALT_STEPDOWN_Z + 2.0 * esp_sd_t, alt_sd_t)
    bpy.ops.object.transform_apply(scale=True)

    bpy.ops.mesh.primitive_cube_add(size=1, location=(x_col, y_t08, alt_sd_t / 2.0))
    vao_sd = bpy.context.active_object
    vao_sd.scale = (COMP_STEPDOWN_Y, ALT_STEPDOWN_Z, alt_sd_t * 3.0)
    aplicar_booleana(teste_08_sd, vao_sd, 'DIFFERENCE')
    pecas_teste.append(teste_08_sd)

    # --------------------------------------------------------------------------
    # PEÇAS DE TESTE 05 E 06: PRENDEDOR FINO (6 MM), ESPIGAS E BORBOLETA COMPACTOS
    # --------------------------------------------------------------------------
    y_fila_con = -92.0

    # Prendedor de fio fino (6.0 mm de profundidade em vez de 12 mm!)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x_col - 48.0, y_fila_con, 4.4))
    t05 = bpy.context.active_object
    t05.name = "TESTE_05_Prendedor_Fio_42mm"
    t05.scale = (8.8, 6.0, 8.8)
    bpy.ops.object.transform_apply(scale=True)
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=28, radius=DIAM_FIO_FONTE / 2.0, depth=12.0,
        location=(x_col - 48.0, y_fila_con, 4.4), rotation=(math.pi / 2.0, 0.0, 0.0)
    )
    aplicar_booleana(t05, bpy.context.active_object, 'DIFFERENCE')
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x_col - 48.0, y_fila_con, 7.2))
    boca_t05 = bpy.context.active_object
    boca_t05.scale = (BOCA_FIO_FONTE, 12.0, 5.0)
    aplicar_booleana(t05, boca_t05, 'DIFFERENCE')
    pecas_teste.append(t05)

    bpy.ops.mesh.primitive_cube_add(size=1, location=(x_col - 22.0, y_fila_con, 2.25))
    t06a = bpy.context.active_object
    t06a.name = "TESTE_06A_Conector_Macho"
    t06a.scale = (13.0, 9.0, 4.5)
    bpy.ops.object.transform_apply(scale=True)
    aplicar_booleana(t06a, criar_pino((x_col - 22.0, y_fila_con, 4.5), rot_z), 'UNION')
    pecas_teste.append(t06a)

    bpy.ops.mesh.primitive_cube_add(size=1, location=(x_col - 2.0, y_fila_con, 2.5))
    t06b = bpy.context.active_object
    t06b.name = "TESTE_06B_Conector_Femea"
    t06b.scale = (13.0, 9.0, 5.0)
    bpy.ops.object.transform_apply(scale=True)
    aplicar_booleana(t06b, criar_furo((x_col - 2.0, y_fila_con, 5.0), rot_z), 'DIFFERENCE')
    pecas_teste.append(t06b)

    bpy.ops.mesh.primitive_cube_add(size=1, location=(x_col + 24.0, y_fila_con, 2.2))
    t06c = bpy.context.active_object
    t06c.name = "TESTE_06C_Bloco_Cavidade_Borboleta"
    t06c.scale = (14.5, 17.0, 4.4)  # 4.4 mm (3.2 mm cavidade + 1.2 mm fundo)
    bpy.ops.object.transform_apply(scale=True)
    cav_teste = criar_cavidade_borboleta((x_col + 24.0, y_fila_con, 4.4), 'XY', 'Y', -1.0)
    aplicar_booleana(t06c, cav_teste, 'DIFFERENCE')
    pecas_teste.append(t06c)

    t06d = criar_peca_borboleta_plana(
        "TESTE_06D_Trava_Borboleta_PressFit", x_col + 46.0, y_fila_con, z_base=0.0
    )
    pecas_teste.append(t06d)

    # --------------------------------------------------------------------------
    # PEÇA DE TESTE 07: GRAFO ULTRA-LEVE DOS 4 PARAFUSOS (CAMINHO MÍNIMO PURO: 3 HASTES!)
    # --------------------------------------------------------------------------
    x_grafo_base = X_GRADE_TESTES_GRAFO  # +530.0 mm
    y_grafo_base = -65.0
    partes_grafo = []
    furos_grafo  = []

    pts_grafo_xy = {
        cod: (x_grafo_base + (yp - y_p6), y_grafo_base + (zp - z_base_pcb_real))
        for cod, (yp, zp) in COORDENADAS_PARAFUSOS_PLACA.items()
    }

    # Menor caminho absoluto ligando os 4 furos (apenas 3 arestas finas, sem braço extra!)
    arestas_grafo = [("P6", "P5"), ("P5", "P2"), ("P2", "P1")]
    alt_haste_g = 1.8
    for a1, a2 in arestas_grafo:
        x1, y1 = pts_grafo_xy[a1]
        x2, y2 = pts_grafo_xy[a2]
        comp_h = math.hypot(x2 - x1, y2 - y1)
        ang_h  = math.atan2(y2 - y1, x2 - x1)
        bpy.ops.mesh.primitive_cube_add(
            size=1, location=((x1 + x2) / 2.0, (y1 + y2) / 2.0, alt_haste_g / 2.0),
            rotation=(0.0, 0.0, ang_h)
        )
        h = bpy.context.active_object
        h.scale = (comp_h, 2.0, alt_haste_g)
        bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
        partes_grafo.append(h)

    for cod, (gx, gy) in pts_grafo_xy.items():
        tem_colarinho = cod in STANDOFFS_COM_COLARINHO
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=32, radius=DIAM_BASE_STANDOFF / 2.0, depth=ALT_BASE_STANDOFF,
            location=(gx, gy, ALT_BASE_STANDOFF / 2.0)
        )
        partes_grafo.append(bpy.context.active_object)

        if tem_colarinho:
            bpy.ops.mesh.primitive_cylinder_add(
                vertices=32, radius=DIAM_TOPO_STANDOFF / 2.0, depth=ALT_TOPO_STANDOFF,
                location=(gx, gy, ALT_BASE_STANDOFF + (ALT_TOPO_STANDOFF / 2.0))
            )
            partes_grafo.append(bpy.context.active_object)

        alt_f = ALT_BASE_STANDOFF + (ALT_TOPO_STANDOFF if tem_colarinho else 0.0)
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=28, radius=DIAM_FURO_PARAFUSO / 2.0, depth=alt_f + 2.0,
            location=(gx, gy, alt_f / 2.0)
        )
        furos_grafo.append(bpy.context.active_object)

    teste_07_grafo = unir_objetos(partes_grafo)
    teste_07_grafo.name = "TESTE_07_Grafo_4_Parafusos"
    aplicar_booleana(teste_07_grafo, unir_objetos(furos_grafo), 'DIFFERENCE')
    pecas_teste.append(teste_07_grafo)

    return pecas_teste
