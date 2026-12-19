# ==============================================================================
# MÓDULOS E SUPORTES INTERNOS DO GABINETE:
# - 08A..08D: Pés Modulares com Curva para os Dedos
# - 09A..09D: Molduras e Plataformas das 4 Ventoinhas de 120 mm + Exaustor Radiador
# - 07_Suporte_Fonte_Integrado_Parede: Suporte da Fonte c/ Enrolador "T" Integrado
#   e Túnel de Cabos 100% Manifold (Sem Parede Fantasma)
# - 12_P1..P6: Standoffs Fêmea da Placa-Mãe
# - 14A/14B: Prendedores de Cabo de 4.2 mm
# - 15_Suporte_Chao_DC_Jack_Plug_L: Suporte de Chão para DC Jack + Plugue 90°
# - 17A..17P: 16 Travas Borboleta Separadas (Deitadas no Plano XY)
# ==============================================================================
import bpy
import bmesh
import math
from config import (
    LARGURA_X, ESP_PAREDE, ALTURA_PE, Y_CORTE_UNICO,
    ESP_FAN_120, VAO_ENCAIXE_FAN, ESP_PAREDE_MOLDURA_FAN, ABA_APOIO_FAN,
    X_CENTRO_FANS, CENTROS_Y_FANS, Y_PINOS_ALINHADOS_FRENTE, Y_PINOS_ALINHADOS_TRAS,
    TAM_FURO_MESH_PAREDE, PASSO_MESH_PAREDE,
    LARGURA_FONTE_X, ALTURA_FONTE_Z, COMP_FONTE_Y, ESP_PAREDE_FONTE, DIAM_CABO_FONTE,
    COMP_HASTE_ENROLADOR_Y, LARG_HASTE_ENROLADOR_X, ALT_HASTE_ENROLADOR_Z,
    ESP_ABA_ENROLADOR_Y, LARG_ABA_ENROLADOR_X, ALT_ABA_ENROLADOR_Z,
    COMP_STEPDOWN_X, PROF_STEPDOWN_Y, ALT_STEPDOWN_Z,
    X_STEPDOWN, Z_STEPDOWN, y_junta_frente,
    DIAM_FIO_FONTE, BOCA_FIO_FONTE,
    LARG_CORRIGIDA_JACK_X, COMP_CORRIGIDO_JACK_Z, COMP_CORPO_L_ABAIXO_Z,
    PROF_DC_JACK_Y, ALT_ABINHA_DC_Z, DIAM_PLUG_L_FONTE,
    DIAM_BASE_STANDOFF, ALT_BASE_STANDOFF, DIAM_TOPO_STANDOFF,
    ALT_TOPO_STANDOFF, DIAM_FURO_PARAFUSO, DIAM_ROSCA_M25, X_FACE_PCB,
    COORDENADAS_PARAFUSOS_PLACA, STANDOFFS_COM_COLARINHO,
    z_junta_base, z_junta_topo, z_corte_horiz,
    y_ext_frente, y_ext_tras, y_junta_tras,
    x_junta_esq, x_junta_dir, z_base_c, z_topo_c,
    rot_z, rot_y, rot_x,
    x_centro_fonte, x_parede_esq_fonte, z_base_ext_suporte, z_chao_interno_fonte,
    z_centro_fonte, larg_suporte_sem_parede_dir, x_c_bloco_suporte,
    comp_ext_suporte, alt_ext_suporte, y_centro_suporte, z_centro_bloco_suporte,
    y_parede_frente_suporte, y_face_ext_frente_fonte, z_furo_cabo,
)
from utils import (
    unir_objetos, extrudar_perfil_2d_xz, extrudar_perfil_2d_yz, aplicar_booleana,
    criar_pino, criar_furo, criar_peca_borboleta_plana,
    criar_furo_parafuso_embutido_parede, criar_furo_rosca_m25,
    cortar_mesh_quadrado_parede, cortar_mesh_quadrado_total_fan,
)


# ==============================================================================
# 1. PEZINHOS MODULARES COM CURVA PARA OS DEDOS (08A a 08D)
# ==============================================================================
def criar_pezinho_modular_com_curva_dedo(nome, lx, ly, z_encosto_base):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(lx, ly, ALTURA_PE / 2.0))
    pe = bpy.context.active_object
    pe.name = nome
    bm = bmesh.new()
    bm.from_mesh(pe.data)
    for v in bm.verts:
        if v.co.z > 0:
            v.co.x *= 18.0
            v.co.y *= 36.0
        else:
            v.co.x *= 12.0
            v.co.y *= 24.0
        v.co.z *= ALTURA_PE
    bm.to_mesh(pe.data)
    bm.free()
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)

    pinos_pe = [
        criar_pino((lx, ly - 9.0, z_encosto_base), (0, 0, 0), orientar_em_y=True),
        criar_pino((lx, ly + 9.0, z_encosto_base), (0, 0, 0), orientar_em_y=True),
    ]
    aplicar_booleana(pe, unir_objetos(pinos_pe), 'UNION')

    cortes_dedo = []
    for s_x in [-1.0, 1.0]:
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=32, radius=8.5, depth=40.0,
            location=(lx + s_x * 13.5, ly, ALTURA_PE * 0.55),
            rotation=(math.pi / 2.0, 0, 0)
        )
        cortes_dedo.append(bpy.context.active_object)
    aplicar_booleana(pe, unir_objetos(cortes_dedo), 'DIFFERENCE')
    return pe


def criar_todos_pezinhos(base_frontal, base_traseira, furos_map):
    pos_pes = [
        ("08A_Pezinho_Modular_Frente_Esq", -LARGURA_X / 2.0 + 14.0, y_ext_frente + 26.0, base_frontal),
        ("08B_Pezinho_Modular_Frente_Dir",  LARGURA_X / 2.0 - 14.0, y_ext_frente + 26.0, base_frontal),
        ("08C_Pezinho_Modular_Tras_Esq",   -LARGURA_X / 2.0 + 14.0, y_ext_tras - 26.0,   base_traseira),
        ("08D_Pezinho_Modular_Tras_Dir",    LARGURA_X / 2.0 - 14.0, y_ext_tras - 26.0,   base_traseira),
    ]
    pes = []
    for nome_pe, px_pe, py_pe, base_alvo in pos_pes:
        pe = criar_pezinho_modular_com_curva_dedo(nome_pe, px_pe, py_pe, ALTURA_PE)
        pes.append(pe)
        furos_map[base_alvo].append(criar_furo((px_pe, py_pe - 9.0, ALTURA_PE), rot_z, orientar_em_y=True))
        furos_map[base_alvo].append(criar_furo((px_pe, py_pe + 9.0, ALTURA_PE), rot_z, orientar_em_y=True))
    return pes


# ==============================================================================
# 2. MOLDURAS SNAP-FIT DAS 4 VENTOINHAS DE 120 MM (FUNDIDAS EM 01A/01B/02A/02B!)
# ==============================================================================
def criar_suportes_fans_e_exaustor(
    base_frontal, base_traseira, topo_frontal, topo_traseiro,
    lat_esq_sup_f, lat_dir_sup_f, lat_esq_sup_t, lat_dir_sup_t,
    pinos_map, furos_map
):
    """
    Funde as 4 molduras com travas elásticas Snap-Fit diretamente nos painéis
    01A, 01B, 02A e 02B (peça contínua monolítica — ZERO pinos soltos, ZERO cola,
    ZERO parafusos extras e ZERO suportes na impressão 3D!).
    Abre um recorte limpo de 12 mm sobre X = ±50 mm na borda central (Y ≈ 0) para
    permitir o encaixe vertical desobstruído das travas borboleta!
    """
    alt_colar_base = 7.0
    fusao_raiz = 0.8  # Entra 0.8 mm no painel p/ união booleana 100% manifold (sem coplanaridade!)
    larg_ext_mold_x = VAO_ENCAIXE_FAN + (2.0 * ESP_PAREDE_MOLDURA_FAN)
    comp_ext_mold_y = VAO_ENCAIXE_FAN + (2.0 * 1.2)

    # 2A. Molduras + 4 Travas Snap-Fit FUNDIDAS na Base (01A e 01B)
    alt_colar_fusao = alt_colar_base + fusao_raiz
    z_colar_base_c  = (z_junta_base - fusao_raiz) + (alt_colar_fusao / 2.0)

    for painel_b, cy_fan in [
        (base_frontal,  CENTROS_Y_FANS[0]),
        (base_traseira, CENTROS_Y_FANS[1]),
    ]:
        cortar_mesh_quadrado_total_fan(painel_b, X_CENTRO_FANS, cy_fan, z_base_c, tem_radiador_esq=False)

        bpy.ops.mesh.primitive_cube_add(size=1, location=(X_CENTRO_FANS, cy_fan, z_colar_base_c))
        mold_b = bpy.context.active_object
        mold_b.name = f"Moldura_Fan_Fundida_{painel_b.name[:3]}"
        mold_b.scale = (larg_ext_mold_x, comp_ext_mold_y, alt_colar_fusao)
        bpy.ops.object.transform_apply(scale=True)

        # Vão interno da ventoinha + 2 recortes de 12 mm em X = ±50 mm na parede central (Y ≈ 0) p/ acesso das borboletas!
        cortes_mold_b = []
        bpy.ops.mesh.primitive_cube_add(size=1, location=(X_CENTRO_FANS, cy_fan, z_colar_base_c))
        vao_b = bpy.context.active_object
        vao_b.scale = (VAO_ENCAIXE_FAN, VAO_ENCAIXE_FAN, alt_colar_fusao + 4.0)
        cortes_mold_b.append(vao_b)
        for px_borb in (-50.0, 50.0):
            bpy.ops.mesh.primitive_cube_add(size=1, location=(px_borb, Y_CORTE_UNICO, z_colar_base_c))
            rec_b = bpy.context.active_object
            rec_b.scale = (12.0, 6.0, alt_colar_fusao + 4.0)
            cortes_mold_b.append(rec_b)
        aplicar_booleana(mold_b, unir_objetos(cortes_mold_b), 'DIFFERENCE')

        # 4 travas elásticas Snap-Fit nas bordas -Y e +Y (raiz fundida 0.8 mm no painel -> ZERO overhang!)
        # - Borda central (Y ≈ 0): espessura 1.75 mm, intercaladas em X ([-34,+18] vs [-18,+34]) -> longe das borboletas (±50)!
        # - Borda externa (Y = ±122.2): espessura 2.0 mm, X = [-22,+22] (frente) e [-24,+18] (traseira, longe da fonte 07B)!
        # - Folga mínima das pás giratórias (R=57 mm): >= 3.7 mm!
        partes_snap_b  = []
        larg_haste_x   = 14.0
        salto_garra    = 2.2
        z_raiz_b       = z_junta_base - fusao_raiz
        z_topo_fan_int = z_junta_base + ESP_FAN_120 + 0.35   # 45.35 mm (clica sobre a borda de 25 mm!)
        z_topo_garra   = z_topo_fan_int + 3.0                # 48.35 mm (chanfro 45° de entrada)
        eh_frente_b    = (cy_fan < 0.0)
        for sy in [-1.0, 1.0]:
            eh_borda_central = (eh_frente_b and sy > 0.0) or ((not eh_frente_b) and sy < 0.0)
            esp_haste_snap = 1.75 if eh_borda_central else 2.0
            if eh_borda_central:
                dxs_snap = [-34.0, 18.0] if eh_frente_b else [-18.0, 34.0]
            else:
                dxs_snap = [-22.0, 22.0] if eh_frente_b else [-24.0, 18.0]
            y_face_int = cy_fan + sy * (VAO_ENCAIXE_FAN / 2.0)
            y_face_ext = y_face_int + sy * esp_haste_snap
            y_ponta_g  = y_face_int - sy * salto_garra
            pts_snap_yz = [
                (y_face_ext, z_raiz_b),
                (y_face_int, z_raiz_b),
                (y_face_int, z_topo_fan_int),
                (y_ponta_g,  z_topo_fan_int),
                (y_ponta_g,  z_topo_fan_int + 0.9),
                (y_face_int, z_topo_garra),
                (y_face_ext, z_topo_garra),
            ]
            if sy < 0:
                pts_snap_yz.reverse()
            for dx_s in dxs_snap:
                partes_snap_b.append(
                    extrudar_perfil_2d_yz("Trava_SnapFit_Base", pts_snap_yz, X_CENTRO_FANS + dx_s, larg_haste_x)
                )

        aplicar_booleana(mold_b, unir_objetos(partes_snap_b), 'UNION')
        pinos_map[painel_b].append(mold_b)

    # 2B. Molduras + 4 Travas Snap-Fit FUNDIDAS no Topo (02A e 02B)
    #     Imprime de ponta-cabeça (face externa em Z=0) sem suportes e segura >4 kg com zero risco de soltar!
    z_colar_topo_c = (z_junta_topo + fusao_raiz) - (alt_colar_fusao / 2.0)

    for painel_t, cy_fan in [
        (topo_frontal,  CENTROS_Y_FANS[0]),
        (topo_traseiro, CENTROS_Y_FANS[1]),
    ]:
        cortar_mesh_quadrado_total_fan(
            painel_t, X_CENTRO_FANS, cy_fan, z_topo_c,
            tem_radiador_esq=(painel_t == topo_frontal),
            ilha_suporte_ctrl=True
        )

        bpy.ops.mesh.primitive_cube_add(size=1, location=(X_CENTRO_FANS, cy_fan, z_colar_topo_c))
        mold_t = bpy.context.active_object
        mold_t.name = f"Moldura_Fan_Fundida_{painel_t.name[:3]}"
        mold_t.scale = (larg_ext_mold_x, comp_ext_mold_y, alt_colar_fusao)
        bpy.ops.object.transform_apply(scale=True)

        cortes_mold_t = []
        bpy.ops.mesh.primitive_cube_add(size=1, location=(X_CENTRO_FANS, cy_fan, z_colar_topo_c))
        vao_t = bpy.context.active_object
        vao_t.scale = (VAO_ENCAIXE_FAN, VAO_ENCAIXE_FAN, alt_colar_fusao + 4.0)
        cortes_mold_t.append(vao_t)
        for px_borb in (-50.0, 50.0):
            bpy.ops.mesh.primitive_cube_add(size=1, location=(px_borb, Y_CORTE_UNICO, z_colar_topo_c))
            rec_t = bpy.context.active_object
            rec_t.scale = (12.0, 6.0, alt_colar_fusao + 4.0)
            cortes_mold_t.append(rec_t)
        aplicar_booleana(mold_t, unir_objetos(cortes_mold_t), 'DIFFERENCE')

        partes_snap_t   = []
        larg_haste_top  = 14.0
        salto_garra_top = 2.2
        z_raiz_t        = z_junta_topo + fusao_raiz
        z_base_fan_int  = z_junta_topo - ESP_FAN_120 - 0.35   # 198.65 mm
        z_ponta_garra   = z_base_fan_int - 3.2                # 195.45 mm
        eh_frente_t     = (cy_fan < 0.0)
        for sy in [-1.0, 1.0]:
            eh_borda_central = (eh_frente_t and sy > 0.0) or ((not eh_frente_t) and sy < 0.0)
            esp_haste_top = 1.75 if eh_borda_central else 2.0
            if eh_borda_central:
                dxs_snap = [-34.0, 18.0] if eh_frente_t else [-18.0, 34.0]
            else:
                dxs_snap = [-22.0, 22.0] if eh_frente_t else [-24.0, 24.0]
            y_face_int = cy_fan + sy * (VAO_ENCAIXE_FAN / 2.0)
            y_face_ext = y_face_int + sy * esp_haste_top
            y_ponta_g  = y_face_int - sy * salto_garra_top
            pts_snap_top = [
                (y_face_ext, z_raiz_t),
                (y_face_ext, z_ponta_garra),
                (y_face_int, z_ponta_garra),
                (y_ponta_g,  z_base_fan_int - 0.9),
                (y_ponta_g,  z_base_fan_int),
                (y_face_int, z_base_fan_int),
                (y_face_int, z_raiz_t),
            ]
            if sy < 0:
                pts_snap_top.reverse()
            for dx_s in dxs_snap:
                partes_snap_t.append(
                    extrudar_perfil_2d_yz("Trava_SnapFit_Topo", pts_snap_top, X_CENTRO_FANS + dx_s, larg_haste_top)
                )

        aplicar_booleana(mold_t, unir_objetos(partes_snap_t), 'UNION')
        pinos_map[painel_t].append(mold_t)

    # Grelha de exaustão dedicada do radiador no topo frontal (02A):
    # Estendida na frente até iy_rad = -11 para alinhar 100% com a frente do mesh da ventoinha!
    x_saida_radiador = -54.5
    y_centro_radiador = CENTROS_Y_FANS[0]  # -62.0 mm
    frestas_rad_topo = []
    for iy_rad in range(-11, 8):
        py_rad = y_centro_radiador + (iy_rad * PASSO_MESH_PAREDE)
        bpy.ops.mesh.primitive_cube_add(size=1, location=(x_saida_radiador, py_rad, z_topo_c))
        fr = bpy.context.active_object
        fr.scale = (9.0, TAM_FURO_MESH_PAREDE, ESP_PAREDE * 4.0)
        frestas_rad_topo.append(fr)
    aplicar_booleana(topo_frontal, unir_objetos(frestas_rad_topo), 'DIFFERENCE')

    return []


# ==============================================================================
# 2B. SUPORTES SUPERIORES COMPACTOS P/ 2 CONTROLES XBOX 360 / SERIES (20A e 20B)
#     - Fixados no Topo (02A em Y=-62 mm e 02B em Y=+62 mm) sobre o cubo morto das fans!
#     - Base compacta (52 x 32 x 4 mm) + 2 berços laterais (vão central aberto de 34 mm p/ o pack de pilhas do 360!)
#     - Parafusados por cima com 2x M2.5 x 7 mm em rosca cega de 4 mm (ZERO invasão nas fans!)
# ==============================================================================
def criar_suportes_controles_xbox_topo(topo_frontal, topo_traseiro, furos_map):
    z_topo_ext = z_junta_topo + ESP_PAREDE  # 230.0 mm
    suportes = []

    for nome_sup, painel_topo, cy_ctrl in [
        ("20A_Suporte_Topo_Controle_Xbox360_Frente", topo_frontal,  CENTROS_Y_FANS[0]),  # -62.0 mm
        ("20B_Suporte_Topo_Controle_Xbox360_Tras",   topo_traseiro, CENTROS_Y_FANS[1]),  # +62.0 mm
    ]:
        # Base plana discreta (54.0 x 32.0 x 4.0 mm) apoiada 100% sobre a ilha sólida central (54.4 x 35.2 mm) do mesh
        bpy.ops.mesh.primitive_cube_add(size=1, location=(X_CENTRO_FANS, cy_ctrl, z_topo_ext + 2.0))
        sup_obj = bpy.context.active_object
        sup_obj.name = nome_sup
        sup_obj.scale = (54.0, 32.0, 4.0)
        bpy.ops.object.transform_apply(scale=True)

        # Perfil YZ suave de cada berço (altura máx 26 mm, inclinação ergonômica ~15° p/ trás,
        # vão central 40.0 mm livre p/ pilhas AA do Xbox 360 sem fio [35-36 mm] e ótimo apoio p/ GameSir Nova Lite!)
        pts_berco_yz = [
            (cy_ctrl - 16.0, z_topo_ext + 3.5),
            (cy_ctrl - 16.0, z_topo_ext + 12.5),
            (cy_ctrl - 13.0, z_topo_ext + 14.0),
            (cy_ctrl - 10.5, z_topo_ext + 12.0),
            (cy_ctrl -  8.0, z_topo_ext +  7.5),
            (cy_ctrl +  2.5, z_topo_ext +  7.5),
            (cy_ctrl +  7.5, z_topo_ext + 14.0),
            (cy_ctrl + 10.5, z_topo_ext + 24.5),
            (cy_ctrl + 13.5, z_topo_ext + 26.0),
            (cy_ctrl + 16.0, z_topo_ext + 24.0),
            (cy_ctrl + 16.0, z_topo_ext + 3.5),
        ]
        # 2 braços de berço nas pontas (X = ±23.5 mm, 7.0 mm de espessura cada -> 40.0 mm abertos no centro, 54.0 mm externos!)
        for dx_b in [-23.5, 23.5]:
            braco = extrudar_perfil_2d_yz("Berco_Xbox360_Topo", pts_berco_yz, X_CENTRO_FANS + dx_b, 7.0)
            aplicar_booleana(sup_obj, braco, 'UNION')

        # 2 furos passantes Ø 2.9 mm na base (X = ±11 mm) p/ 2x M2.5 x 7 mm entrando 3 mm em rosca cega de 4 mm em 02A/02B!
        for dx_p in [-11.0, 11.0]:
            px_p = X_CENTRO_FANS + dx_p
            bpy.ops.mesh.primitive_cylinder_add(
                vertices=28, radius=2.9 / 2.0, depth=10.0,
                location=(px_p, cy_ctrl, z_topo_ext + 2.0)
            )
            aplicar_booleana(sup_obj, bpy.context.active_object, 'DIFFERENCE')
            furos_map[painel_topo].append(
                criar_furo_rosca_m25((px_p, cy_ctrl, z_topo_ext), 'Z', -1.0, prof=4.0)
            )

        suportes.append(sup_obj)

    return suportes


# ==============================================================================
# 3. SUPORTE DA FONTE EM 2 ABRAÇADEIRAS EM "U" PARAFUSADAS (4x M2.5 x 7 MM!)
#    - 07A_Abracadeira_Fonte_Frontal_Enrolador (com batente + rasgo U + enrolador T)
#    - 07B_Abracadeira_Fonte_Traseira (abraça perto da tomada AC p/ aguentar tira-e-bota)
# ==============================================================================
def criar_corte_u_saida_cabo_xz(x_c, y_c, prof_y, z_centro_arco, z_topo_aberto, diametro):
    """Perfil BMesh contínuo em formato de 'U' (sem auto-interseção, 100% manifold)."""
    raio = diametro / 2.0
    pts = [(x_c - raio, z_topo_aberto)]
    num_seg = 28
    for i in range(num_seg + 1):
        ang = math.pi + math.pi * (i / float(num_seg))
        pts.append((x_c + raio * math.cos(ang), z_centro_arco + raio * math.sin(ang)))
    pts.append((x_c + raio, z_topo_aberto))
    return extrudar_perfil_2d_xz("Corte_U_Cabo_Fonte", pts, y_c, prof_y)


def _criar_abracadeira_u_fonte(
    nome, y_ini, y_fim, y_parafuso, lat_dir_inf_t, furos_map,
    com_batente_frontal=False, com_enrolador=False
):
    esp_aro = 4.5
    x_dir = x_junta_dir                               # +64.0 mm (encosta na parede 06B)
    x_int = x_dir - LARGURA_FONTE_X                   # +33.4 mm
    x_ext = x_int - esp_aro                           # +28.9 mm
    x_orelha_ini = x_dir - 10.0                       # +54.0 mm (10 mm de base p/ rosca M2.5!)

    z_inf_int = z_chao_interno_fonte                  # 54.2 mm
    z_sup_int = z_chao_interno_fonte + ALTURA_FONTE_Z # 101.0 mm
    z_inf_ext = z_inf_int - esp_aro                   # 49.7 mm
    z_sup_ext = z_sup_int + esp_aro                   # 105.5 mm
    z_orelha_inf = z_inf_ext - 7.5                    # 42.2 mm -> centro parafuso = 46.2 mm
    z_orelha_sup = z_sup_ext + 7.5                    # 113.0 mm -> centro parafuso = 109.0 mm
    z_par_inf = 46.2
    z_par_sup = 109.0

    # Perfil 2D contínuo em XZ (aro em U + orelha superior + orelha inferior em peça única!)
    pts_aro_xz = [
        (x_dir,        z_orelha_inf),
        (x_dir,        z_inf_int),
        (x_int,        z_inf_int),
        (x_int,        z_sup_int),
        (x_dir,        z_sup_int),
        (x_dir,        z_orelha_sup),
        (x_orelha_ini, z_orelha_sup),
        (x_orelha_ini, z_sup_ext),
        (x_ext,        z_sup_ext),
        (x_ext,        z_inf_ext),
        (x_orelha_ini, z_inf_ext),
        (x_orelha_ini, z_orelha_inf),
    ]
    comp_y = y_fim - y_ini
    y_c = (y_ini + y_fim) / 2.0
    aro = extrudar_perfil_2d_xz(nome, pts_aro_xz, y_c, comp_y)

    # Batente frontal (5.0 mm) + rasgo em "U" p/ saída do cabo DC + enrolador "T" integrado!
    if com_batente_frontal:
        esp_bat = 5.0
        y_bat_ext = y_ini - esp_bat                   # 35.4 mm
        y_bat_c   = y_ini - (esp_bat / 2.0) + 0.5
        bpy.ops.mesh.primitive_cube_add(
            size=1, location=((x_ext + x_dir) / 2.0, y_bat_c, (z_inf_ext + z_sup_ext) / 2.0)
        )
        bat = bpy.context.active_object
        bat.scale = (x_dir - x_ext, esp_bat + 1.0, z_sup_ext - z_inf_ext)
        bpy.ops.object.transform_apply(scale=True)
        aplicar_booleana(aro, bat, 'UNION')

        corte_u = criar_corte_u_saida_cabo_xz(
            x_centro_fonte, y_bat_ext + (esp_bat / 2.0), esp_bat * 4.0,
            z_furo_cabo, z_sup_ext + 4.0, DIAM_CABO_FONTE
        )
        aplicar_booleana(aro, corte_u, 'DIFFERENCE')

        if com_enrolador:
            z_enrolador = z_inf_ext + 9.5  # Z = 59.2 mm (abaixo do vale do cabo)
            embutimento_y = 2.0
            y_c_haste = y_bat_ext - (COMP_HASTE_ENROLADOR_Y / 2.0) + (embutimento_y / 2.0)
            bpy.ops.mesh.primitive_cube_add(size=1, location=(x_centro_fonte, y_c_haste, z_enrolador))
            haste_t = bpy.context.active_object
            haste_t.scale = (LARG_HASTE_ENROLADOR_X, COMP_HASTE_ENROLADOR_Y + embutimento_y, ALT_HASTE_ENROLADOR_Z)
            bpy.ops.object.transform_apply(scale=True)
            aplicar_booleana(aro, haste_t, 'UNION')

            y_ponta_haste = y_bat_ext - COMP_HASTE_ENROLADOR_Y
            y_c_aba = y_ponta_haste - (ESP_ABA_ENROLADOR_Y / 2.0) + 0.5
            bpy.ops.mesh.primitive_cube_add(size=1, location=(x_centro_fonte, y_c_aba, z_enrolador))
            aba_t = bpy.context.active_object
            aba_t.scale = (LARG_ABA_ENROLADOR_X, ESP_ABA_ENROLADOR_Y + 1.0, ALT_ABA_ENROLADOR_Z)
            bpy.ops.object.transform_apply(scale=True)
            aplicar_booleana(aro, aba_t, 'UNION')

    # Furos de rosca M2.5 (Ø 2.2 mm) nas 2 orelhas + furos escareados correspondentes em 06B
    for z_p in [z_par_inf, z_par_sup]:
        f_rosca = criar_furo_rosca_m25((x_dir, y_parafuso, z_p), 'X', -1.0, prof=6.0)
        aplicar_booleana(aro, f_rosca, 'DIFFERENCE')
        if lat_dir_inf_t is not None and furos_map is not None:
            furos_map[lat_dir_inf_t].extend(
                criar_furo_parafuso_embutido_parede((x_dir + ESP_PAREDE, y_parafuso, z_p), 'X', -1.0)
            )

    return aro


def criar_abracadeiras_fonte_parafusadas(lat_dir_inf_t, furos_map, incluir_enrolador=True):
    """Cria as 2 abraçadeiras em U da fonte (4x M2.5 x 7 mm na parede direita 06B)."""
    y_frente_fonte = y_junta_tras - COMP_FONTE_Y  # +40.4 mm
    aro_frontal = _criar_abracadeira_u_fonte(
        "07A_Abracadeira_Fonte_Frontal_Enrolador",
        y_ini=y_frente_fonte, y_fim=y_frente_fonte + 20.0, y_parafuso=y_frente_fonte + 10.0,
        lat_dir_inf_t=lat_dir_inf_t, furos_map=furos_map,
        com_batente_frontal=True, com_enrolador=incluir_enrolador
    )
    aro_traseiro = _criar_abracadeira_u_fonte(
        "07B_Abracadeira_Fonte_Traseira",
        y_ini=y_junta_tras - 30.0, y_fim=y_junta_tras - 10.0, y_parafuso=y_junta_tras - 20.0,
        lat_dir_inf_t=lat_dir_inf_t, furos_map=furos_map,
        com_batente_frontal=False, com_enrolador=False
    )
    return [aro_frontal, aro_traseiro]


# ==============================================================================
# 3B. SUPORTE PARAFUSADO DO STEP-DOWN DC-DC (18_Suporte_StepDown_DC — 2x M2.5 x 7 MM)
# ==============================================================================
def criar_suporte_stepdown_parafusado(
    nome="18_Suporte_StepDown_DC",
    y_encosto_frente=y_junta_frente, x_centro=X_STEPDOWN, z_centro=Z_STEPDOWN,
    frontal_sup=None, furos_map=None
):
    """
    Suporte/berço aberto p/ o Step-Down DC-DC HW-035 V3.0.0 (51.0 x 20.0 x 26.2 mm),
    montado horizontalmente na face interna de 03B_Frontal_Superior (visor voltado p/ frente!)
    e fixado com 2x M2.5 x 7 mm. Aberturas amplas nas duas pontas (-X/+X) para os bornes azuis
    de parafuso IN/OUT, janela traseira de ventilação (+Y) e fenda inferior p/ os trimpots!
    """
    esp_par = 3.2
    prof_reb_frontal = 2.5                                    # Parte embutida no rebaixo de 03B
    prof_livre_y     = PROF_STEPDOWN_Y - prof_reb_frontal     # 17.9 mm atrás de y_junta_frente
    comp_ext_x       = COMP_STEPDOWN_X + 2.0 * esp_par        # 58.0 mm
    prof_ext_y       = prof_livre_y + esp_par                 # 21.1 mm
    alt_ext_z        = ALT_STEPDOWN_Z + 2.0 * esp_par         # 33.2 mm

    y_c_bloco = y_encosto_frente + (prof_ext_y / 2.0)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x_centro, y_c_bloco, z_centro))
    sup = bpy.context.active_object
    sup.name = nome
    sup.scale = (comp_ext_x, prof_ext_y, alt_ext_z)
    bpy.ops.object.transform_apply(scale=True)

    # 2 orelhas laterais (9 mm em X, 9 mm em Y contra 03B) p/ 2x M2.5 x 7 mm em X = ±33.5 mm
    larg_orelha_x = 9.0
    alt_orelha_z  = 12.0
    prof_orelha_y = 9.0
    dx_parafuso   = (comp_ext_x / 2.0) + (larg_orelha_x / 2.0)  # 33.5 mm do centro!

    for sinal_x in [-1.0, 1.0]:
        x_or = x_centro + sinal_x * (dx_parafuso - 0.5)
        bpy.ops.mesh.primitive_cube_add(
            size=1, location=(x_or, y_encosto_frente + (prof_orelha_y / 2.0), z_centro)
        )
        or_obj = bpy.context.active_object
        or_obj.scale = (larg_orelha_x + 1.0, prof_orelha_y, alt_orelha_z)
        bpy.ops.object.transform_apply(scale=True)
        aplicar_booleana(sup, or_obj, 'UNION')

    # 1. Cavidade interna do Step-Down (aberta em -Y para encostar o visor na janelinha de 03B)
    y_c_cav = y_encosto_frente + (prof_livre_y / 2.0) - 1.0
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x_centro, y_c_cav, z_centro))
    cav = bpy.context.active_object
    cav.scale = (COMP_STEPDOWN_X, prof_livre_y + 2.0, ALT_STEPDOWN_Z)
    aplicar_booleana(sup, cav, 'DIFFERENCE')

    # 2. Aberturas laterais amplas nas duas pontas (-X e +X) p/ acesso direto aos bornes azuis IN/OUT!
    bpy.ops.mesh.primitive_cube_add(
        size=1, location=(x_centro, y_encosto_frente + (prof_livre_y / 2.0) + 1.0, z_centro)
    )
    pass_fios = bpy.context.active_object
    pass_fios.scale = (comp_ext_x + 4.0, prof_livre_y - 3.5, ALT_STEPDOWN_Z - 8.0)
    aplicar_booleana(sup, pass_fios, 'DIFFERENCE')

    # 3. Janela traseira de ventilação (+Y) + fenda inferior p/ chave de fenda nos 2 trimpots de latão!
    bpy.ops.mesh.primitive_cube_add(
        size=1, location=(x_centro, y_encosto_frente + prof_ext_y, z_centro)
    )
    vent_tras = bpy.context.active_object
    vent_tras.scale = (COMP_STEPDOWN_X - 10.0, esp_par * 3.0, ALT_STEPDOWN_Z - 8.0)
    aplicar_booleana(sup, vent_tras, 'DIFFERENCE')

    bpy.ops.mesh.primitive_cube_add(
        size=1, location=(x_centro, y_encosto_frente + (prof_livre_y / 2.0) + 1.0, z_centro - (alt_ext_z / 2.0))
    )
    fenda_trim = bpy.context.active_object
    fenda_trim.scale = (COMP_STEPDOWN_X - 14.0, 9.0, esp_par * 3.0)
    aplicar_booleana(sup, fenda_trim, 'DIFFERENCE')

    # 4. Furos de rosca M2.5 (Ø 2.2 mm) nas 2 orelhas + furos escareados embutidos em 03B
    for sinal_x in [-1.0, 1.0]:
        px = x_centro + sinal_x * dx_parafuso
        f_rosca = criar_furo_rosca_m25((px, y_encosto_frente, z_centro), 'Y', +1.0, prof=6.0)
        aplicar_booleana(sup, f_rosca, 'DIFFERENCE')
        if frontal_sup is not None and furos_map is not None:
            furos_map[frontal_sup].extend(
                criar_furo_parafuso_embutido_parede((px, y_encosto_frente - ESP_PAREDE, z_centro), 'Y', +1.0)
            )

    return sup


# ==============================================================================
# 4. PRENDEDORES DE FIO DE 4.2 MM NA PAREDE LATERAL DIREITA (14A e 14B)
# ==============================================================================
def criar_prendedor_fio_42mm_modular(nome, x_face_dir, y_pos, z_pos, painel_lat_alvo=None, furos_map=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x_face_dir - 5.2, y_pos, z_pos))
    bloco = bpy.context.active_object
    bloco.name = nome
    bloco.scale = (10.4, 12.0, 10.4)
    bpy.ops.object.transform_apply(scale=True)

    # Perfil em "U" deitado (cilindro + boca superior) sem auto-interseção
    raio_f = DIAM_FIO_FONTE / 2.0
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=28, radius=raio_f, depth=16.0,
        location=(x_face_dir - 5.5, y_pos, z_pos), rotation=(math.pi / 2.0, 0, 0)
    )
    c_cil = bpy.context.active_object
    aplicar_booleana(bloco, c_cil, 'DIFFERENCE')

    bpy.ops.mesh.primitive_cube_add(size=1, location=(x_face_dir - 5.5, y_pos, z_pos + 3.5))
    boca = bpy.context.active_object
    boca.scale = (BOCA_FIO_FONTE, 16.0, 5.0)
    aplicar_booleana(bloco, boca, 'DIFFERENCE')

    if painel_lat_alvo is not None and furos_map is not None:
        pino_pr = criar_pino((x_face_dir, y_pos, z_pos), rot_x, orientar_em_y=True)
        aplicar_booleana(bloco, pino_pr, 'UNION')
        furos_map[painel_lat_alvo].append(criar_furo((x_face_dir, y_pos, z_pos), rot_x, orientar_em_y=True))
    return bloco


# ==============================================================================
# 5. STANDOFFS FÊMEA DA PLACA-MÃE FUNDIDOS MONOLITICAMENTE EM 05A..05D (P1, P2, P5, P6)
#    - Crescem retos p/ +X a partir da face interna plana (ZERO suportes, ZERO encaixe solto!)
#    - Base com reforço cônico suave (Ø 6.8 -> 5.5 mm em 1.0 mm) p/ máxima resistência no PETG
#    - Rosca Ø 2.0 mm em P1/P2 (M2 x 4 mm) e Ø 2.2 mm em P5/P6 (M2.5 x 5 mm)
# ==============================================================================
def criar_standoffs_placa_mae(lat_esq_inf_f, lat_esq_inf_t, lat_esq_sup_f, lat_esq_sup_t, pinos_map, furos_map):
    for codigo_p, (yp, zp) in COORDENADAS_PARAFUSOS_PLACA.items():
        tem_colarinho = codigo_p in STANDOFFS_COM_COLARINHO
        if yp < Y_CORTE_UNICO:
            painel_alvo = lat_esq_inf_f if zp < z_corte_horiz else lat_esq_sup_f
        else:
            painel_alvo = lat_esq_inf_t if zp < z_corte_horiz else lat_esq_sup_t

        # Corpo sólido em peça única (entra 1.0 mm na parede 05A..D + reforço cônico + corpo 4.5 mm + colarinho opcional)
        r_base = DIAM_BASE_STANDOFF / 2.0
        r_raiz = r_base + 0.65  # Ø 6.8 mm na raiz contra a parede (reforço anti-cisalhamento)
        r_topo = DIAM_TOPO_STANDOFF / 2.0
        perfil_x_r = [
            (x_junta_esq - 1.0, r_raiz),
            (x_junta_esq,       r_raiz),
            (x_junta_esq + 1.0, r_base),
            (X_FACE_PCB,        r_base),
        ]
        if tem_colarinho:
            perfil_x_r.extend([
                (X_FACE_PCB,                     r_topo),
                (X_FACE_PCB + ALT_TOPO_STANDOFF, r_topo),
            ])

        bm = bmesh.new()
        segs = 32
        aneis = []
        for x_val, r_val in perfil_x_r:
            anel = []
            for i in range(segs):
                ang = 2.0 * math.pi * i / segs
                pz_v = zp + r_val * math.sin(ang)
                # Garante que P7 (perto da junta Z=122.0) nunca invada 05B abaixo de Z=122.05!
                if zp >= z_corte_horiz and pz_v < z_corte_horiz + 0.05:
                    pz_v = z_corte_horiz + 0.05
                anel.append(bm.verts.new((x_val, yp + r_val * math.cos(ang), pz_v)))
            aneis.append(anel)
        for j in range(len(aneis) - 1):
            a0, a1 = aneis[j], aneis[j + 1]
            for i in range(segs):
                ni = (i + 1) % segs
                bm.faces.new((a0[i], a0[ni], a1[ni], a1[i]))
        bm.faces.new(list(reversed(aneis[0])))
        bm.faces.new(aneis[-1])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        mesh_st = bpy.data.meshes.new(f"Standoff_Monolitico_{codigo_p}_Mesh")
        bm.to_mesh(mesh_st)
        bm.free()
        st_obj = bpy.data.objects.new(f"Standoff_Monolitico_{codigo_p}", mesh_st)
        bpy.context.collection.objects.link(st_obj)
        pinos_map[painel_alvo].append(st_obj)

        # Furo de rosca direta em PETG (entra 1.0 mm na parede de 6.0 mm -> 5.0 mm intactos por fora!)
        alt_topo_real = ALT_TOPO_STANDOFF if tem_colarinho else 0.0
        prof_rosca = ALT_BASE_STANDOFF + alt_topo_real + 1.0
        usa_m25 = tem_colarinho or (codigo_p == "P7")
        diam_rosca_st = DIAM_ROSCA_M25 if usa_m25 else DIAM_FURO_PARAFUSO  # M2.5 em P5/P6/P7, M2.0 em P1/P2!
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=28, radius=diam_rosca_st / 2.0, depth=prof_rosca + 1.0,
            location=(X_FACE_PCB + alt_topo_real - (prof_rosca / 2.0) + 0.5, yp, zp),
            rotation=(0.0, math.pi / 2.0, 0.0)
        )
        furos_map[painel_alvo].append(bpy.context.active_object)

    return []


# ==============================================================================
# 6. NOVO SUPORTE DE CHÃO DO DC JACK + PLUGUE EM "L" (90°) DA FONTE (LADO DIREITO +X, ROTACIONADO 180°)
# ==============================================================================
def criar_suporte_chao_dc_jack_33mm(
    nome, x_encosto_dir, y_centro, z_chao_base, painel_chao_alvo=None, furos_map=None
):
    """
    Suporte fixado no chão (01A_Base_Frontal) entre o painel frontal (-146.0 mm) e a
    ventoinha frontal inferior (-123.4 mm), encostado na parede direita (X = +64.0 mm,
    do mesmo lado dos prendedores de cabo e da fonte) e rotacionado em 180°:
    - Traseira do cotovelo 90° apoiada junto à parede direita (+X) aliviando tensão mecânica.
    - Pino da fonte apontando para -X (esquerda) encaixado no DC Jack do notebook.
    - Saída lateral livre em Y (+Y e -Y) alinhada aos prendedores na parede direita.
    - Saída livre em -X para o cabo do DC Jack seguir direto pelo chão até a placa-mãe.
    """
    esp_batente_dir = 2.2
    esp_chao_berco  = 2.2

    x_fim_bloco = x_encosto_dir                                    # +64.0 mm (encostado na parede direita)
    x_ini_plug = x_encosto_dir - esp_batente_dir                   # +61.8 mm
    x_jun_plug_jack = x_ini_plug - COMP_CORPO_L_ABAIXO_Z           # +41.4 mm
    x_fim_jack = x_jun_plug_jack - COMP_CORRIGIDO_JACK_Z           # +28.0 mm
    x_ini_bloco = x_fim_jack                                       # +28.0 mm (saída 100% aberta em -X p/ os fios!)

    comp_total_x = x_fim_bloco - x_ini_bloco                       # 36.0 mm
    x_c_total = (x_ini_bloco + x_fim_bloco) / 2.0

    larg_bloco_y = LARG_CORRIGIDA_JACK_X + 6.0                     # 17.4 mm (cabe nos 22.6 mm entre fan e frente)
    alt_bloco_z  = esp_chao_berco + max(DIAM_PLUG_L_FONTE, PROF_DC_JACK_Y) + 1.8  # 15.5 mm
    z_c_bloco    = z_chao_base + (alt_bloco_z / 2.0)

    # Bloco monolítico base
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x_c_total, y_centro, z_c_bloco))
    bloco = bpy.context.active_object
    bloco.name = nome
    bloco.scale = (comp_total_x, larg_bloco_y, alt_bloco_z)
    bpy.ops.object.transform_apply(scale=True)

    z_eixo_plug = z_chao_base + esp_chao_berco + (DIAM_PLUG_L_FONTE / 2.0)
    z_base_jack = z_eixo_plug - (PROF_DC_JACK_Y / 2.0)

    # 1. Berço do DC Jack do notebook (13.4 mm em X por 11.4 mm em Y, 100% aberto em +Z e na saída -X dos fios!)
    alt_corte_jack_z = alt_bloco_z + 4.0
    z_corte_jack_c   = z_base_jack + (alt_corte_jack_z / 2.0)
    sobre_saida_x    = 3.0  # Estende além de x_fim_jack em -X removendo qualquer quina a 90° nos fios!
    x_c_jack = ((x_fim_jack - sobre_saida_x) + x_jun_plug_jack) / 2.0

    bpy.ops.mesh.primitive_cube_add(size=1, location=(x_c_jack, y_centro, z_corte_jack_c))
    c_jack = bpy.context.active_object
    c_jack.scale = (COMP_CORRIGIDO_JACK_Z + sobre_saida_x, LARG_CORRIGIDA_JACK_X, alt_corte_jack_z)
    aplicar_booleana(bloco, c_jack, 'DIFFERENCE')

    # 2. Rasgo das abinhas laterais de travamento do DC Jack (a 4.0 mm da face esquerda -X do jack)
    x_abinha = x_fim_jack + 4.0 + (ALT_ABINHA_DC_Z / 2.0)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x_abinha, y_centro, z_corte_jack_c))
    c_abinhas = bpy.context.active_object
    c_abinhas.scale = (ALT_ABINHA_DC_Z, LARG_CORRIGIDA_JACK_X + 8.0, alt_corte_jack_z)
    aplicar_booleana(bloco, c_abinhas, 'DIFFERENCE')

    # 3. Berço cilíndrico + abertura superior para o corpo de 20.4 mm do Plugue L (Ø 11.5 mm)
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
    c_topo_plug = bpy.context.active_object
    c_topo_plug.scale = (COMP_CORPO_L_ABAIXO_Z + 0.8, DIAM_PLUG_L_FONTE - 0.6, alt_bloco_z)
    aplicar_booleana(bloco, c_topo_plug, 'DIFFERENCE')

    # 4. Canal lateral de 90° no cotovelo (próximo a +X) para o cabo da fonte sair livremente em Y
    x_eixo_cotovelo = x_ini_plug - (DIAM_PLUG_L_FONTE / 2.0)
    diam_saida_cabo_l = DIAM_PLUG_L_FONTE - 1.0  # 10.5 mm
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=32, radius=diam_saida_cabo_l / 2.0, depth=larg_bloco_y + 8.0,
        location=(x_eixo_cotovelo, y_centro, z_eixo_plug),
        rotation=(math.pi / 2.0, 0.0, 0.0)
    )
    aplicar_booleana(bloco, bpy.context.active_object, 'DIFFERENCE')

    bpy.ops.mesh.primitive_cube_add(
        size=1, location=(x_eixo_cotovelo, y_centro, z_eixo_plug + (alt_bloco_z / 2.0))
    )
    c_topo_cotovelo = bpy.context.active_object
    c_topo_cotovelo.scale = (diam_saida_cabo_l, larg_bloco_y + 8.0, alt_bloco_z)
    aplicar_booleana(bloco, c_topo_cotovelo, 'DIFFERENCE')

    # 5. Pinos de fixação no chão (01A_Base_Frontal)
    if painel_chao_alvo is not None and furos_map is not None:
        pinos_chao = []
        for px_pino in [x_encosto_dir - 10.0, x_ini_bloco + 7.5]:
            pinos_chao.append(criar_pino((px_pino, y_centro, z_chao_base), rot_z, orientar_em_y=False))
            furos_map[painel_chao_alvo].append(
                criar_furo((px_pino, y_centro, z_chao_base), rot_z, orientar_em_y=False)
            )
        aplicar_booleana(bloco, unir_objetos(pinos_chao), 'UNION')

    return bloco


# ==============================================================================
# 7. GERAÇÃO DAS 16 TRAVAS BORBOLETA SEPARADAS (DEITADAS NO PLANO XY EM Z = 0)
# ==============================================================================
def criar_todas_travas_borboleta_separadas():
    """
    Gera as 16 travas borboleta macho como objetos independentes deitados no plano XY
    (camadas longitudinais à tração), posicionadas ao lado do gabinete.
    """
    travas = []
    x_base_grid = 110.0
    y_base_grid = -45.0
    passo_x = 22.0
    passo_y = 30.0

    for idx in range(16):
        col = idx % 4
        lin = idx // 4
        px = x_base_grid + col * passo_x
        py = y_base_grid + lin * passo_y
        letra = chr(ord('A') + idx)
        nome = f"17{letra}_Trava_Borboleta_{idx + 1:02d}"
        t_obj = criar_peca_borboleta_plana(nome, px, py, z_base=0.0)
        travas.append(t_obj)
    return travas
