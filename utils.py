# ==============================================================================
# FUNÇÕES UTILITÁRIAS DE CENA, COLEÇÕES, BOOLEANAS, ESPIGAS E TRAVAS BORBOLETA
# ==============================================================================
import bpy
import bmesh
import math
from config import (
    LARG_PINO_LONGO, ESP_PINO_CURTO, COMP_PINO, TOLERANCIA_JUSTA,
    COMP_MEIO_BORBOLETA, LARG_MAX_BORBOLETA, LARG_CINTURA_BORBOLETA,
    PROF_CAVIDADE_BORBOLETA, ESP_PECA_BORBOLETA,
    TOLERANCIA_RADIAL_BORBOLETA, CHANFRO_ENTRADA_BORBOLETA,
    TAM_FURO_MESH_PAREDE, PASSO_MESH_PAREDE, ESP_PAREDE,
    DIAM_CABECA_M25, PROF_EMBUTIDO_M25, DIAM_PASSANTE_M25, DIAM_ROSCA_M25,
)


def configurar_cena_limpa():
    scene = bpy.context.scene
    scene.unit_settings.system = 'METRIC'
    scene.unit_settings.scale_length = 0.001
    scene.unit_settings.length_unit = 'MILLIMETERS'
    scene.tool_settings.use_snap = False
    scene.tool_settings.snap_elements = {'VERTEX', 'EDGE'}
    scene.tool_settings.snap_target = 'CLOSEST'

    for window in bpy.context.window_manager.windows:
        for area in window.screen.areas:
            if area.type == 'VIEW_3D':
                for space in area.spaces:
                    if space.type == 'VIEW_3D':
                        space.clip_start = 1.0
                        space.clip_end = 5000.0
                        space.overlay.grid_scale = 0.001

    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)

    # Limpar coleções antigas criadas pelo script
    for col in list(bpy.data.collections):
        bpy.data.collections.remove(col)

    # Limpar meshes órfãs
    for m in list(bpy.data.meshes):
        if m.users == 0:
            bpy.data.meshes.remove(m)


def obter_ou_criar_colecao(nome_colecao):
    col = bpy.data.collections.get(nome_colecao)
    if col is None:
        col = bpy.data.collections.new(nome_colecao)
        bpy.context.scene.collection.children.link(col)
    return col


def mover_para_colecao(obj, nome_colecao):
    if obj is None:
        return
    col_destino = obter_ou_criar_colecao(nome_colecao)
    for col_atual in list(obj.users_collection):
        col_atual.objects.unlink(obj)
    col_destino.objects.link(obj)


def criar_material(nome, rgba, roughness=0.45):
    mat = bpy.data.materials.get(nome)
    if mat is None:
        mat = bpy.data.materials.new(name=nome)
        mat.use_nodes = True
        bsdf = mat.node_tree.nodes.get("Principled BSDF")
        if bsdf:
            bsdf.inputs["Base Color"].default_value = rgba
            if "Roughness" in bsdf.inputs:
                bsdf.inputs["Roughness"].default_value = roughness
    mat.diffuse_color = rgba
    return mat


def atribuir_cor(obj, nome_mat, rgba, roughness=0.45):
    if obj is None:
        return
    obj.color = rgba
    mat = criar_material(nome_mat, rgba, roughness=roughness)
    if obj.data.materials:
        obj.data.materials[0] = mat
    else:
        obj.data.materials.append(mat)


def unir_objetos(lista_objs):
    lista_limpa = [o for o in lista_objs if o is not None]
    if not lista_limpa:
        return None
    bpy.ops.object.select_all(action='DESELECT')
    for obj in lista_limpa:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = lista_limpa[0]
    if len(lista_limpa) > 1:
        bpy.ops.object.join()
    obj_unido = bpy.context.active_object
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return obj_unido


def extrudar_perfil_2d_xz(nome, pontos_xz, y_centro, profundidade_y):
    mesh = bpy.data.meshes.new(nome + "_Mesh")
    bm = bmesh.new()
    y_min, y_max = y_centro - (profundidade_y / 2.0), y_centro + (profundidade_y / 2.0)
    v_f = [bm.verts.new((px, y_min, pz)) for px, pz in pontos_xz]
    v_t = [bm.verts.new((px, y_max, pz)) for px, pz in pontos_xz]
    bm.faces.new(v_f)
    bm.faces.new(reversed(v_t))
    n = len(pontos_xz)
    for i in range(n):
        prox = (i + 1) % n
        bm.faces.new([v_f[i], v_f[prox], v_t[prox], v_t[i]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(nome, mesh)
    bpy.context.collection.objects.link(obj)
    return obj


def extrudar_perfil_2d_xy(nome, pontos_xy, z_min, altura_z):
    mesh = bpy.data.meshes.new(nome + "_Mesh")
    bm = bmesh.new()
    z_max = z_min + altura_z
    v_b = [bm.verts.new((px, py, z_min)) for px, py in pontos_xy]
    v_t = [bm.verts.new((px, py, z_max)) for px, py in pontos_xy]
    bm.faces.new(reversed(v_b))
    bm.faces.new(v_t)
    n = len(pontos_xy)
    for i in range(n):
        prox = (i + 1) % n
        bm.faces.new([v_b[i], v_b[prox], v_t[prox], v_t[i]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(nome, mesh)
    bpy.context.collection.objects.link(obj)
    return obj


def extrudar_perfil_2d_yz(nome, pontos_yz, x_centro, espessura_x):
    mesh = bpy.data.meshes.new(nome + "_Mesh")
    bm = bmesh.new()
    x_min, x_max = x_centro - (espessura_x / 2.0), x_centro + (espessura_x / 2.0)
    v_e = [bm.verts.new((x_min, py, pz)) for py, pz in pontos_yz]
    v_d = [bm.verts.new((x_max, py, pz)) for py, pz in pontos_yz]
    bm.faces.new(reversed(v_e))
    bm.faces.new(v_d)
    n = len(pontos_yz)
    for i in range(n):
        prox = (i + 1) % n
        bm.faces.new([v_e[i], v_e[prox], v_d[prox], v_d[i]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(nome, mesh)
    bpy.context.collection.objects.link(obj)
    return obj


def aplicar_booleana(base, ferramenta, operacao='DIFFERENCE', rapido_manifold=False):
    if ferramenta is None or base is None:
        return
    backup_mesh = base.data.copy()
    mod = base.modifiers.new(name="Bool", type='BOOLEAN')
    mod.operation = operacao
    usou_manifold = False
    try:
        if rapido_manifold:
            mod.solver = 'MANIFOLD'
            usou_manifold = True
        else:
            mod.solver = 'EXACT'
            mod.use_self = True
            mod.use_hole_tolerant = True
    except (AttributeError, TypeError):
        try:
            mod.solver = 'EXACT'
            mod.use_self = True
            mod.use_hole_tolerant = True
        except AttributeError:
            pass
    mod.object = ferramenta
    bpy.context.view_layer.objects.active = base
    bpy.ops.object.modifier_apply(modifier=mod.name)

    falhou = len(base.data.vertices) < 8 or base.dimensions.length < 5.0
    if falhou and usou_manifold:
        # Fallback automático p/ EXACT caso o solver MANIFOLD rejeite alguma geometria
        mesh_falho = base.data
        base.data = backup_mesh.copy()
        bpy.data.meshes.remove(mesh_falho)
        mod2 = base.modifiers.new(name="Bool_Exact", type='BOOLEAN')
        mod2.operation = operacao
        try:
            mod2.solver = 'EXACT'
            mod2.use_self = True
            mod2.use_hole_tolerant = True
        except AttributeError:
            pass
        mod2.object = ferramenta
        bpy.context.view_layer.objects.active = base
        bpy.ops.object.modifier_apply(modifier=mod2.name)
        falhou = len(base.data.vertices) < 8 or base.dimensions.length < 5.0

    if falhou:
        mesh_falho = base.data
        base.data = backup_mesh
        bpy.data.meshes.remove(mesh_falho)
        if operacao == 'UNION':
            unir_objetos([base, ferramenta])
            return
    else:
        bpy.data.meshes.remove(backup_mesh)

    if ferramenta.name in bpy.data.objects:
        bpy.data.objects.remove(ferramenta, do_unlink=True)


def criar_pino(loc, rot, orientar_em_y=False, larg_custom=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0))
    p = bpy.context.active_object
    bm = bmesh.new()
    bm.from_mesh(p.data)
    l_longo = larg_custom if larg_custom is not None else LARG_PINO_LONGO
    lx = ESP_PINO_CURTO if orientar_em_y else l_longo
    ly = l_longo if orientar_em_y else ESP_PINO_CURTO
    lz = COMP_PINO * 2.0
    for v in bm.verts:
        fator_ponta = 0.92 if abs(v.co.z) > 0.4 else 1.0
        v.co.x *= lx * fator_ponta
        v.co.y *= ly * fator_ponta
        v.co.z *= lz
    bm.to_mesh(p.data)
    bm.free()
    p.location = loc
    p.rotation_euler = rot
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    return p


def criar_furo(loc, rot, orientar_em_y=False, larg_custom=None):
    l_longo = larg_custom if larg_custom is not None else LARG_PINO_LONGO
    lx = (ESP_PINO_CURTO if orientar_em_y else l_longo) + TOLERANCIA_JUSTA
    ly = (l_longo if orientar_em_y else ESP_PINO_CURTO) + TOLERANCIA_JUSTA
    lz = (COMP_PINO + 0.4) * 2.0
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    f = bpy.context.active_object
    f.scale = (lx, ly, lz)
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    return f


def criar_furo_parafuso_embutido_parede(loc_face_ext, eixo, dir_ext_para_int, esp_parede=ESP_PAREDE):
    """
    Cria 1 ÚNICO sólido escalonado 100% manifold em BMesh (sem cilindros sobrepostos!)
    para parafuso M2.5 x 7 mm atravessar parede de 6.0 mm com cabeça embutida
    (bolso Ø 5.6 x 3.5 mm + haste passante Ø 2.9 mm). Compatível com solvers MANIFOLD e EXACT!
    """
    d = 1.0 if dir_ext_para_int > 0 else -1.0
    r_cab = DIAM_CABECA_M25 / 2.0
    r_pass = DIAM_PASSANTE_M25 / 2.0
    n_seg = 32

    t0 = -0.6
    t1 = PROF_EMBUTIDO_M25
    t2 = esp_parede + 2.0

    def _pt(t, u, v):
        x, y, z = loc_face_ext
        if eixo == 'X':
            return (x + d * t, y + u, z + v)
        if eixo == 'Y':
            return (x + u, y + d * t, z + v)
        return (x + u, y + v, z + d * t)

    bm = bmesh.new()
    aneis = []
    for t_val, rad in [(t0, r_cab), (t1, r_cab), (t1, r_pass), (t2, r_pass)]:
        anel = []
        for i in range(n_seg):
            ang = 2.0 * math.pi * (i / float(n_seg))
            anel.append(bm.verts.new(_pt(t_val, rad * math.cos(ang), rad * math.sin(ang))))
        aneis.append(anel)

    # Tampas das extremidades + paredes laterais + degrau anelar contínuo
    bm.faces.new(aneis[0][::-1])
    bm.faces.new(aneis[-1])
    for k in range(len(aneis) - 1):
        a0, a1 = aneis[k], aneis[k + 1]
        for i in range(n_seg):
            j = (i + 1) % n_seg
            bm.faces.new([a0[i], a0[j], a1[j], a1[i]])

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new("Furo_Embutido_M25_Mesh")
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new("Furo_Embutido_M25", mesh)
    bpy.context.collection.objects.link(obj)
    return [obj]


def criar_furo_rosca_m25(loc_face_encosto, eixo, dir_para_dentro, prof=5.5):
    """Cria cilindro cortador de rosca direta em PETG (Ø 2.2 mm) para parafuso M2.5 x 7 mm."""
    rot_map = {'X': (0.0, math.pi / 2.0, 0.0), 'Y': (math.pi / 2.0, 0.0, 0.0), 'Z': (0.0, 0.0, 0.0)}
    d = 1.0 if dir_para_dentro > 0 else -1.0
    x, y, z = loc_face_encosto
    desloc = (prof / 2.0) - 0.5
    if eixo == 'X': loc = (x + d * desloc, y, z)
    elif eixo == 'Y': loc = (x, y + d * desloc, z)
    else: loc = (x, y, z + d * desloc)
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=28, radius=DIAM_ROSCA_M25 / 2.0, depth=prof + 1.0,
        location=loc, rotation=rot_map[eixo]
    )
    return bpy.context.active_object


# ==============================================================================
# SISTEMA DE TRAVAS BORBOLETA (DOVETAIL / BUTTERFLY KEYS) SEM COLA
# ==============================================================================
def _parametros_borboleta_offset(folga_radial=0.0):
    """Retorna (L, W_max, W_min) com offset radial uniforme perpendicular a cada aresta."""
    l_f = COMP_MEIO_BORBOLETA
    w_max_f = LARG_MAX_BORBOLETA / 2.0
    w_min_f = LARG_CINTURA_BORBOLETA / 2.0
    inclinacao = (w_max_f - w_min_f) / l_f
    dt = folga_radial * math.hypot(1.0, inclinacao)
    l_real = max(1.0, l_f - folga_radial)
    w_min_real = max(0.8, w_min_f - dt)
    w_max_real = max(1.2, w_min_f + inclinacao * l_real - dt)
    return l_real, w_max_real, w_min_real


def _construir_bmesh_borboleta_2_quads(bm, pts_camadas_z):
    """
    Constrói uma malha 100% manifold apenas com faces quadrangulares convexas
    (dividida na cintura s=0 em dois trapézios convexos), evitando ngons côncavos.
    pts_camadas_z: lista de tuplas (z_val, l_s, w_max, w_min) ordenada de baixo para cima.
    No referencial local: X = eixo longo (s, perpendicular à junta), Y = largura (t, ao longo da junta).
    """
    anéis = []
    for z_val, l_s, w_max, w_min in pts_camadas_z:
        # 6 vértices: 0..5 em sentido anti-horário
        v0 = bm.verts.new((-l_s, -w_max, z_val))
        v1 = bm.verts.new(( 0.0, -w_min, z_val))
        v2 = bm.verts.new(( l_s, -w_max, z_val))
        v3 = bm.verts.new(( l_s,  w_max, z_val))
        v4 = bm.verts.new(( 0.0,  w_min, z_val))
        v5 = bm.verts.new((-l_s,  w_max, z_val))
        anéis.append([v0, v1, v2, v3, v4, v5])

    # Tampas inferior (invertida) e superior (divididas em 2 quads convexos na cintura v1-v4)
    b = anéis[0]
    bm.faces.new([b[0], b[5], b[4], b[1]])
    bm.faces.new([b[1], b[4], b[3], b[2]])

    t = anéis[-1]
    bm.faces.new([t[0], t[1], t[4], t[5]])
    bm.faces.new([t[1], t[2], t[3], t[4]])

    # Paredes laterais entre camadas consecutivas
    for k in range(len(anéis) - 1):
        c_inf = anéis[k]
        c_sup = anéis[k + 1]
        for i in range(6):
            prox = (i + 1) % 6
            bm.faces.new([c_inf[i], c_inf[prox], c_sup[prox], c_sup[i]])

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)


def criar_cavidade_borboleta(loc, plano_parede, eixo_longo, dir_interna_para_parede):
    """
    Cria o volume cortador (fêmea) da cavidade cega de 3.2 mm de profundidade
    na face interna da parede de 6.0 mm (mantendo 2.8 mm intactos por fora).
    loc: (x, y, z) exatamente sobre a face interna na linha de corte.
    plano_parede: 'XY' (Base/Topo), 'XZ' (Frontal/Traseiro), 'YZ' (Laterais).
    eixo_longo: eixo perpendicular à junta ('X', 'Y' ou 'Z').
    dir_interna_para_parede: +1.0 ou -1.0 apontando da face interna para dentro da parede.
    """
    l_f, w_max_f, w_min_f = _parametros_borboleta_offset(0.0)
    folga_boca = 0.6  # Sobra para fora da face interna garantindo corte limpo na superfície
    z_ini = -folga_boca if dir_interna_para_parede > 0 else -PROF_CAVIDADE_BORBOLETA
    z_fim = PROF_CAVIDADE_BORBOLETA if dir_interna_para_parede > 0 else folga_boca

    mesh = bpy.data.meshes.new("Cavidade_Borboleta_Mesh")
    bm = bmesh.new()
    _construir_bmesh_borboleta_2_quads(bm, [
        (z_ini, l_f, w_max_f, w_min_f),
        (z_fim, l_f, w_max_f, w_min_f),
    ])

    # Mapear coordenadas locais (s=X_local, t=Y_local, n=Z_local) usando rotações puras (det = +1)
    for v in bm.verts:
        s, t, n = v.co.x, v.co.y, v.co.z
        if plano_parede == 'XY':
            if eixo_longo == 'Y':
                v.co = (loc[0] - t, loc[1] + s, loc[2] + n)
            else:
                v.co = (loc[0] + s, loc[1] + t, loc[2] + n)
        elif plano_parede == 'XZ':
            if eixo_longo == 'Z':
                v.co = (loc[0] + t, loc[1] + n, loc[2] + s)
            else:
                v.co = (loc[0] + s, loc[1] - n, loc[2] + t)
        elif plano_parede == 'YZ':
            if eixo_longo == 'Y':
                v.co = (loc[0] + n, loc[1] + s, loc[2] + t)
            else:
                v.co = (loc[0] + n, loc[1] - t, loc[2] + s)

    bm.normal_update()
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new("Corte_Cavidade_Borboleta", mesh)
    bpy.context.collection.objects.link(obj)
    return obj


def criar_peca_borboleta_plana(nome, x_pos, y_pos, z_base=0.0):
    """
    Cria a trava borboleta macho como peça separada, deitada no plano XY (Z = z_base),
    com folga radial Press-Fit de 0.12 mm e chanfro (bevel) de 0.5 mm nas bordas de entrada.
    """
    l_m, w_max_m, w_min_m = _parametros_borboleta_offset(TOLERANCIA_RADIAL_BORBOLETA)
    l_ch, w_max_ch, w_min_ch = _parametros_borboleta_offset(
        TOLERANCIA_RADIAL_BORBOLETA + CHANFRO_ENTRADA_BORBOLETA
    )

    z0 = z_base
    z1 = z_base + (ESP_PECA_BORBOLETA - CHANFRO_ENTRADA_BORBOLETA)
    z2 = z_base + ESP_PECA_BORBOLETA

    mesh = bpy.data.meshes.new(nome + "_Mesh")
    bm = bmesh.new()
    _construir_bmesh_borboleta_2_quads(bm, [
        (z0, l_m,  w_max_m,  w_min_m),
        (z1, l_m,  w_max_m,  w_min_m),
        (z2, l_ch, w_max_ch, w_min_ch),
    ])
    for v in bm.verts:
        v.co.x += x_pos
        v.co.y += y_pos
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(nome, mesh)
    bpy.context.collection.objects.link(obj)
    return obj


# ==============================================================================
# MALHA DE VENTILAÇÃO (MESH QUADRADO UNIFICADO)
# ==============================================================================
def _criar_grade_cubos_bmesh(nome, lista_loc_esc):
    """Cria centenas de cubos disjuntos em um único BMesh (100x mais rápido que primitive_cube_add!)."""
    if not lista_loc_esc:
        return None
    bm = bmesh.new()
    for (lx, ly, lz), (sx, sy, sz) in lista_loc_esc:
        hx, hy, hz = sx / 2.0, sy / 2.0, sz / 2.0
        v0 = bm.verts.new((lx - hx, ly - hy, lz - hz))
        v1 = bm.verts.new((lx + hx, ly - hy, lz - hz))
        v2 = bm.verts.new((lx + hx, ly + hy, lz - hz))
        v3 = bm.verts.new((lx - hx, ly + hy, lz - hz))
        v4 = bm.verts.new((lx - hx, ly - hy, lz + hz))
        v5 = bm.verts.new((lx + hx, ly - hy, lz + hz))
        v6 = bm.verts.new((lx + hx, ly + hy, lz + hz))
        v7 = bm.verts.new((lx - hx, ly + hy, lz + hz))
        bm.faces.new([v0, v3, v2, v1])
        bm.faces.new([v4, v5, v6, v7])
        bm.faces.new([v0, v1, v5, v4])
        bm.faces.new([v2, v3, v7, v6])
        bm.faces.new([v0, v4, v7, v3])
        bm.faces.new([v1, v2, v6, v5])
    mesh = bpy.data.meshes.new(nome + "_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(nome, mesh)
    bpy.context.collection.objects.link(obj)
    return obj


def cortar_mesh_quadrado_parede(painel, plano, lim_1_min, lim_1_max, lim_2_min, lim_2_max, coord_fixa, esp_corte):
    itens = []
    tam = TAM_FURO_MESH_PAREDE
    passo = PASSO_MESH_PAREDE
    c1 = lim_1_min
    while c1 <= lim_1_max:
        c2 = lim_2_min
        while c2 <= lim_2_max:
            if plano == 'XZ':
                itens.append(((c1, coord_fixa, c2), (tam, esp_corte, tam)))
            elif plano == 'YZ':
                itens.append(((coord_fixa, c1, c2), (esp_corte, tam, tam)))
            else:
                itens.append(((c1, c2, coord_fixa), (tam, tam, esp_corte)))
            c2 += passo
        c1 += passo
    ferramenta = _criar_grade_cubos_bmesh("Mesh_Parede_Temp", itens)
    if ferramenta:
        aplicar_booleana(painel, ferramenta, 'DIFFERENCE', rapido_manifold=True)


def cortar_mesh_quadrado_total_fan(painel, x_centro, cy, z_painel_c, tem_radiador_esq=False, ilha_suporte_ctrl=False):
    itens = []
    tam = TAM_FURO_MESH_PAREDE    # 3.2 mm
    passo = PASSO_MESH_PAREDE      # 4.8 mm
    i_x_min = -9 if tem_radiador_esq else -10
    for ix in range(i_x_min, 11):
        px = x_centro + (ix * passo)
        for iy in range(-11, 12):
            # Ilha sólida central (54.4 x 35.2 mm) sobre o cubo morto do motor da fan p/ suportes de controle no topo!
            if ilha_suporte_ctrl and abs(ix) <= 5 and abs(iy) <= 3:
                continue
            py = cy + (iy * passo)
            itens.append(((px, py, z_painel_c), (tam, tam, ESP_PAREDE * 3.0)))
    ferramenta = _criar_grade_cubos_bmesh("Mesh_Fan_Temp", itens)
    if ferramenta:
        aplicar_booleana(painel, ferramenta, 'DIFFERENCE', rapido_manifold=True)
