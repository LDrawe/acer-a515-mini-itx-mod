# ==============================================================================
# PEÇAS DE TESTE INDEPENDENTES (EM Z = 0, ORGANIZADAS EM GRADE A +250 MM DO GABINETE)
# - TESTE_01_Encaixe_Fonte_109mm_Exatos (Sem enrolador e sem parede fantasma!)
# - TESTE_02_Regua_Portas_Placa_Mae
# - TESTE_03A_Regua_Topo_USB_P2_LEDs
# - TESTE_03B_Trava_Formato_L_Placa_USB_P2
# - TESTE_04_Suporte_DC_Jack_33mm (Novo modelo de chão)
# - TESTE_05_Prendedor_Fio_42mm
# - TESTE_06A/06B (Conectores Macho/Fêmea) + TESTE_06C/06D (Par Borboleta Press-Fit)
# - TESTE_07_Grafo_Parafusos_Sem_P3 (Isolado em coluna exclusiva, zero sobreposição)
# ==============================================================================
import bpy
import math
from config import (
    ESP_PAREDE, LARGURA_FONTE_X, ALTURA_FONTE_Z,
    PROF_REBAIXO_TRASEIRO_FONTE, COMP_FONTE_Y, ESP_PAREDE_FONTE, DIAM_CABO_FONTE,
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
    y_p6, z_base_pcb_real, y_borda_dir_pcb, z_fundo_degrau_177, z_topo_borda_112,
    LARG_MOD_TOPO_Y, X_INI_MOD_TOPO, X_FIM_MOD_TOPO,
    X_BOTAO_POWER, X_SWITCH_FANS, x_junta_dir, ESP_PILAR_DIR_USB,
    rot_z, X_GRADE_TESTES_COL1, X_GRADE_TESTES_GRAFO,
)
from utils import (
    unir_objetos, extrudar_perfil_2d_xy, extrudar_perfil_2d_yz,
    aplicar_booleana, criar_pino, criar_furo,
    criar_cavidade_borboleta, criar_peca_borboleta_plana,
    cortar_mesh_quadrado_parede,
)
from io_modular import (
    cortar_usb2_p2_caderno_exato, criar_trava_usb_p2_medidas_caderno,
)
from modulos_internos import (
    criar_prendedor_fio_42mm_modular, criar_suporte_chao_dc_jack_33mm,
)


def _criar_corte_u_saida_cabo_yz(x_c, esp_x, y_c, z_centro_arco, z_topo_aberto, diametro):
    """Perfil 'U' único em BMesh no plano YZ (sem auto-interseção cilindro/cubo)."""
    raio = diametro / 2.0
    pts = [(y_c - raio, z_topo_aberto)]
    num_seg = 28
    for i in range(num_seg + 1):
        ang = math.pi + math.pi * (i / float(num_seg))
        pts.append((y_c + raio * math.cos(ang), z_centro_arco + raio * math.sin(ang)))
    pts.append((y_c + raio, z_topo_aberto))
    return extrudar_perfil_2d_yz("Corte_U_Cabo_T01", pts, x_c, esp_x)


def criar_pecas_de_teste():
    pecas_teste = []
    x_col = X_GRADE_TESTES_COL1  # +320.0 mm (+250 mm além da borda externa do gabinete)

    # --------------------------------------------------------------------------
    # PEÇA DE TESTE 01: ENCAIXE DA FONTE (109.0mm EXATOS, SEM ENROLADOR E SEM PAREDE FANTASMA)
    # --------------------------------------------------------------------------
    comp_total_fonte_x = ESP_PAREDE_FONTE + COMP_FONTE_Y + ESP_PAREDE
    larg_total_fonte_y = LARGURA_FONTE_X + ESP_PAREDE_FONTE + ESP_PAREDE
    alt_total_fonte_z  = ESP_PAREDE_FONTE + ALTURA_FONTE_Z

    y_t01 = 130.0
    z_c_t01 = alt_total_fonte_z / 2.0

    bpy.ops.mesh.primitive_cube_add(size=1, location=(x_col, y_t01, z_c_t01))
    teste_01_fonte = bpy.context.active_object
    teste_01_fonte.name = "TESTE_01_Encaixe_Fonte_109mm_Exatos"
    teste_01_fonte.scale = (comp_total_fonte_x, larg_total_fonte_y, alt_total_fonte_z)
    bpy.ops.object.transform_apply(scale=True)

    z_chao_t01 = ESP_PAREDE_FONTE
    z_meio_vao_t01 = z_chao_t01 + (ALTURA_FONTE_Z / 2.0)

    x_ini_vao_t01 = (x_col - (comp_total_fonte_x / 2.0)) + ESP_PAREDE_FONTE
    x_c_vao_t01 = x_ini_vao_t01 + (COMP_FONTE_Y / 2.0)
    y_c_vao_t01 = (y_t01 - (larg_total_fonte_y / 2.0)) + ESP_PAREDE_FONTE + (LARGURA_FONTE_X / 2.0)

    # 1. Vão principal de 105.6 mm aplicado individualmente
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x_c_vao_t01, y_c_vao_t01, z_meio_vao_t01 + 2.0))
    vao_t01 = bpy.context.active_object
    vao_t01.scale = (COMP_FONTE_Y, LARGURA_FONTE_X, ALTURA_FONTE_Z + 4.0)
    aplicar_booleana(teste_01_fonte, vao_t01, 'DIFFERENCE')

    # 2. Rebaixo traseiro de 3.4 mm com sobreposição interna de 2.0 mm em -X (elimina a parede fantasma!)
    x_face_int_dir_t01 = (x_col + (comp_total_fonte_x / 2.0)) - ESP_PAREDE
    sobreposicao_x = 2.0
    comp_rebaixo_limpo = PROF_REBAIXO_TRASEIRO_FONTE + sobreposicao_x
    x_c_rebaixo_limpo = x_face_int_dir_t01 + (PROF_REBAIXO_TRASEIRO_FONTE / 2.0) - (sobreposicao_x / 2.0)

    bpy.ops.mesh.primitive_cube_add(
        size=1, location=(x_c_rebaixo_limpo, y_c_vao_t01, z_meio_vao_t01 + 2.0)
    )
    rebaixo_t01 = bpy.context.active_object
    rebaixo_t01.scale = (comp_rebaixo_limpo, LARGURA_FONTE_X, ALTURA_FONTE_Z + 4.0)
    aplicar_booleana(teste_01_fonte, rebaixo_t01, 'DIFFERENCE')

    # 3. Janela traseira passante para o cabo AC (com batente de 1.8 mm ao redor)
    x_par_dir_t01 = (x_col + (comp_total_fonte_x / 2.0)) - (ESP_PAREDE / 2.0)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x_par_dir_t01, y_c_vao_t01, z_meio_vao_t01))
    furo_pass_t01 = bpy.context.active_object
    furo_pass_t01.scale = (ESP_PAREDE * 3.0, LARGURA_FONTE_X - 3.6, ALTURA_FONTE_Z - 3.6)
    aplicar_booleana(teste_01_fonte, furo_pass_t01, 'DIFFERENCE')

    # 4. Rasgo frontal em "U" de saída do cabo DC usando perfil BMesh único
    x_par_esq_t01 = (x_col - (comp_total_fonte_x / 2.0)) + (ESP_PAREDE_FONTE / 2.0)
    z_furo_cabo_t01 = z_chao_t01 + (ALTURA_FONTE_Z * 0.45)
    corte_u_t01 = _criar_corte_u_saida_cabo_yz(
        x_par_esq_t01, ESP_PAREDE_FONTE * 4.0, y_c_vao_t01,
        z_furo_cabo_t01, alt_total_fonte_z + 4.0, DIAM_CABO_FONTE
    )
    aplicar_booleana(teste_01_fonte, corte_u_t01, 'DIFFERENCE')

    # 5. Malha quadrada no chão e na parede lateral do teste da fonte
    cortar_mesh_quadrado_parede(
        teste_01_fonte, 'XY',
        x_ini_vao_t01 + 8.0, x_face_int_dir_t01 - 8.0,
        y_c_vao_t01 - (LARGURA_FONTE_X / 2.0) + 4.0, y_c_vao_t01 + (LARGURA_FONTE_X / 2.0) - 4.0,
        z_chao_t01 / 2.0, ESP_PAREDE_FONTE * 3.0
    )
    y_par_lat_t01 = (y_t01 + (larg_total_fonte_y / 2.0)) - (ESP_PAREDE / 2.0)
    cortar_mesh_quadrado_parede(
        teste_01_fonte, 'XZ',
        x_ini_vao_t01 + 10.0, x_face_int_dir_t01 - 10.0,
        z_chao_t01 + 8.0, alt_total_fonte_z - 6.0,
        y_par_lat_t01, ESP_PAREDE * 3.0
    )
    pecas_teste.append(teste_01_fonte)

    # --------------------------------------------------------------------------
    # PEÇA DE TESTE 02: RÉGUA DAS 5 CONEXÕES (COM TRILHA ESTENDIDA PÓS-SD + ALÍVIO BORDA RJ45)
    # --------------------------------------------------------------------------
    larg_t02_x = 128.0
    comp_t02_y = 22.0
    esp_t02_z  = 6.0
    y_t02 = 65.0
    z_c_t02 = esp_t02_z / 2.0

    bpy.ops.mesh.primitive_cube_add(size=1, location=(x_col, y_t02, z_c_t02))
    teste_02_portas = bpy.context.active_object
    teste_02_portas.name = "TESTE_02_Regua_Portas_Placa_Mae"
    teste_02_portas.scale = (larg_t02_x, comp_t02_y, esp_t02_z)
    bpy.ops.object.transform_apply(scale=True)

    y_eixo_pcb_t02 = y_t02 - 1.0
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
        "Casinha_T02", pts_rj45_xy_teste(folga=1.6), esp_t02_z - 0.5, PROF_CASINHA_RJ45_Y + 0.5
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
    bpy.ops.mesh.primitive_cube_add(
        size=1, location=(cx_rj_t, y_eixo_pcb_t02 - 1.2, esp_t02_z - 1.0)
    )
    rel_rj_t02 = bpy.context.active_object
    rel_rj_t02.scale = (COMP_CARCACA_RJ45 + 2.0, 7.4, 2.4)
    aplicar_booleana(teste_02_portas, rel_rj_t02, 'DIFFERENCE')

    bpy.ops.mesh.primitive_cube_add(
        size=1, location=(cx_uc_t, y_eixo_pcb_t02 - 2.0, esp_t02_z - 0.75)
    )
    rel_uc_t02 = bpy.context.active_object
    rel_uc_t02.scale = (ALT_USBC + 3.0, 4.8, 1.8)
    aplicar_booleana(teste_02_portas, rel_uc_t02, 'DIFFERENCE')

    x_ini_rel_t02 = x_zero_rj_t02 + 28.0
    x_fim_rel_t02 = x_zero_rj_t02 + 114.0  # Passa +17.6 mm além do fim do SD Card!
    bpy.ops.mesh.primitive_cube_add(
        size=1, location=((x_ini_rel_t02 + x_fim_rel_t02) / 2.0, y_eixo_pcb_t02 - 0.3, esp_t02_z - 0.7)
    )
    rel_cont_t02 = bpy.context.active_object
    rel_cont_t02.scale = (x_fim_rel_t02 - x_ini_rel_t02, 7.4, 1.6)
    aplicar_booleana(teste_02_portas, rel_cont_t02, 'DIFFERENCE')

    # Rasgo contínuo de 1.95 mm estendido além da ponta do SD Card (cobre os 112 mm + folga!)
    x_ini_rasgo_t02 = x_zero_rj_t02 - 3.5
    x_fim_rasgo_t02 = x_zero_rj_t02 + 115.0  # 18.6 mm após o fim do SD Card!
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
    # PEÇAS DE TESTE 03A E 03B: RÉGUA TOPO (BOTÕES + USB/P2/LEDs) E TRAVA EM "L"
    # --------------------------------------------------------------------------
    larg_t03_x = 134.0
    comp_t03_y = LARG_MOD_TOPO_Y
    esp_t03_z  = 6.0
    y_t03a = 15.0
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x_col, y_t03a, esp_t03_z / 2.0))
    teste_03a_regua = bpy.context.active_object
    teste_03a_regua.name = "TESTE_03A_Regua_Topo_USB_P2_LEDs"
    teste_03a_regua.scale = (larg_t03_x, comp_t03_y, esp_t03_z)
    bpy.ops.object.transform_apply(scale=True)

    dx_t03 = x_col - ((X_INI_MOD_TOPO + X_FIM_MOD_TOPO) / 2.0)
    x_ini_t03, x_deg_t03, x_fim_t03, y_io_t03, y_pcb_t03 = cortar_usb2_p2_caderno_exato(
        teste_03a_regua, (x_junta_dir - ESP_PILAR_DIR_USB) + dx_t03, y_t03a,
        z_face_ext_topo=0.0, z_face_int_baixo=esp_t03_z,
        incluir_botao=True, x_bot=X_BOTAO_POWER + dx_t03,
        x_sw=X_SWITCH_FANS + dx_t03, pino_dir_na_parede=True
    )
    pecas_teste.append(teste_03a_regua)

    y_t03b = -25.0
    teste_03b_trava = criar_trava_usb_p2_medidas_caderno(
        "TESTE_03B_Trava_Formato_L_Placa_USB_P2",
        x_ini_t03, x_deg_t03, x_fim_t03, y_t03b, y_t03b + (y_pcb_t03 - y_io_t03),
        0.0, +1.0, pino_dir_na_parede=True
    )
    pecas_teste.append(teste_03b_trava)

    # --------------------------------------------------------------------------
    # PEÇA DE TESTE 04: NOVO SUPORTE DE CHÃO DO DC JACK + PLUGUE L (SAÍDA LIVRE EM -X!)
    # --------------------------------------------------------------------------
    teste_04_dc = criar_suporte_chao_dc_jack_33mm(
        "TESTE_04_Suporte_DC_Jack_33mm", x_col + 18.0, -70.0, 0.0, painel_chao_alvo=None
    )
    pecas_teste.append(teste_04_dc)

    # --------------------------------------------------------------------------
    # PEÇAS DE TESTE 05 E 06: PRENDEDOR 4.2MM, ESPIGAS E PAR BORBOLETA PRESS-FIT
    # --------------------------------------------------------------------------
    y_fila_conectores = -120.0
    teste_05_clip = criar_prendedor_fio_42mm_modular(
        "TESTE_05_Prendedor_Fio_42mm", x_col - 45.0, y_fila_conectores, 5.2, painel_lat_alvo=None
    )
    pecas_teste.append(teste_05_clip)

    bpy.ops.mesh.primitive_cube_add(size=1, location=(x_col - 20.0, y_fila_conectores, 4.0))
    t06a = bpy.context.active_object
    t06a.name = "TESTE_06A_Conector_Macho"
    t06a.scale = (16.0, 12.0, 8.0)
    bpy.ops.object.transform_apply(scale=True)
    aplicar_booleana(t06a, criar_pino((x_col - 20.0, y_fila_conectores, 8.0), rot_z), 'UNION')
    pecas_teste.append(t06a)

    bpy.ops.mesh.primitive_cube_add(size=1, location=(x_col + 2.0, y_fila_conectores, 4.0))
    t06b = bpy.context.active_object
    t06b.name = "TESTE_06B_Conector_Femea"
    t06b.scale = (16.0, 12.0, 8.0)
    bpy.ops.object.transform_apply(scale=True)
    aplicar_booleana(t06b, criar_furo((x_col + 2.0, y_fila_conectores, 8.0), rot_z), 'DIFFERENCE')
    pecas_teste.append(t06b)

    # Bloco de teste da cavidade borboleta cega + Trava borboleta macho ao lado
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x_col + 28.0, y_fila_conectores, 3.0))
    t06c = bpy.context.active_object
    t06c.name = "TESTE_06C_Bloco_Cavidade_Borboleta"
    t06c.scale = (18.0, 20.0, 6.0)
    bpy.ops.object.transform_apply(scale=True)
    cav_teste = criar_cavidade_borboleta((x_col + 28.0, y_fila_conectores, 6.0), 'XY', 'Y', -1.0)
    aplicar_booleana(t06c, cav_teste, 'DIFFERENCE')
    pecas_teste.append(t06c)

    t06d = criar_peca_borboleta_plana(
        "TESTE_06D_Trava_Borboleta_PressFit", x_col + 52.0, y_fila_conectores, z_base=0.0
    )
    pecas_teste.append(t06d)

    # --------------------------------------------------------------------------
    # PEÇA DE TESTE 07: GRAFO CALIBRADO DOS 4 PARAFUSOS (P1, P2, P5, P6) + BARRA-GUIA DO I/O!
    # --------------------------------------------------------------------------
    x_grafo_base = X_GRADE_TESTES_GRAFO  # +530.0 mm (completamente livre das outras peças!)
    y_grafo_base = -65.0
    partes_grafo = []
    furos_grafo  = []

    def _pt_g(yp, zp):
        return (x_grafo_base + (yp - y_p6), y_grafo_base + (zp - z_base_pcb_real))

    pts_grafo_xy = {cod: _pt_g(yp, zp) for cod, (yp, zp) in COORDENADAS_PARAFUSOS_PLACA.items()}

    # Pontos da barra-guia reta representando a borda traseira do I/O (RJ45 -> SD Card)
    # Permite validar visualmente que a placa fica a 0.0° com o painel traseiro!
    pt_io_topo = _pt_g(y_borda_dir_pcb, z_topo_borda_112)
    pt_io_base = _pt_g(y_borda_dir_pcb, z_fundo_degrau_177)
    pts_ext = dict(pts_grafo_xy)
    pts_ext["IO_TOPO"] = pt_io_topo
    pts_ext["IO_BASE"] = pt_io_base

    # Caminho mínimo (Árvore Geradora Mínima: menor número de arestas passando pelos 4 furos + guia I/O)
    arestas_grafo = [
        ("P6", "P5"), ("P5", "P2"), ("P2", "P1"),
        ("P1", "IO_TOPO"), ("IO_TOPO", "IO_BASE"),
    ]
    alt_haste_g = 2.6
    for a1, a2 in arestas_grafo:
        x1, y1 = pts_ext[a1]
        x2, y2 = pts_ext[a2]
        comp_h = math.hypot(x2 - x1, y2 - y1)
        ang_h  = math.atan2(y2 - y1, x2 - x1)
        larg_h = 3.2 if a1.startswith("IO_") and a2.startswith("IO_") else 2.6
        bpy.ops.mesh.primitive_cube_add(
            size=1, location=((x1 + x2) / 2.0, (y1 + y2) / 2.0, alt_haste_g / 2.0),
            rotation=(0.0, 0.0, ang_h)
        )
        h = bpy.context.active_object
        h.scale = (comp_h, larg_h, alt_haste_g)
        bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
        partes_grafo.append(h)

    # Batente elevado de 2.0 mm na barra-guia traseira (encosta reto na borda do I/O para checar alinhamento)
    x_bar_io = pt_io_topo[0] + 1.6
    y_bar_io_c = (pt_io_topo[1] + pt_io_base[1]) / 2.0
    comp_bar_io = abs(pt_io_topo[1] - pt_io_base[1])
    bpy.ops.mesh.primitive_cube_add(
        size=1, location=(x_bar_io, y_bar_io_c, (ALT_BASE_STANDOFF + 1.5) / 2.0)
    )
    bat_io = bpy.context.active_object
    bat_io.scale = (2.4, comp_bar_io, ALT_BASE_STANDOFF + 1.5)
    partes_grafo.append(bat_io)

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
    teste_07_grafo.name = "TESTE_07_Grafo_4_Parafusos_Com_Guia_IO"
    aplicar_booleana(teste_07_grafo, unir_objetos(furos_grafo), 'DIFFERENCE')
    pecas_teste.append(teste_07_grafo)

    return pecas_teste
