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
    DIAM_FIO_FONTE, BOCA_FIO_FONTE,
    LARG_CORRIGIDA_JACK_X, COMP_CORRIGIDO_JACK_Z, COMP_CORPO_L_ABAIXO_Z,
    PROF_DC_JACK_Y, ALT_ABINHA_DC_Z, DIAM_PLUG_L_FONTE,
    DIAM_BASE_STANDOFF, ALT_BASE_STANDOFF, DIAM_TOPO_STANDOFF,
    ALT_TOPO_STANDOFF, DIAM_FURO_PARAFUSO, X_FACE_PCB,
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
    unir_objetos, extrudar_perfil_2d_xz, aplicar_booleana,
    criar_pino, criar_furo, criar_peca_borboleta_plana,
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
# 2. MOLDURAS E PLATAFORMAS MODULARES DAS 4 VENTOINHAS DE 120 MM (09A a 09D)
# ==============================================================================
def criar_suportes_fans_e_exaustor(
    base_frontal, base_traseira, topo_frontal, topo_traseiro,
    lat_esq_sup_f, lat_dir_sup_f, lat_esq_sup_t, lat_dir_sup_t, furos_map
):
    suportes_fan = []
    alt_colar_base = 7.0
    z_colar_base = z_junta_base + (alt_colar_base / 2.0)
    larg_ext_mold_x = VAO_ENCAIXE_FAN + (2.0 * ESP_PAREDE_MOLDURA_FAN)
    comp_ext_mold_y = VAO_ENCAIXE_FAN + (2.0 * 1.2)
    x_parede_mold = (VAO_ENCAIXE_FAN / 2.0) + (ESP_PAREDE_MOLDURA_FAN / 2.0)

    for nome_ef, painel_b, cy_fan, lista_y_pinos in [
        ("09A_Encaixe_Modular_Fan_Base_Frontal",  base_frontal,  CENTROS_Y_FANS[0], Y_PINOS_ALINHADOS_FRENTE),
        ("09B_Encaixe_Modular_Fan_Base_Traseira", base_traseira, CENTROS_Y_FANS[1], Y_PINOS_ALINHADOS_TRAS),
    ]:
        cortar_mesh_quadrado_total_fan(painel_b, X_CENTRO_FANS, cy_fan, z_base_c, tem_radiador_esq=False)

        bpy.ops.mesh.primitive_cube_add(size=1, location=(X_CENTRO_FANS, cy_fan, z_colar_base))
        mold_b = bpy.context.active_object
        mold_b.name = nome_ef
        mold_b.scale = (larg_ext_mold_x, comp_ext_mold_y, alt_colar_base)
        bpy.ops.object.transform_apply(scale=True)

        bpy.ops.mesh.primitive_cube_add(size=1, location=(X_CENTRO_FANS, cy_fan, z_colar_base))
        vao_b = bpy.context.active_object
        vao_b.scale = (VAO_ENCAIXE_FAN, VAO_ENCAIXE_FAN, alt_colar_base + 4.0)
        aplicar_booleana(mold_b, vao_b, 'DIFFERENCE')

        pinos_mold = []
        for sx in [-1.0, 1.0]:
            px_p = X_CENTRO_FANS + sx * x_parede_mold
            for py_p in lista_y_pinos:
                pinos_mold.append(criar_pino((px_p, py_p, z_junta_base), rot_z, orientar_em_y=True))
                furos_map[painel_b].append(criar_furo((px_p, py_p, z_junta_base), rot_z, orientar_em_y=True))

        aplicar_booleana(mold_b, unir_objetos(pinos_mold), 'UNION')
        suportes_fan.append(mold_b)

    vao_z_fan = ESP_FAN_120 + 0.6
    alt_total_trilho = vao_z_fan + ESP_PAREDE_MOLDURA_FAN

    for nome_tf, painel_t, lat_esq_sup, lat_dir_sup, cy_fan, dir_batente, lista_y_pinos in [
        ("09C_Plataforma_Modular_Fan_Topo_Frontal",  topo_frontal,  lat_esq_sup_f, lat_dir_sup_f, CENTROS_Y_FANS[0], +1.0, Y_PINOS_ALINHADOS_FRENTE),
        ("09D_Plataforma_Modular_Fan_Topo_Traseira", topo_traseiro, lat_esq_sup_t, lat_dir_sup_t, CENTROS_Y_FANS[1], -1.0, Y_PINOS_ALINHADOS_TRAS),
    ]:
        cortar_mesh_quadrado_total_fan(
            painel_t, X_CENTRO_FANS, cy_fan, z_topo_c, tem_radiador_esq=(painel_t == topo_frontal)
        )

        comp_t = VAO_ENCAIXE_FAN + 1.2
        pecas_t = []
        for sinal_x in [-1.0, 1.0]:
            x_par = X_CENTRO_FANS + sinal_x * x_parede_mold
            z_par = z_junta_topo - (alt_total_trilho / 2.0)
            bpy.ops.mesh.primitive_cube_add(size=1, location=(x_par, cy_fan, z_par))
            pv = bpy.context.active_object
            pv.scale = (ESP_PAREDE_MOLDURA_FAN, comp_t, alt_total_trilho)
            pecas_t.append(pv)

            x_aba = X_CENTRO_FANS + sinal_x * ((VAO_ENCAIXE_FAN / 2.0) - (ABA_APOIO_FAN / 2.0) + (ESP_PAREDE_MOLDURA_FAN / 2.0))
            z_aba = z_junta_topo - vao_z_fan - (ESP_PAREDE_MOLDURA_FAN / 2.0)
            bpy.ops.mesh.primitive_cube_add(size=1, location=(x_aba, cy_fan, z_aba))
            pa = bpy.context.active_object
            pa.scale = (ABA_APOIO_FAN + ESP_PAREDE_MOLDURA_FAN, comp_t, ESP_PAREDE_MOLDURA_FAN)
            pecas_t.append(pa)

            z_aba_sup = z_junta_topo - 1.5
            bpy.ops.mesh.primitive_cube_add(size=1, location=(x_aba, cy_fan, z_aba_sup))
            ps = bpy.context.active_object
            ps.scale = (ABA_APOIO_FAN + ESP_PAREDE_MOLDURA_FAN, comp_t, 3.0)
            pecas_t.append(ps)

            x_junta_lat = x_junta_esq if sinal_x < 0 else x_junta_dir
            lat_alvo = lat_esq_sup if sinal_x < 0 else lat_dir_sup
            for py_p in lista_y_pinos:
                pecas_t.append(criar_pino((x_aba, py_p, z_junta_topo), rot_z, orientar_em_y=True))
                furos_map[painel_t].append(criar_furo((x_aba, py_p, z_junta_topo), rot_z, orientar_em_y=True))

                pecas_t.append(criar_pino((x_junta_lat, py_p, z_par), rot_x, orientar_em_y=True))
                furos_map[lat_alvo].append(criar_furo((x_junta_lat, py_p, z_par), rot_x, orientar_em_y=True))

        y_bat = cy_fan + dir_batente * (comp_t / 2.0)
        bpy.ops.mesh.primitive_cube_add(
            size=1, location=(X_CENTRO_FANS, y_bat, z_junta_topo - (alt_total_trilho / 2.0))
        )
        bat = bpy.context.active_object
        bat.scale = (larg_ext_mold_x, 1.4, alt_total_trilho)
        pecas_t.append(bat)

        trilho_mod = unir_objetos(pecas_t)
        trilho_mod.name = nome_tf
        suportes_fan.append(trilho_mod)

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

    return suportes_fan


# ==============================================================================
# 3. SUPORTE DA FONTE INTEGRADO À PAREDE (COM ENROLADOR "T" E TÚNEL 100% LIMPO)
# ==============================================================================
def criar_corte_u_saida_cabo_xz(x_c, y_c, prof_y, z_centro_arco, z_topo_aberto, diametro):
    """
    Gera um único sólido BMesh contínuo em formato de 'U' (sem auto-interseção
    entre cilindro e cubo), garantindo booleana 100% manifold e sem parede fantasma.
    """
    raio = diametro / 2.0
    pts = [(x_c - raio, z_topo_aberto)]
    num_seg = 28
    for i in range(num_seg + 1):
        ang = math.pi + math.pi * (i / float(num_seg))
        pts.append((x_c + raio * math.cos(ang), z_centro_arco + raio * math.sin(ang)))
    pts.append((x_c + raio, z_topo_aberto))
    return extrudar_perfil_2d_xz("Corte_U_Cabo_Fonte", pts, y_c, prof_y)


def criar_suporte_fonte_integrado(lat_dir_inf_t, traseiro_inf, furos_map, incluir_enrolador=True):
    bpy.ops.mesh.primitive_cube_add(
        size=1, location=(x_c_bloco_suporte, y_centro_suporte, z_centro_bloco_suporte)
    )
    suporte_fonte = bpy.context.active_object
    suporte_fonte.name = "07_Suporte_Fonte_Integrado_Parede"
    suporte_fonte.scale = (larg_suporte_sem_parede_dir, comp_ext_suporte, alt_ext_suporte)
    bpy.ops.object.transform_apply(scale=True)

    # 1. Corte sequencial limpo do vão principal da fonte (sem faces coplanares)
    bpy.ops.mesh.primitive_cube_add(
        size=1, location=(x_centro_fonte + 2.0, y_junta_tras - (COMP_FONTE_Y / 2.0) + 1.0, z_centro_fonte + 2.0)
    )
    vao_fonte = bpy.context.active_object
    vao_fonte.scale = (LARGURA_FONTE_X + 4.0, COMP_FONTE_Y + 2.0, ALTURA_FONTE_Z + 4.0)
    aplicar_booleana(suporte_fonte, vao_fonte, 'DIFFERENCE')

    # 2. Corte do rasgo em "U" na parede frontal usando perfil BMesh único (zero parede fantasma)
    z_topo_rasgo = z_base_ext_suporte + alt_ext_suporte + 4.0
    corte_u = criar_corte_u_saida_cabo_xz(
        x_centro_fonte, y_parede_frente_suporte, ESP_PAREDE_FONTE * 4.0,
        z_furo_cabo, z_topo_rasgo, DIAM_CABO_FONTE
    )
    aplicar_booleana(suporte_fonte, corte_u, 'DIFFERENCE')

    # 3. Mesh quadrado no chão do suporte da fonte
    cortar_mesh_quadrado_parede(
        suporte_fonte, 'XY',
        x_junta_dir - LARGURA_FONTE_X + 4.0, x_junta_dir - 4.0,
        y_parede_frente_suporte + 8.0, y_junta_tras - 8.0,
        z_base_ext_suporte + (ESP_PAREDE_FONTE / 2.0), ESP_PAREDE_FONTE * 3.0
    )

    # 4. Enrolador em formato "T" integrado diretamente na face frontal externa do suporte da fonte
    #    (logo abaixo do fundo do vale do rasgo em "U" em Z = 69.66 mm)
    if incluir_enrolador:
        z_enrolador = z_base_ext_suporte + 9.5  # Z = 59.5 mm (entre a base 50.0 e o vale 69.66)
        embutimento_y = 2.0
        comp_total_haste_y = COMP_HASTE_ENROLADOR_Y + embutimento_y
        y_c_haste = y_face_ext_frente_fonte - (COMP_HASTE_ENROLADOR_Y / 2.0) + (embutimento_y / 2.0)

        bpy.ops.mesh.primitive_cube_add(size=1, location=(x_centro_fonte, y_c_haste, z_enrolador))
        haste_t = bpy.context.active_object
        haste_t.scale = (LARG_HASTE_ENROLADOR_X, comp_total_haste_y, ALT_HASTE_ENROLADOR_Z)
        bpy.ops.object.transform_apply(scale=True)
        aplicar_booleana(suporte_fonte, haste_t, 'UNION')

        y_ponta_haste = y_face_ext_frente_fonte - COMP_HASTE_ENROLADOR_Y
        y_c_aba = y_ponta_haste - (ESP_ABA_ENROLADOR_Y / 2.0) + 0.5
        bpy.ops.mesh.primitive_cube_add(size=1, location=(x_centro_fonte, y_c_aba, z_enrolador))
        aba_t = bpy.context.active_object
        aba_t.scale = (LARG_ABA_ENROLADOR_X, ESP_ABA_ENROLADOR_Y + 1.0, ALT_ABA_ENROLADOR_Z)
        bpy.ops.object.transform_apply(scale=True)
        aplicar_booleana(suporte_fonte, aba_t, 'UNION')

    # 5. Pinos de fixação reforçada do suporte da fonte (2 no chão + 2 na frente + 1 traseiro)
    pinos_fonte = []
    z_chao_c = z_base_ext_suporte + (ESP_PAREDE_FONTE / 2.0)

    for py_chao in [y_centro_suporte - 28.0, y_centro_suporte + 28.0]:
        pinos_fonte.append(criar_pino((x_junta_dir, py_chao, z_chao_c), rot_x, orientar_em_y=True))
        furos_map[lat_dir_inf_t].append(criar_furo((x_junta_dir, py_chao, z_chao_c), rot_x, orientar_em_y=True))

    for pz_frente in [z_chao_interno_fonte + 12.0, z_chao_interno_fonte + 34.0]:
        pinos_fonte.append(criar_pino((x_junta_dir, y_parede_frente_suporte, pz_frente), rot_x, orientar_em_y=False))
        furos_map[lat_dir_inf_t].append(
            criar_furo((x_junta_dir, y_parede_frente_suporte, pz_frente), rot_x, orientar_em_y=False)
        )

    pinos_fonte.append(criar_pino((x_parede_esq_fonte, y_junta_tras, z_centro_bloco_suporte), rot_y, orientar_em_y=True))
    furos_map[traseiro_inf].append(
        criar_furo((x_parede_esq_fonte, y_junta_tras, z_centro_bloco_suporte), rot_y, orientar_em_y=True)
    )

    aplicar_booleana(suporte_fonte, unir_objetos(pinos_fonte), 'UNION')
    return suporte_fonte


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
# 5. STANDOFFS FÊMEA DA PLACA-MÃE (4 PONTOS CALIBRADOS: P1, P2, P5, P6)
# ==============================================================================
def criar_standoffs_placa_mae(lat_esq_inf_f, lat_esq_inf_t, lat_esq_sup_f, lat_esq_sup_t, furos_map):
    standoffs = []
    for codigo_p, (yp, zp) in COORDENADAS_PARAFUSOS_PLACA.items():
        nome = f"12_{codigo_p}_Suporte_Parafuso_Placa"
        tem_colarinho = codigo_p in STANDOFFS_COM_COLARINHO
        x_c_base = x_junta_esq + (ALT_BASE_STANDOFF / 2.0)

        partes = []
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=32, radius=DIAM_BASE_STANDOFF / 2.0, depth=ALT_BASE_STANDOFF,
            location=(x_c_base, yp, zp), rotation=(0.0, math.pi / 2.0, 0.0)
        )
        partes.append(bpy.context.active_object)

        if tem_colarinho:
            x_c_topo = X_FACE_PCB + (ALT_TOPO_STANDOFF / 2.0)
            bpy.ops.mesh.primitive_cylinder_add(
                vertices=32, radius=DIAM_TOPO_STANDOFF / 2.0, depth=ALT_TOPO_STANDOFF,
                location=(x_c_topo, yp, zp), rotation=(0.0, math.pi / 2.0, 0.0)
            )
            partes.append(bpy.context.active_object)

        partes.append(criar_pino((x_junta_esq, yp, zp), rot_x, orientar_em_y=False, larg_custom=3.8))

        st_obj = unir_objetos(partes)
        st_obj.name = nome

        alt_topo_real = ALT_TOPO_STANDOFF if tem_colarinho else 0.0
        prof_rosca = ALT_BASE_STANDOFF + alt_topo_real - 0.8
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=28, radius=DIAM_FURO_PARAFUSO / 2.0, depth=prof_rosca + 1.0,
            location=(X_FACE_PCB + alt_topo_real - (prof_rosca / 2.0) + 0.5, yp, zp),
            rotation=(0.0, math.pi / 2.0, 0.0)
        )
        furo_rosca = bpy.context.active_object
        aplicar_booleana(st_obj, furo_rosca, 'DIFFERENCE')

        if yp < Y_CORTE_UNICO:
            painel_alvo = lat_esq_inf_f if zp < z_corte_horiz else lat_esq_sup_f
        else:
            painel_alvo = lat_esq_inf_t if zp < z_corte_horiz else lat_esq_sup_t
        furos_map[painel_alvo].append(
            criar_furo((x_junta_esq, yp, zp), rot_x, orientar_em_y=False, larg_custom=3.8)
        )
        standoffs.append(st_obj)
    return standoffs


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
