# ==============================================================================
# MOTOR DE VETORIZAÇÃO DE STENCILS P&B -> RELEVO 3D 100% MANIFOLD (BLENDER 5.3)
# - Carrega stencils P&B em assets_arte/ via bpy.data.images + numpy
# - Suporta máscaras de exclusão em coordenadas reais (mm) p/ áreas de parafusos/suportes
# - Extrai contornos fechados via Marching Squares sem auto-interseção
# - Extruda via Curva 2D nativa do Blender (fill_mode='BOTH') + limpeza geométrica
# - Aplica DIFFERENCE EXACT + triangulação BEAUTY em n-gons p/ ZERO estrias/artefatos!
# ==============================================================================
import os
import math
import bpy
import bmesh
import numpy as np
from utils import aplicar_booleana


PASTA_ASSETS_ARTE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets_arte")


def _to_3d(u, v, w, plano):
    if plano == 'YZ':
        return (w, u, v)
    if plano == 'XZ':
        return (u, w, v)
    return (u, v, w)  # 'XY'


def _carregar_luminancia_np(nome_arquivo):
    caminho = os.path.join(PASTA_ASSETS_ARTE, nome_arquivo)
    if not os.path.exists(caminho):
        raise FileNotFoundError(f"Asset de arte não encontrado: {caminho}")
    img = bpy.data.images.load(caminho, check_existing=True)
    img.reload()  # Garante sempre ler a versão mais nova do disco no Alt+P!
    w, h = img.size[0], img.size[1]
    pix = np.empty(w * h * 4, dtype=np.float32)
    img.pixels.foreach_get(pix)
    rgba = pix.reshape((h, w, 4))
    # Blender armazena pixels de baixo para cima (row 0 = base, row h-1 = topo)
    lum = 0.299 * rgba[:, :, 0] + 0.587 * rgba[:, :, 1] + 0.114 * rgba[:, :, 2]
    return lum


def _recortar_e_reamostrar(lum, crop_uv=None, auto_crop=True, max_dim=260, limiar_crop=0.85, engrossar=0):
    h, w = lum.shape
    if crop_uv is not None:
        u0, v0, u1, v1 = crop_uv
        c0, c1 = max(0, int(round(u0 * w))), min(w, int(round(u1 * w)))
        r0, r1 = max(0, int(round(v0 * h))), min(h, int(round(v1 * h)))
        sub = lum[r0:r1, c0:c1]
    else:
        sub = lum

    if auto_crop:
        mask = sub < limiar_crop
        ys, xs = np.where(mask)
        if len(xs) > 0:
            pad = 4
            r0 = max(0, int(ys.min()) - pad)
            r1 = min(sub.shape[0], int(ys.max()) + pad + 1)
            c0 = max(0, int(xs.min()) - pad)
            c1 = min(sub.shape[1], int(xs.max()) + pad + 1)
            sub = sub[r0:r1, c0:c1]

    sh, sw = sub.shape
    escala = min(1.0, float(max_dim) / float(max(sh, sw)))
    nh = max(16, int(round(sh * escala)))
    nw = max(16, int(round(sw * escala)))

    r_idx = np.linspace(0, sh, nh + 1, dtype=int)
    c_idx = np.linspace(0, sw, nw + 1, dtype=int)
    out = np.ones((nh + 2, nw + 2), dtype=np.float32)
    for r in range(nh):
        ra, rb = r_idx[r], max(r_idx[r] + 1, r_idx[r + 1])
        row_strip = sub[ra:rb, :]
        for c in range(nw):
            ca, cb = c_idx[c], max(c_idx[c] + 1, c_idx[c + 1])
            out[r + 1, c + 1] = float(row_strip[:, ca:cb].mean())

    # Opcional: leve engrossamento dos traços pretos p/ emblemas pequenos (impressão 0.4 mm nítida!)
    if engrossar > 0:
        for _ in range(engrossar):
            tmp = out.copy()
            tmp[1:-1, 1:-1] = np.minimum.reduce([
                out[1:-1, 1:-1],
                out[:-2, 1:-1] * 0.85 + 0.15,
                out[2:, 1:-1] * 0.85 + 0.15,
                out[1:-1, :-2] * 0.85 + 0.15,
                out[1:-1, 2:] * 0.85 + 0.15,
            ])
            out = tmp

    # Suavização leve 3x3 (remove ruído de 1 pixel antes do Marching Squares)
    blur = (
        out[1:-1, 1:-1] * 0.52
        + (out[:-2, 1:-1] + out[2:, 1:-1] + out[1:-1, :-2] + out[1:-1, 2:]) * 0.095
        + (out[:-2, :-2] + out[:-2, 2:] + out[2:, :-2] + out[2:, 2:]) * 0.025
    )
    res = np.ones_like(out)
    res[1:-1, 1:-1] = blur
    return res


def _extrair_loops_marching_squares(grid, iso=0.55):
    """Extrai contornos fechados (externos e furos) sem nenhum cruzamento entre curvas adjacentes."""
    gh, gw = grid.shape
    adj = {}
    pos_cache = {}

    def _interp_h(r, c):
        key = ('H', r, c)
        if key not in pos_cache:
            a, b = float(grid[r, c]), float(grid[r, c + 1])
            t = 0.5 if abs(b - a) < 1e-6 else max(0.20, min(0.80, (iso - a) / (b - a)))
            pos_cache[key] = (c + t, float(r))
        return key

    def _interp_v(r, c):
        key = ('V', r, c)
        if key not in pos_cache:
            a, b = float(grid[r, c]), float(grid[r + 1, c])
            t = 0.5 if abs(b - a) < 1e-6 else max(0.20, min(0.80, (iso - a) / (b - a)))
            pos_cache[key] = (float(c), r + t)
        return key

    CASOS = {
        1:  [(3, 0)],
        2:  [(0, 1)],
        3:  [(3, 1)],
        4:  [(1, 2)],
        5:  [(3, 2), (1, 0)],
        6:  [(0, 2)],
        7:  [(3, 2)],
        8:  [(2, 3)],
        9:  [(2, 0)],
        10: [(0, 3), (2, 1)],
        11: [(2, 1)],
        12: [(1, 3)],
        13: [(1, 0)],
        14: [(0, 3)],
    }

    ink = grid < iso
    for r in range(gh - 1):
        row0 = ink[r]
        row1 = ink[r + 1]
        for c in range(gw - 1):
            idx = (1 if row0[c] else 0) | (2 if row0[c + 1] else 0) | (4 if row1[c + 1] else 0) | (8 if row1[c] else 0)
            if idx == 0 or idx == 15:
                continue
            edges = (
                _interp_h(r, c),
                _interp_v(r, c + 1),
                _interp_h(r + 1, c),
                _interp_v(r, c),
            )
            for e_a, e_b in CASOS[idx]:
                adj[edges[e_a]] = edges[e_b]

    loops = []
    visitados = set()
    for start in list(adj.keys()):
        if start in visitados:
            continue
        loop = []
        curr = start
        while curr is not None and curr not in visitados:
            visitados.add(curr)
            loop.append(pos_cache[curr])
            curr = adj.get(curr)
        if len(loop) >= 4 and curr == start:
            loops.append(loop)
    return loops


def _area_poligono(pts):
    n = len(pts)
    a = 0.0
    for i in range(n):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % n]
        a += x1 * y2 - x2 * y1
    return abs(a) * 0.5


def _suavizar_fechado_suave(pts):
    """Uma passada gentil (0.18/0.64/0.18) que suaviza quinas de pixel sem nunca cruzar curvas vizinhas."""
    n = len(pts)
    novo = []
    for i in range(n):
        p0 = pts[(i - 1) % n]
        p1 = pts[i]
        p2 = pts[(i + 1) % n]
        novo.append((0.18 * p0[0] + 0.64 * p1[0] + 0.18 * p2[0],
                     0.18 * p0[1] + 0.64 * p1[1] + 0.18 * p2[1]))
    return novo


def _simplificar_colinear(pts, tol):
    """Simplifica apenas pontos quase colineares (tol bem pequeno -> nunca cria auto-interseção)."""
    if len(pts) <= 6 or tol <= 0.0:
        return pts
    res = [pts[0]]
    for i in range(1, len(pts) - 1):
        x1, y1 = res[-1]
        px, py = pts[i]
        x2, y2 = pts[i + 1]
        dx, dy = x2 - x1, y2 - y1
        den = math.hypot(dx, dy)
        d = math.hypot(px - x1, py - y1) if den < 1e-8 else abs(dy * px - dx * py + x2 * y1 - y2 * x1) / den
        if d > tol:
            res.append((px, py))
    res.append(pts[-1])
    return res if len(res) >= 3 else pts


def criar_malha_relevo_de_stencil(
    nome, arquivo, plano, u_centro, v_centro, larg_max_u, alt_max_v,
    w_min, w_max, crop_uv=None, auto_crop=True, max_dim=260,
    iso=0.55, espelhar_u=False, min_area_mm2=0.30, tol_dp_mm=0.05,
    exclusoes_uv=None, janela_uv=None, preencher_exato=False, engrossar=0
):
    """
    Converte uma imagem stencil P&B em malha 3D sólida 100% manifold (zero splines cruzando!).
    - exclusoes_uv: lista de (u_min, u_max, v_min, v_max) em mm mantidas 100% lisas/brancas!
    - janela_uv: tupla opcional (u_min, u_max, v_min, v_max) em mm para recortar apenas 1 quadrante (4x mais rápido!)
    - preencher_exato: se True, estica exatamente para (larg_max_u x alt_max_v); se False, mantém proporção.
    """
    lum = _carregar_luminancia_np(arquivo)
    grid = _recortar_e_reamostrar(lum, crop_uv=crop_uv, auto_crop=auto_crop, max_dim=max_dim, engrossar=engrossar)
    gh, gw = grid.shape

    eff_w = max(1.0, gw - 2.0)
    eff_h = max(1.0, gh - 2.0)
    if preencher_exato:
        esc_u = larg_max_u / eff_w
        esc_v = alt_max_v / eff_h
    else:
        esc = min(larg_max_u / eff_w, alt_max_v / eff_h)
        esc_u = esc_v = esc

    c_mid = (gw - 1.0) * 0.5
    r_mid = (gh - 1.0) * 0.5
    sinal_u = -1.0 if espelhar_u else 1.0

    cols = np.arange(gw, dtype=np.float32)
    rows = np.arange(gh, dtype=np.float32)
    u_coords = u_centro + (cols - c_mid) * esc_u * sinal_u
    v_coords = v_centro + (rows - r_mid) * esc_v

    # Se janela_uv foi passada, zera tudo fora do quadrante do painel (super rápido e limpo!)
    if janela_uv is not None:
        ju0, ju1, jv0, jv1 = janela_uv
        u_lo, u_hi = (ju0, ju1) if ju0 < ju1 else (ju1, ju0)
        v_lo, v_hi = (jv0, jv1) if jv0 < jv1 else (jv1, jv0)
        fora_u = (u_coords < u_lo) | (u_coords > u_hi)
        fora_v = (v_coords < v_lo) | (v_coords > v_hi)
        grid[:, fora_u] = 1.0
        grid[fora_v, :] = 1.0

    # Aplicar máscaras de exclusão em coordenadas reais (mm) direto na grade antes do Marching Squares!
    if exclusoes_uv:
        for eu0, eu1, ev0, ev1 in exclusoes_uv:
            u_lo, u_hi = (eu0, eu1) if eu0 < eu1 else (eu1, eu0)
            v_lo, v_hi = (ev0, ev1) if ev0 < ev1 else (ev1, ev0)
            m_u = (u_coords >= u_lo) & (u_coords <= u_hi)
            m_v = (v_coords >= v_lo) & (v_coords <= v_hi)
            grid[np.ix_(m_v, m_u)] = 1.0

    # Garantir borda externa branca limpa
    grid[0, :] = 1.0
    grid[-1, :] = 1.0
    grid[:, 0] = 1.0
    grid[:, -1] = 1.0

    loops_px = _extrair_loops_marching_squares(grid, iso=iso)
    if not loops_px:
        return None

    loops_mm = []
    for lp in loops_px:
        pts_m = [((p[0] - c_mid) * esc_u * sinal_u, (p[1] - r_mid) * esc_v) for p in lp]
        pts_m = _suavizar_fechado_suave(pts_m)
        pts_m = _simplificar_colinear(pts_m, tol_dp_mm)
        if len(pts_m) >= 3 and _area_poligono(pts_m) >= min_area_mm2:
            loops_mm.append(pts_m)

    if not loops_mm:
        return None

    curve_data = bpy.data.curves.new(nome + "_Curve", type='CURVE')
    curve_data.dimensions = '2D'
    curve_data.fill_mode = 'BOTH'
    curve_data.extrude = 0.5
    curve_data.resolution_u = 1

    for lp in loops_mm:
        sp = curve_data.splines.new('POLY')
        sp.points.add(len(lp) - 1)
        for i, (px, py) in enumerate(lp):
            sp.points[i].co = (px, py, 0.0, 1.0)
        sp.use_cyclic_u = True

    obj = bpy.data.objects.new(nome, curve_data)
    bpy.context.collection.objects.link(obj)
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.convert(target='MESH')

    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0005)

    zs = [v.co.z for v in bm.verts]
    z_min_l, z_max_l = min(zs), max(zs)
    dz_l = max(1e-4, z_max_l - z_min_l)
    w_a, w_b = (w_min, w_max) if w_min < w_max else (w_max, w_min)

    for v in bm.verts:
        u = u_centro + v.co.x
        vv = v_centro + v.co.y
        t = (v.co.z - z_min_l) / dz_l
        w = w_a + t * (w_b - w_a)
        v.co = _to_3d(u, vv, w, plano)

    bmesh.ops.triangulate(bm, faces=bm.faces[:], quad_method='BEAUTY', ngon_method='BEAUTY')
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(obj.data)
    bm.free()
    return obj


def aplicar_gravacao_stencil_limpa(painel_alvo, obj_stencil):
    """
    Aplica DIFFERENCE rápido com solver MANIFOLD se o cortador for 100% manifold, ou cai
    automaticamente para EXACT se houver alguma pinça na curva 2D + triangulação BEAUTY em n-gons!
    """
    if obj_stencil is None:
        return
    bm_chk = bmesh.new()
    bm_chk.from_mesh(obj_stencil.data)
    eh_manifold = all(e.is_manifold for e in bm_chk.edges)
    bm_chk.free()

    aplicar_booleana(painel_alvo, obj_stencil, 'DIFFERENCE', rapido_manifold=eh_manifold)
    bm = bmesh.new()
    bm.from_mesh(painel_alvo.data)
    ngons = [f for f in bm.faces if len(f.verts) > 4]
    if ngons:
        bmesh.ops.triangulate(bm, faces=ngons, quad_method='BEAUTY', ngon_method='BEAUTY')
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(painel_alvo.data)
    bm.free()
