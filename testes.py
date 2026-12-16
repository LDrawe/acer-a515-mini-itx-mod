# ==============================================================================
# PEÇAS DE TESTE ECONÔMICAS (FINAS P/ ECONOMIZAR FILAMENTO, EM Z = 0 A +250 MM DO GABINETE)
# Mantém 100% dos relevos, folgas e encaixes reais das placas/componentes!
# - TESTE_01_Aro_Fonte_Fino (fatia fina de 6 mm do novo aro em U da fonte — 30.6 x 46.8 mm)
# - TESTE_02_Regua_Portas_Placa_Mae (GERADA PELA MESMA FUNÇÃO DO ESPELHO 11 -> 100% idêntica!)
# - TESTE_03A_Regua_Topo_USB_P2_LEDs (régua estreita c/ ilha P2 +1.2 mm, LEDs 4 mm c/ folga, FPC, Power 16 mm)
# - TESTE_03B_Trava_Formato_L_Placa_USB_P2 (versão fina 10 mm c/ arredondamento interno R=6 mm!)
# - TESTE_05_Prendedor_Fio_42mm (fatia fina de 6 mm)
# - TESTE_06A..06D (blocos compactos de espiga e trava borboleta)
# - TESTE_07_Grafo_4_Parafusos (CAMINHO MÍNIMO ultra-fino: hastes de 1.2 x 1.2 mm ligando P6-P5-P2-P1-P7!)
# - TESTE_08_Aro_StepDown_Fino (fatia fina de 8 mm p/ testar encaixe do Step-Down 51.6 x 26.8 mm)
# - TESTE_09_Gabarito_Placa_IO_Integrado (UNIFICAÇÃO rígida em L do grafo dos 5 parafusos + espelho I/O 11!)
# (TESTE_04 DC Jack removido — já validado fisicamente!)
# ==============================================================================
import bpy
import bmesh
import math
from config import (
    LARGURA_FONTE_X, ALTURA_FONTE_Z,
    COMP_STEPDOWN_Y, ALT_STEPDOWN_Z,
    DIAM_BASE_STANDOFF, ALT_BASE_STANDOFF, DIAM_TOPO_STANDOFF,
    ALT_TOPO_STANDOFF, DIAM_FURO_PARAFUSO, DIAM_ROSCA_M25,
    COORDENADAS_PARAFUSOS_PLACA, STANDOFFS_COM_COLARINHO,
    y_p6, z_base_pcb_real, y_junta_tras, y_ext_tras, X_JUNTA_ESQ_INTERNA,
    X_INI_MOD_TOPO, X_FIM_MOD_TOPO,
    X_INI_ESPELHO_TRAS, X_FIM_ESPELHO_TRAS, Z_INI_ESPELHO_TRAS, Z_FIM_ESPELHO_TRAS,
    X_BOTAO_POWER, x_junta_dir, ESP_PILAR_DIR_USB,
    DIAM_FIO_FONTE, BOCA_FIO_FONTE,
    rot_z, X_GRADE_TESTES_COL1, X_GRADE_TESTES_GRAFO,
)
from utils import (
    unir_objetos, aplicar_booleana, criar_pino, criar_furo,
    criar_cavidade_borboleta, criar_peca_borboleta_plana,
)
from io_modular import (
    cortar_usb2_p2_caderno_exato,
    criar_trava_usb_p2_medidas_caderno,
    construir_espelho_traseiro_io,
)


def criar_pecas_de_teste():
    pecas_teste = []
    x_col = X_GRADE_TESTES_COL1  # +320.0 mm (+250 mm além da borda externa do gabinete)

    # --------------------------------------------------------------------------
    # PEÇA DE TESTE 01: ARO FINO (6 MM) DO NOVO MODELO DE ABRAÇADEIRA DA FONTE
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
    # PEÇA DE TESTE 02: RÉGUA DAS 5 PORTAS DA PLACA-MÃE (100% IDÊNTICA AO MÓDULO 11!)
    # Gerada pela mesma função construir_espelho_traseiro_io (sem linguetas) e deitada em Z = 0
    # com rotação rígida (det = +1) -> face externa em Z=0, relevos e casinha RJ45 p/ +Z!
    # --------------------------------------------------------------------------
    y_t02 = 62.0
    teste_02_portas = construir_espelho_traseiro_io(
        "TESTE_02_Regua_Portas_Placa_Mae", incluir_linguetas=False
    )
    x_c_esp = (X_INI_ESPELHO_TRAS + X_FIM_ESPELHO_TRAS) / 2.0
    z_c_esp = (Z_INI_ESPELHO_TRAS + Z_FIM_ESPELHO_TRAS) / 2.0

    bm_t02 = bmesh.new()
    bm_t02.from_mesh(teste_02_portas.data)
    for v in bm_t02.verts:
        ox, oy, oz = v.co.x, v.co.y, v.co.z
        v.co = (
            x_col + (z_c_esp - oz),
            y_t02 + (ox - x_c_esp),
            y_ext_tras - oy,
        )
    bm_t02.normal_update()
    bm_t02.to_mesh(teste_02_portas.data)
    bm_t02.free()
    teste_02_portas.location = (0.0, 0.0, 0.0)
    pecas_teste.append(teste_02_portas)

    # --------------------------------------------------------------------------
    # PEÇAS DE TESTE 03A E 03B: RÉGUA TOPO ESTREITA + TRAVA EM "L" FINA (C/ FILLET R=6 MM)
    # --------------------------------------------------------------------------
    larg_t03_x = 132.0
    comp_t03_y = 18.5  # Estreita mantendo borda ao redor do furo de 16 mm do botão Power
    esp_t03_z  = 6.0   # Mantém exatamente todos os relevos (4.3 mm ilha P2, 4.2 mm LED, 1+1.5+4.0 P2)
    y_t03a = 20.0
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x_col, y_t03a, esp_t03_z / 2.0))
    teste_03a_regua = bpy.context.active_object
    teste_03a_regua.name = "TESTE_03A_Regua_Topo_USB_P2_LEDs"
    teste_03a_regua.scale = (larg_t03_x, comp_t03_y, esp_t03_z)
    bpy.ops.object.transform_apply(scale=True)

    # Constrói TESTE_03A na EXATA orientação de 10_Modulo_Slide_Topo_IO_Botoes (z_ext=+6, z_int=0)
    # e gira 180° em X ao final -> preserva 100% a quiralidade (NÃO espelha em Y!) e assenta plano em Z=0!
    dx_t03 = x_col - ((X_INI_MOD_TOPO + X_FIM_MOD_TOPO) / 2.0)
    x_ini_t03, x_deg_t03, x_fim_t03, y_io_t03, y_pcb_t03 = cortar_usb2_p2_caderno_exato(
        teste_03a_regua, (x_junta_dir - ESP_PILAR_DIR_USB) + dx_t03, y_t03a,
        z_face_ext_topo=esp_t03_z, z_face_int_baixo=0.0,
        incluir_botao=True, x_bot=X_BOTAO_POWER + dx_t03, pino_dir_na_parede=True
    )
    bm_t03a = bmesh.new()
    bm_t03a.from_mesh(teste_03a_regua.data)
    for v in bm_t03a.verts:
        # Rotação rígida 180° em torno da linha (Y = y_t03a, Z = esp_t03_z / 2) -> mantém X idêntico e vira face ext p/ Z=0!
        v.co.y = 2.0 * y_t03a - v.co.y
        v.co.z = esp_t03_z - v.co.z
    bmesh.ops.recalc_face_normals(bm_t03a, faces=bm_t03a.faces[:])
    bm_t03a.to_mesh(teste_03a_regua.data)
    bm_t03a.free()
    pecas_teste.append(teste_03a_regua)

    # Constrói TESTE_03B na EXATA orientação de 16_Trava_Formato_L_Placa_USB_P2 (dir_altura_z=-1.0)
    # e gira 180° em X -> preserva 100% a quiralidade (alinha 100% com TESTE_03A e com a peça 10 real!)
    y_t03b = -16.0
    teste_03b_trava = criar_trava_usb_p2_medidas_caderno(
        "TESTE_03B_Trava_Formato_L_Placa_USB_P2",
        x_ini_t03, x_deg_t03, x_fim_t03, y_t03b, y_t03b + (y_pcb_t03 - y_io_t03),
        0.0, -1.0, pino_dir_na_parede=True,
        larg_y_custom=10.6, esp_ponte_custom=2.8
    )
    bm_t03b = bmesh.new()
    bm_t03b.from_mesh(teste_03b_trava.data)
    for v in bm_t03b.verts:
        v.co.y = 2.0 * y_t03b - v.co.y
        v.co.z = -v.co.z
    bmesh.ops.recalc_face_normals(bm_t03b, faces=bm_t03b.faces[:])
    bm_t03b.to_mesh(teste_03b_trava.data)
    bm_t03b.free()
    pecas_teste.append(teste_03b_trava)

    # --------------------------------------------------------------------------
    # PEÇAS DE TESTE 05 E 06: PRENDEDOR FINO (6 MM), ESPIGAS E BORBOLETA COMPACTOS
    # --------------------------------------------------------------------------
    y_fila_con = -56.0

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
    t06c.scale = (14.5, 17.0, 4.4)
    bpy.ops.object.transform_apply(scale=True)
    cav_teste = criar_cavidade_borboleta((x_col + 24.0, y_fila_con, 4.4), 'XY', 'Y', -1.0)
    aplicar_booleana(t06c, cav_teste, 'DIFFERENCE')
    pecas_teste.append(t06c)

    t06d = criar_peca_borboleta_plana(
        "TESTE_06D_Trava_Borboleta_PressFit", x_col + 46.0, y_fila_con, z_base=0.0
    )
    pecas_teste.append(t06d)

    # --------------------------------------------------------------------------
    # PEÇA DE TESTE 08: ARO FINO (8 MM) DO STEP-DOWN (TESTA ENCAIXE 51.6 x 26.8 mm)
    # --------------------------------------------------------------------------
    esp_sd_t = 2.2
    alt_sd_t = 8.0
    y_t08    = -100.0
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
    # PEÇA DE TESTE 07: GRAFO ULTRA-FINO DOS 4 PARAFUSOS (3 HASTES MÍNIMAS 1.2 x 1.2 MM!)
    # --------------------------------------------------------------------------
    x_grafo_base = X_GRADE_TESTES_GRAFO  # +530.0 mm
    y_grafo_base = -65.0
    partes_grafo = []
    furos_grafo  = []

    pts_grafo_xy = {
        cod: (x_grafo_base + (yp - y_p6), y_grafo_base + (zp - z_base_pcb_real))
        for cod, (yp, zp) in COORDENADAS_PARAFUSOS_PLACA.items()
    }

    arestas_grafo = [("P6", "P5"), ("P5", "P2"), ("P2", "P1"), ("P1", "P7")]
    larg_haste_g = 1.2  # 3 paredes de bico 0.4 mm (mínimo rígido p/ preservar distâncias!)
    alt_haste_g  = 1.2  # 6 camadas de 0.2 mm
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
        h.scale = (comp_h, larg_haste_g, alt_haste_g)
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
        diam_f = DIAM_ROSCA_M25 if (tem_colarinho or cod == "P7") else DIAM_FURO_PARAFUSO
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=28, radius=diam_f / 2.0, depth=alt_f + 2.0,
            location=(gx, gy, alt_f / 2.0)
        )
        furos_grafo.append(bpy.context.active_object)

    teste_07_grafo = unir_objetos(partes_grafo)
    teste_07_grafo.name = "TESTE_07_Grafo_4_Parafusos"
    aplicar_booleana(teste_07_grafo, unir_objetos(furos_grafo), 'DIFFERENCE')
    pecas_teste.append(teste_07_grafo)

    # --------------------------------------------------------------------------
    # PEÇA DE TESTE 09: GABARITO INTEGRADO (5 PARAFUSOS + ESPELHO TRASEIRO I/O EM "L")
    # Construído 100% nas coordenadas reais do gabinete (mesma função do espelho 11 +
    # mesmos standoffs P1/P2/P5/P6/P7) -> garante distância, altura X=4.5 mm e ângulo 90° exatos!
    # Depois gira em bloco rígido (det = +1) com a base da parede 05 apoiada em Z = 0.
    # --------------------------------------------------------------------------
    esp_base_t09 = 1.6                              # 8 camadas de 0.2 mm (rígida e econômica)
    x_base_min_t09 = X_JUNTA_ESQ_INTERNA - esp_base_t09  # -65.6 mm (estritamente fora do vão interno!)
    x_base_c_t09   = X_JUNTA_ESQ_INTERNA - (esp_base_t09 / 2.0)  # -64.8 mm

    espelho_t09 = construir_espelho_traseiro_io(
        "TESTE_09_Gabarito_Placa_IO_Integrado", incluir_linguetas=False
    )

    partes_t09 = []
    furos_t09  = []

    # 1. Barra base contínua sob o espelho I/O (X = -65.6..-64.0 mm) + 3 pontes nas zonas sólidas sem porta
    y_c_io = (y_junta_tras + y_ext_tras) / 2.0
    comp_y_io = y_ext_tras - y_junta_tras
    z_ini_io = Z_INI_ESPELHO_TRAS + 0.2
    z_fim_io = Z_FIM_ESPELHO_TRAS - 0.2
    bpy.ops.mesh.primitive_cube_add(
        size=1, location=(x_base_c_t09, y_c_io, (z_ini_io + z_fim_io) / 2.0)
    )
    barra_io = bpy.context.active_object
    barra_io.scale = (esp_base_t09, comp_y_io, z_fim_io - z_ini_io)
    bpy.ops.object.transform_apply(scale=True)
    partes_t09.append(barra_io)

    # Pontes de 1.0 mm em X (-64.2..-63.2) fechando a folga de 0.6 mm apenas fora das portas (SD/HDMI/RJ45)
    for z_p_ini, z_p_fim in [(z_ini_io, 46.0), (114.5, 127.5), (149.5, z_fim_io)]:
        bpy.ops.mesh.primitive_cube_add(
            size=1, location=(X_JUNTA_ESQ_INTERNA + 0.3, y_c_io, (z_p_ini + z_p_fim) / 2.0)
        )
        ponte = bpy.context.active_object
        ponte.scale = (1.0, comp_y_io, z_p_fim - z_p_ini)
        bpy.ops.object.transform_apply(scale=True)
        partes_t09.append(ponte)

    # 2 cantoneiras triangulares de 90° nas extremidades livres (Z=40.5 abaixo do PCB e Z=154.9 acima do PCB)
    for z_cant in (40.5, 154.9):
        bm_c = bmesh.new()
        v1 = bm_c.verts.new((X_JUNTA_ESQ_INTERNA - 0.4, y_junta_tras + 0.4, z_cant - 0.8))
        v2 = bm_c.verts.new((X_JUNTA_ESQ_INTERNA - 0.4, y_junta_tras - 6.0, z_cant - 0.8))
        v3 = bm_c.verts.new((X_JUNTA_ESQ_INTERNA + 8.0, y_junta_tras + 0.4, z_cant - 0.8))
        v4 = bm_c.verts.new((X_JUNTA_ESQ_INTERNA - 0.4, y_junta_tras + 0.4, z_cant + 0.8))
        v5 = bm_c.verts.new((X_JUNTA_ESQ_INTERNA - 0.4, y_junta_tras - 6.0, z_cant + 0.8))
        v6 = bm_c.verts.new((X_JUNTA_ESQ_INTERNA + 8.0, y_junta_tras + 0.4, z_cant + 0.8))
        bm_c.faces.new((v1, v3, v2))
        bm_c.faces.new((v4, v5, v6))
        bm_c.faces.new((v1, v2, v5, v4))
        bm_c.faces.new((v2, v3, v6, v5))
        bm_c.faces.new((v3, v1, v4, v6))
        bmesh.ops.recalc_face_normals(bm_c, faces=bm_c.faces)
        m_c = bpy.data.meshes.new("Cantoneira_T09_Mesh")
        bm_c.to_mesh(m_c)
        bm_c.free()
        o_c = bpy.data.objects.new("Cantoneira_T09", m_c)
        bpy.context.collection.objects.link(o_c)
        partes_t09.append(o_c)

    # 2. Treliça triangulada rígida (3.0 x 1.6 mm) ligando os 5 parafusos + 3 âncoras no espelho I/O
    nos_t09 = dict(COORDENADAS_PARAFUSOS_PLACA)
    nos_t09["IO_BOT"] = (y_c_io, 42.0)
    nos_t09["IO_MID"] = (y_c_io, COORDENADAS_PARAFUSOS_PLACA["P7"][1])
    nos_t09["IO_TOP"] = (y_c_io, 153.0)

    arestas_t09 = [
        ("P6", "P5"), ("P6", "P2"), ("P5", "P2"),
        ("P2", "P1"), ("P5", "P7"), ("P1", "P7"),
        ("P5", "IO_BOT"), ("P7", "IO_MID"), ("P1", "IO_TOP"),
    ]
    larg_haste_t09 = 3.0
    for a1, a2 in arestas_t09:
        y1, z1 = nos_t09[a1]
        y2, z2 = nos_t09[a2]
        comp_h = math.hypot(y2 - y1, z2 - z1)
        ang_h  = math.atan2(z2 - z1, y2 - y1)
        bpy.ops.mesh.primitive_cube_add(
            size=1, location=(x_base_c_t09, (y1 + y2) / 2.0, (z1 + z2) / 2.0),
            rotation=(ang_h, 0.0, 0.0)
        )
        h = bpy.context.active_object
        h.scale = (esp_base_t09, comp_h, larg_haste_t09)
        bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
        partes_t09.append(h)

    # 3. Os 5 standoffs reais da placa-mãe (crescendo em +X a partir de X = -64.0 mm, com base fundida até -65.6 mm)
    alt_st_total = esp_base_t09 + ALT_BASE_STANDOFF  # 6.1 mm
    for cod, (yp, zp) in COORDENADAS_PARAFUSOS_PLACA.items():
        tem_colarinho = cod in STANDOFFS_COM_COLARINHO
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=32, radius=DIAM_BASE_STANDOFF / 2.0, depth=alt_st_total,
            location=(x_base_min_t09 + (alt_st_total / 2.0), yp, zp),
            rotation=(0.0, math.pi / 2.0, 0.0)
        )
        partes_t09.append(bpy.context.active_object)

        if tem_colarinho:
            bpy.ops.mesh.primitive_cylinder_add(
                vertices=32, radius=DIAM_TOPO_STANDOFF / 2.0, depth=ALT_TOPO_STANDOFF,
                location=(X_JUNTA_ESQ_INTERNA + ALT_BASE_STANDOFF + (ALT_TOPO_STANDOFF / 2.0), yp, zp),
                rotation=(0.0, math.pi / 2.0, 0.0)
            )
            partes_t09.append(bpy.context.active_object)

        alt_f = alt_st_total + (ALT_TOPO_STANDOFF if tem_colarinho else 0.0)
        diam_f = DIAM_ROSCA_M25 if (tem_colarinho or cod == "P7") else DIAM_FURO_PARAFUSO
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=28, radius=diam_f / 2.0, depth=alt_f + 2.0,
            location=(x_base_min_t09 + (alt_f / 2.0), yp, zp),
            rotation=(0.0, math.pi / 2.0, 0.0)
        )
        furos_t09.append(bpy.context.active_object)

    estrutura_t09 = unir_objetos(partes_t09)
    aplicar_booleana(estrutura_t09, unir_objetos(furos_t09), 'DIFFERENCE')
    aplicar_booleana(espelho_t09, estrutura_t09, 'UNION')

    # Rotação rígida (det = +1, ZERO espelhamento!): +X_case -> +Z_bed, +Y_case -> +X_bed, +Z_case -> +Y_bed
    x_t09_base = X_GRADE_TESTES_GRAFO  # +530.0 mm
    y_t09_base = 135.0                 # Acima de TESTE_07 (sem sobreposição na grade!)
    bm_t09 = bmesh.new()
    bm_t09.from_mesh(espelho_t09.data)
    for v in bm_t09.verts:
        ox, oy, oz = v.co.x, v.co.y, v.co.z
        v.co = (
            x_t09_base + (oy - y_p6),
            y_t09_base + (oz - z_base_pcb_real),
            ox - x_base_min_t09,
        )
    bm_t09.normal_update()
    bm_t09.to_mesh(espelho_t09.data)
    bm_t09.free()
    espelho_t09.location = (0.0, 0.0, 0.0)
    pecas_teste.append(espelho_t09)

    return pecas_teste
