# ==============================================================================
# PAINÉIS ESTRUTURAIS DO GABINETE (01A a 06D), MALHA DE VENTILAÇÃO,
# TRILHOS DOS MÓDULOS SLIDE-IN, ESPIGAS E CAVIDADES CEGAS DAS TRAVAS BORBOLETA
# ==============================================================================
import bpy
import math
from config import (
    LARGURA_X, ESP_PAREDE, Y_CORTE_UNICO,
    Y_PINOS_ALINHADOS_FRENTE, Y_PINOS_ALINHADOS_TRAS,
    LARGURA_FONTE_X, ALTURA_FONTE_Z, PROF_REBAIXO_TRASEIRO_FONTE, Z_ELEVACAO_FONTE,
    DIAM_FURO_SWITCH_FAN, COMP_REBAIXO_SWITCH_X, LARG_REBAIXO_SWITCH_Y,
    PAREDE_Z_SWITCH_FAN, X_SWITCH_TOPO_TRAS, Y_SWITCH_TOPO_TRAS,
    X_STEPDOWN, Z_STEPDOWN, JANELA_VISOR_SD_X, JANELA_VISOR_SD_Z,
    COMP_STEPDOWN_X, ALT_STEPDOWN_Z,
    z_junta_base, z_junta_topo, z_corte_horiz,
    alt_inf, z_inf_c, alt_sup, z_sup_c,
    y_junta_frente, y_junta_tras,
    comp_tb_frente, y_c_tb_frente, comp_tb_tras, y_c_tb_tras,
    comp_lat_frente, y_c_lat_frente, comp_lat_tras, y_c_lat_tras,
    x_junta_esq, x_junta_dir, x_esq_c, x_dir_c,
    z_base_c, z_topo_c, y_f_c, y_tras_c,
    rot_z, rot_y,
    x_centro_fonte, z_centro_fonte,
)
from utils import (
    unir_objetos, aplicar_booleana, criar_pino, criar_furo,
    criar_cavidade_borboleta, cortar_mesh_quadrado_parede,
)
from io_modular import (
    cortar_trilho_femea_modulo_topo,
    cortar_trilho_femea_espelho_traseiro,
)


def _criar_quadrante_lateral(nome, x_c, y_c, comp_y, z_c, alt_z):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x_c, y_c, z_c))
    obj = bpy.context.active_object
    obj.name = nome
    obj.scale = (ESP_PAREDE, comp_y, alt_z)
    bpy.ops.object.transform_apply(scale=True)
    return obj


def criar_paineis_estruturais():
    # Base (01A e 01B)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, y_c_tb_frente, z_base_c))
    base_frontal = bpy.context.active_object
    base_frontal.name = "01A_Base_Frontal"
    base_frontal.scale = (LARGURA_X, comp_tb_frente, ESP_PAREDE)
    bpy.ops.object.transform_apply(scale=True)

    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, y_c_tb_tras, z_base_c))
    base_traseira = bpy.context.active_object
    base_traseira.name = "01B_Base_Traseira"
    base_traseira.scale = (LARGURA_X, comp_tb_tras, ESP_PAREDE)
    bpy.ops.object.transform_apply(scale=True)

    # Topo (02A e 02B)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, y_c_tb_frente, z_topo_c))
    topo_frontal = bpy.context.active_object
    topo_frontal.name = "02A_Topo_Frontal"
    topo_frontal.scale = (LARGURA_X, comp_tb_frente, ESP_PAREDE)
    bpy.ops.object.transform_apply(scale=True)

    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, y_c_tb_tras, z_topo_c))
    topo_traseiro = bpy.context.active_object
    topo_traseiro.name = "02B_Topo_Traseiro"
    topo_traseiro.scale = (LARGURA_X, comp_tb_tras, ESP_PAREDE)
    bpy.ops.object.transform_apply(scale=True)

    # Recorte do Interruptor Caça 12V 20A (28.0 x 15.7 x 20.0 mm) no topo traseiro 02B (girado 90° em X!)
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=40, radius=DIAM_FURO_SWITCH_FAN / 2.0, depth=ESP_PAREDE * 3.0,
        location=(X_SWITCH_TOPO_TRAS, Y_SWITCH_TOPO_TRAS, z_topo_c)
    )
    aplicar_booleana(topo_traseiro, bpy.context.active_object, 'DIFFERENCE')

    # Chaveta anti-rotação na lateral +X do furo (capa vermelha abre de lado ao longo de X, sem sair p/ fora da tampa)
    bpy.ops.mesh.primitive_cube_add(
        size=1, location=(X_SWITCH_TOPO_TRAS + (DIAM_FURO_SWITCH_FAN / 2.0), Y_SWITCH_TOPO_TRAS, z_topo_c)
    )
    chaveta_sw = bpy.context.active_object
    chaveta_sw.scale = (2.6, 3.0, ESP_PAREDE * 3.0)
    aplicar_booleana(topo_traseiro, chaveta_sw, 'DIFFERENCE')

    # Rebaixo interno (28.8 x 16.4 mm) deixando parede superior de 1.8 mm p/ a porca dar aperto firme
    prof_reb_sw = ESP_PAREDE - PAREDE_Z_SWITCH_FAN  # 4.2 mm
    z_c_reb_sw = z_junta_topo + (prof_reb_sw / 2.0) - 0.2
    bpy.ops.mesh.primitive_cube_add(
        size=1, location=(X_SWITCH_TOPO_TRAS, Y_SWITCH_TOPO_TRAS, z_c_reb_sw)
    )
    reb_sw = bpy.context.active_object
    reb_sw.scale = (COMP_REBAIXO_SWITCH_X, LARG_REBAIXO_SWITCH_Y, prof_reb_sw + 0.4)
    aplicar_booleana(topo_traseiro, reb_sw, 'DIFFERENCE')

    # Frontal (03A e 03B) — 100% preenchidos com mesh quadrado limpo!
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, y_f_c, z_inf_c))
    frontal_inf = bpy.context.active_object
    frontal_inf.name = "03A_Frontal_Inferior"
    frontal_inf.scale = (LARGURA_X, ESP_PAREDE, alt_inf)
    bpy.ops.object.transform_apply(scale=True)

    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, y_f_c, z_sup_c))
    frontal_sup = bpy.context.active_object
    frontal_sup.name = "03B_Frontal_Superior"
    frontal_sup.scale = (LARGURA_X, ESP_PAREDE, alt_sup)
    bpy.ops.object.transform_apply(scale=True)

    # Mesh frontal proporcionado (~escala de fan de 140 mm) dividido em duas zonas enquadrando o Step-Down no meio!
    # Deixa faixas lisas na parte inferior (03A) e superior/moldura (03B) para as linhas topográficas!
    cortar_mesh_quadrado_parede(
        frontal_inf, 'XZ',
        -52.0, 52.0,
        z_junta_base + 24.0, z_corte_horiz - 12.0,
        y_f_c, ESP_PAREDE * 3.0
    )
    cortar_mesh_quadrado_parede(
        frontal_sup, 'XZ',
        -52.0, 52.0,
        Z_STEPDOWN + 24.0, z_junta_topo - 18.0,
        y_f_c, ESP_PAREDE * 3.0
    )

    # Janelinha frontal (36.0 x 20.5 mm) + rebaixo interno (2.5 mm) p/ o Step-Down HW-035 V3.0.0 em 03B!
    # Esconde os conectores brancos JST atrás da moldura preta e mostra os dois visores de 7 segmentos limpos!
    bpy.ops.mesh.primitive_cube_add(size=1, location=(X_STEPDOWN, y_f_c, Z_STEPDOWN))
    jan_sd = bpy.context.active_object
    jan_sd.scale = (JANELA_VISOR_SD_X, ESP_PAREDE * 3.0, JANELA_VISOR_SD_Z)
    aplicar_booleana(frontal_sup, jan_sd, 'DIFFERENCE')

    prof_reb_sd = 2.5
    bpy.ops.mesh.primitive_cube_add(
        size=1, location=(X_STEPDOWN, y_junta_frente - (prof_reb_sd / 2.0) + 0.25, Z_STEPDOWN)
    )
    reb_sd = bpy.context.active_object
    reb_sd.scale = (COMP_STEPDOWN_X + 0.2, prof_reb_sd + 0.5, ALT_STEPDOWN_Z + 0.2)
    aplicar_booleana(frontal_sup, reb_sd, 'DIFFERENCE')

    # Traseiro (04A e 04B)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, y_tras_c, z_inf_c))
    traseiro_inf = bpy.context.active_object
    traseiro_inf.name = "04A_Traseiro_Inferior"
    traseiro_inf.scale = (LARGURA_X, ESP_PAREDE, alt_inf)
    bpy.ops.object.transform_apply(scale=True)

    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, y_tras_c, z_sup_c))
    traseiro_sup = bpy.context.active_object
    traseiro_sup.name = "04B_Traseiro_Superior"
    traseiro_sup.scale = (LARGURA_X, ESP_PAREDE, alt_sup)
    bpy.ops.object.transform_apply(scale=True)

    # Parede Esquerda (05A a 05D): 100% lisa e fechada (berço estrutural da placa-mãe)
    lat_esq_inf_f = _criar_quadrante_lateral("05A_Lat_Esq_Inf_Frontal",  x_esq_c, y_c_lat_frente, comp_lat_frente, z_inf_c, alt_inf)
    lat_esq_inf_t = _criar_quadrante_lateral("05B_Lat_Esq_Inf_Traseira", x_esq_c, y_c_lat_tras,   comp_lat_tras,   z_inf_c, alt_inf)
    lat_esq_sup_f = _criar_quadrante_lateral("05C_Lat_Esq_Sup_Frontal",  x_esq_c, y_c_lat_frente, comp_lat_frente, z_sup_c, alt_sup)
    lat_esq_sup_t = _criar_quadrante_lateral("05D_Lat_Esq_Sup_Traseira", x_esq_c, y_c_lat_tras,   comp_lat_tras,   z_sup_c, alt_sup)

    # Parede Direita (06A a 06D): Toda com mesh quadrado
    lat_dir_inf_f = _criar_quadrante_lateral("06A_Lat_Dir_Inf_Frontal",  x_dir_c, y_c_lat_frente, comp_lat_frente, z_inf_c, alt_inf)
    lat_dir_inf_t = _criar_quadrante_lateral("06B_Lat_Dir_Inf_Traseira", x_dir_c, y_c_lat_tras,   comp_lat_tras,   z_inf_c, alt_inf)
    lat_dir_sup_f = _criar_quadrante_lateral("06C_Lat_Dir_Sup_Frontal",  x_dir_c, y_c_lat_frente, comp_lat_frente, z_sup_c, alt_sup)
    lat_dir_sup_t = _criar_quadrante_lateral("06D_Lat_Dir_Sup_Traseira", x_dir_c, y_c_lat_tras,   comp_lat_tras,   z_sup_c, alt_sup)

    # Em 06C_Lat_Dir_Sup_Frontal: agora 100% mesh contínuo limpo (Step-Down foi movido para a frente 03B!)
    cortar_mesh_quadrado_parede(
        lat_dir_sup_f, 'YZ', -126.0, -14.0,
        z_corte_horiz + 14.0, z_junta_topo - 18.0, x_dir_c, ESP_PAREDE * 3.0
    )

    cortar_mesh_quadrado_parede(
        lat_dir_sup_t, 'YZ', 14.0, 128.0,
        z_corte_horiz + 14.0, z_junta_topo - 18.0, x_dir_c, ESP_PAREDE * 3.0
    )
    cortar_mesh_quadrado_parede(
        lat_dir_inf_f, 'YZ', -128.0, -14.0,
        z_junta_base + 50.0, z_corte_horiz - 14.0, x_dir_c, ESP_PAREDE * 3.0
    )
    # Mesh em 06B na área da fonte (Z=58..97 mm, livre dos 4 furos de parafuso das abraçadeiras em Z=47 e Z=108.5!)
    cortar_mesh_quadrado_parede(
        lat_dir_inf_t, 'YZ', 46.0, 134.0,
        z_junta_base + Z_ELEVACAO_FONTE + 8.0, z_junta_base + Z_ELEVACAO_FONTE + ALTURA_FONTE_Z - 4.0,
        x_dir_c, ESP_PAREDE * 3.0
    )

    # Abertura e ranhuras de trilho do módulo slide-in superior em 02A_Topo_Frontal
    cortar_trilho_femea_modulo_topo(topo_frontal)

    # Abertura e ranhuras de trilho do módulo slide-in traseiro em 04A e 04B
    cortar_trilho_femea_espelho_traseiro(traseiro_inf, traseiro_sup)

    # Rebaixo interno de 3.4 mm + Janela traseira do cabo AC da fonte em 04A_Traseiro_Inferior
    # Aplicados sequencialmente (sem unir cubos sobrepostos) para evitar faces fantasmas
    bpy.ops.mesh.primitive_cube_add(
        size=1, location=(x_centro_fonte, y_junta_tras + (PROF_REBAIXO_TRASEIRO_FONTE / 2.0) - 0.2, z_centro_fonte)
    )
    encaixe_reto_fonte = bpy.context.active_object
    encaixe_reto_fonte.scale = (LARGURA_FONTE_X, PROF_REBAIXO_TRASEIRO_FONTE + 0.4, ALTURA_FONTE_Z)
    aplicar_booleana(traseiro_inf, encaixe_reto_fonte, 'DIFFERENCE')

    bpy.ops.mesh.primitive_cube_add(
        size=1, location=(x_centro_fonte, y_tras_c, z_centro_fonte)
    )
    furo_cabo_ac_fonte = bpy.context.active_object
    furo_cabo_ac_fonte.scale = (LARGURA_FONTE_X - 3.6, ESP_PAREDE * 4.0, ALTURA_FONTE_Z - 3.6)
    aplicar_booleana(traseiro_inf, furo_cabo_ac_fonte, 'DIFFERENCE')

    # Mesh quadrado nos painéis traseiros 04B e 04A
    cortar_mesh_quadrado_parede(
        traseiro_sup, 'XZ',
        -38.0, LARGURA_X / 2.0 - 16.0,
        z_corte_horiz + 14.0, z_junta_topo - 16.0,
        y_tras_c, ESP_PAREDE * 3.0
    )
    cortar_mesh_quadrado_parede(
        traseiro_inf, 'XZ',
        -38.0, 20.0,
        z_junta_base + 16.0, z_corte_horiz - 12.0,
        y_tras_c, ESP_PAREDE * 3.0
    )

    paineis_dict = {
        "01A": base_frontal,   "01B": base_traseira,
        "02A": topo_frontal,   "02B": topo_traseiro,
        "03A": frontal_inf,    "03B": frontal_sup,
        "04A": traseiro_inf,   "04B": traseiro_sup,
        "05A": lat_esq_inf_f,  "05B": lat_esq_inf_t,
        "05C": lat_esq_sup_f,  "05D": lat_esq_sup_t,
        "06A": lat_dir_inf_f,  "06B": lat_dir_inf_t,
        "06C": lat_dir_sup_f,  "06D": lat_dir_sup_t,
    }
    paineis_lista = list(paineis_dict.values())
    pinos_map = {obj: [] for obj in paineis_lista}
    furos_map = {obj: [] for obj in paineis_lista}
    return paineis_dict, paineis_lista, pinos_map, furos_map


def aplicar_espigas_e_cavidades_borboleta(paineis_dict, paineis_lista, pinos_map, furos_map):
    base_frontal  = paineis_dict["01A"]
    base_traseira = paineis_dict["01B"]
    topo_frontal  = paineis_dict["02A"]
    topo_traseiro = paineis_dict["02B"]
    frontal_inf   = paineis_dict["03A"]
    frontal_sup   = paineis_dict["03B"]
    traseiro_inf  = paineis_dict["04A"]
    traseiro_sup  = paineis_dict["04B"]
    lat_esq_inf_f = paineis_dict["05A"]
    lat_esq_inf_t = paineis_dict["05B"]
    lat_esq_sup_f = paineis_dict["05C"]
    lat_esq_sup_t = paineis_dict["05D"]
    lat_dir_inf_f = paineis_dict["06A"]
    lat_dir_inf_t = paineis_dict["06B"]
    lat_dir_sup_f = paineis_dict["06C"]
    lat_dir_sup_t = paineis_dict["06D"]

    # 1. Espigas (Pinos e Furos de Alinhamento) entre os Painéis
    for px in [-34.0, 34.0]:
        pinos_map[base_frontal].append(criar_pino((px, Y_CORTE_UNICO, z_base_c), rot_y))
        furos_map[base_traseira].append(criar_furo((px, Y_CORTE_UNICO, z_base_c), rot_y))
        pinos_map[topo_frontal].append(criar_pino((px, Y_CORTE_UNICO, z_topo_c), rot_y))
        furos_map[topo_traseiro].append(criar_furo((px, Y_CORTE_UNICO, z_topo_c), rot_y))

    for pz_v in [z_junta_base + 24.0, z_corte_horiz - 22.0]:
        for l_f, l_t, x_c in [(lat_esq_inf_f, lat_esq_inf_t, x_esq_c), (lat_dir_inf_f, lat_dir_inf_t, x_dir_c)]:
            pinos_map[l_f].append(criar_pino((x_c, Y_CORTE_UNICO, pz_v), rot_y, orientar_em_y=True))
            furos_map[l_t].append(criar_furo((x_c, Y_CORTE_UNICO, pz_v), rot_y, orientar_em_y=True))

    for pz_v in [z_corte_horiz + 22.0, z_junta_topo - 24.0]:
        for l_f, l_t, x_c in [(lat_esq_sup_f, lat_esq_sup_t, x_esq_c), (lat_dir_sup_f, lat_dir_sup_t, x_dir_c)]:
            pinos_map[l_f].append(criar_pino((x_c, Y_CORTE_UNICO, pz_v), rot_y, orientar_em_y=True))
            furos_map[l_t].append(criar_furo((x_c, Y_CORTE_UNICO, pz_v), rot_y, orientar_em_y=True))

    for px_h in [-34.0, 34.0]:
        pinos_map[frontal_inf].append(criar_pino((px_h, y_f_c, z_corte_horiz), rot_z))
        furos_map[frontal_sup].append(criar_furo((px_h, y_f_c, z_corte_horiz), rot_z))
        pinos_map[traseiro_inf].append(criar_pino((px_h, y_tras_c, z_corte_horiz), rot_z))
        furos_map[traseiro_sup].append(criar_furo((px_h, y_tras_c, z_corte_horiz), rot_z))

    for py_hf in Y_PINOS_ALINHADOS_FRENTE:
        for l_i, l_s, x_c in [(lat_esq_inf_f, lat_esq_sup_f, x_esq_c), (lat_dir_inf_f, lat_dir_sup_f, x_dir_c)]:
            pinos_map[l_i].append(criar_pino((x_c, py_hf, z_corte_horiz), rot_z, orientar_em_y=True))
            furos_map[l_s].append(criar_furo((x_c, py_hf, z_corte_horiz), rot_z, orientar_em_y=True))
            pinos_map[l_i].append(criar_pino((x_c, py_hf, z_junta_base), rot_z, orientar_em_y=True))
            furos_map[base_frontal].append(criar_furo((x_c, py_hf, z_junta_base), rot_z, orientar_em_y=True))
            pinos_map[l_s].append(criar_pino((x_c, py_hf, z_junta_topo), rot_z, orientar_em_y=True))
            furos_map[topo_frontal].append(criar_furo((x_c, py_hf, z_junta_topo), rot_z, orientar_em_y=True))

    for py_ht in Y_PINOS_ALINHADOS_TRAS:
        for l_i, l_s, x_c in [(lat_esq_inf_t, lat_esq_sup_t, x_esq_c), (lat_dir_inf_t, lat_dir_sup_t, x_dir_c)]:
            pinos_map[l_i].append(criar_pino((x_c, py_ht, z_corte_horiz), rot_z, orientar_em_y=True))
            furos_map[l_s].append(criar_furo((x_c, py_ht, z_corte_horiz), rot_z, orientar_em_y=True))
            pinos_map[l_i].append(criar_pino((x_c, py_ht, z_junta_base), rot_z, orientar_em_y=True))
            furos_map[base_traseira].append(criar_furo((x_c, py_ht, z_junta_base), rot_z, orientar_em_y=True))
            pinos_map[l_s].append(criar_pino((x_c, py_ht, z_junta_topo), rot_z, orientar_em_y=True))
            furos_map[topo_traseiro].append(criar_furo((x_c, py_ht, z_junta_topo), rot_z, orientar_em_y=True))

    for px in [-34.0, 34.0]:
        pinos_map[frontal_inf].append(criar_pino((px, y_f_c, z_junta_base), rot_z))
        furos_map[base_frontal].append(criar_furo((px, y_f_c, z_junta_base), rot_z))
        pinos_map[frontal_sup].append(criar_pino((px, y_f_c, z_junta_topo), rot_z))
        furos_map[topo_frontal].append(criar_furo((px, y_f_c, z_junta_topo), rot_z))

        pinos_map[traseiro_inf].append(criar_pino((px, y_tras_c, z_junta_base), rot_z))
        furos_map[base_traseira].append(criar_furo((px, y_tras_c, z_junta_base), rot_z))
        pinos_map[traseiro_sup].append(criar_pino((px, y_tras_c, z_junta_topo), rot_z))
        furos_map[topo_traseiro].append(criar_furo((px, y_tras_c, z_junta_topo), rot_z))

    for pz_inf in [z_junta_base + 24.0, z_corte_horiz - 22.0]:
        for l_if, x_c in [(lat_esq_inf_f, x_esq_c), (lat_dir_inf_f, x_dir_c)]:
            pinos_map[l_if].append(criar_pino((x_c, y_junta_frente, pz_inf), rot_y, orientar_em_y=True))
            furos_map[frontal_inf].append(criar_furo((x_c, y_junta_frente, pz_inf), rot_y, orientar_em_y=True))
        for l_it, x_c in [(lat_esq_inf_t, x_esq_c), (lat_dir_inf_t, x_dir_c)]:
            pinos_map[l_it].append(criar_pino((x_c, y_junta_tras, pz_inf), rot_y, orientar_em_y=True))
            furos_map[traseiro_inf].append(criar_furo((x_c, y_junta_tras, pz_inf), rot_y, orientar_em_y=True))

    for pz_sup in [z_corte_horiz + 22.0, z_junta_topo - 24.0]:
        for l_sf, x_c in [(lat_esq_sup_f, x_esq_c), (lat_dir_sup_f, x_dir_c)]:
            pinos_map[l_sf].append(criar_pino((x_c, y_junta_frente, pz_sup), rot_y, orientar_em_y=True))
            furos_map[frontal_sup].append(criar_furo((x_c, y_junta_frente, pz_sup), rot_y, orientar_em_y=True))
        for l_st, x_c in [(lat_esq_sup_t, x_esq_c), (lat_dir_sup_t, x_dir_c)]:
            pinos_map[l_st].append(criar_pino((x_c, y_junta_tras, pz_sup), rot_y, orientar_em_y=True))
            furos_map[traseiro_sup].append(criar_furo((x_c, y_junta_tras, pz_sup), rot_y, orientar_em_y=True))

    # 2. Cavidades Cegas das 16 Travas Borboleta (3.2 mm de profundidade na face interna)
    # 2.1 - Base (01A + 01B) na junta Y = 0.0, face interna Z = z_junta_base (20.0 mm), entra p/ -Z
    for px_b in [-16.0, 16.0]:
        for p_base in [base_frontal, base_traseira]:
            furos_map[p_base].append(
                criar_cavidade_borboleta((px_b, Y_CORTE_UNICO, z_junta_base), 'XY', 'Y', -1.0)
            )

    # 2.2 - Topo (02A + 02B) na junta Y = 0.0, face interna Z = z_junta_topo (224.0 mm), entra p/ +Z
    for px_t in [-16.0, 16.0]:
        for p_topo in [topo_frontal, topo_traseiro]:
            furos_map[p_topo].append(
                criar_cavidade_borboleta((px_t, Y_CORTE_UNICO, z_junta_topo), 'XY', 'Y', +1.0)
            )

    # 2.3 - Frontal (03A + 03B) na junta Z = 122.0, face interna Y = y_junta_frente (-146.0 mm), entra p/ -Y
    for px_f in [-16.0, 16.0]:
        for p_front in [frontal_inf, frontal_sup]:
            furos_map[p_front].append(
                criar_cavidade_borboleta((px_f, y_junta_frente, z_corte_horiz), 'XZ', 'Z', -1.0)
            )

    # 2.4 - Traseiro (04A + 04B) na junta Z = 122.0, face interna Y = y_junta_tras (+146.0 mm), entra p/ +Y
    for px_tr in [-12.0, 16.0]:
        for p_tras in [traseiro_inf, traseiro_sup]:
            furos_map[p_tras].append(
                criar_cavidade_borboleta((px_tr, y_junta_tras, z_corte_horiz), 'XZ', 'Z', +1.0)
            )

    # 2.5 - Lateral Esquerda (05A..05D), face interna X = x_junta_esq (-64.0 mm), entra p/ -X
    for pz_lat_v, p_f, p_t in [
        (72.0,  lat_esq_inf_f, lat_esq_inf_t),
        (172.0, lat_esq_sup_f, lat_esq_sup_t),
    ]:
        for p_alvo in [p_f, p_t]:
            furos_map[p_alvo].append(
                criar_cavidade_borboleta((x_junta_esq, Y_CORTE_UNICO, pz_lat_v), 'YZ', 'Y', -1.0)
            )

    for py_lat_h, p_i, p_s in [
        (-62.0, lat_esq_inf_f, lat_esq_sup_f),
        ( 62.0, lat_esq_inf_t, lat_esq_sup_t),
    ]:
        for p_alvo in [p_i, p_s]:
            furos_map[p_alvo].append(
                criar_cavidade_borboleta((x_junta_esq, py_lat_h, z_corte_horiz), 'YZ', 'Z', -1.0)
            )

    # 2.6 - Lateral Direita (06A..06D), face interna X = x_junta_dir (+64.0 mm), entra p/ +X
    for pz_lat_v, p_f, p_t in [
        (72.0,  lat_dir_inf_f, lat_dir_inf_t),
        (172.0, lat_dir_sup_f, lat_dir_sup_t),
    ]:
        for p_alvo in [p_f, p_t]:
            furos_map[p_alvo].append(
                criar_cavidade_borboleta((x_junta_dir, Y_CORTE_UNICO, pz_lat_v), 'YZ', 'Y', +1.0)
            )

    for py_lat_h, p_i, p_s in [
        (-62.0, lat_dir_inf_f, lat_dir_sup_f),
        ( 62.0, lat_dir_inf_t, lat_dir_sup_t),
    ]:
        for p_alvo in [p_i, p_s]:
            furos_map[p_alvo].append(
                criar_cavidade_borboleta((x_junta_dir, py_lat_h, z_corte_horiz), 'YZ', 'Z', +1.0)
            )

    # 3. Aplicar todas as Uniões (Pinos) e Diferenças (Furos + Cavidades Borboleta)
    for obj in paineis_lista:
        if pinos_map[obj]:
            aplicar_booleana(obj, unir_objetos(pinos_map[obj]), 'UNION', rapido_manifold=True)
        if furos_map[obj]:
            aplicar_booleana(obj, unir_objetos(furos_map[obj]), 'DIFFERENCE', rapido_manifold=True)
