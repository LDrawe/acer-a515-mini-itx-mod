# ==============================================================================
# ACABAMENTO ESTÉTICO E DETALHES FUNCIONAIS DO GABINETE:
# - Linhas topográficas contínuas e suavizadas em TODAS as 6 faces (áreas sem mesh)
# - Ícones curvos suaves + "HDMI / 1.4" em fonte TrueType (traseira 11/TESTE_02 e topo 10/TESTE_03A)
# - Badge 100% PLANA (rente à parede) em 4 cores: fundo preto, borda cinza, barra vermelha e letras brancas
# - Chanfros externos 45° (2.0 mm) em todas as 12 arestas externas do gabinete
# ==============================================================================
import os
import bpy
import bmesh
import math
from config import (
    LARGURA_X, PROFUNDIDADE_Y, ALTURA_Z, ALTURA_PE, ESP_PAREDE,
    NOME_PROJETO, ESTILO_ARTE_EXTERNA,
    CHANFRO_BORDA_EXT, PROF_GRAVACAO_EXT, LARG_LINHA_TOPO,
    BADGE_X_CENTRO, BADGE_Z_CENTRO, BADGE_LARG_X, BADGE_ALT_Z,
    BADGE_PROF_CAV, BADGE_FOLGA,
    X_STEPDOWN, Z_STEPDOWN, X_SWITCH_TOPO_TRAS, Y_SWITCH_TOPO_TRAS,
    y_ext_tras, y_ext_frente,
    z_rj45_real, z_usbc_real, z_hdmi_real, z_usb3_real, z_sd_real,
    PITCH_LEDS_X,
)
from utils import (
    atribuir_cor, unir_objetos, aplicar_booleana,
)


# ==============================================================================
# 1. PRIMITIVAS CURVAS SUAVES E FONTE TRUETYPE 100% MANIFOLD
# ==============================================================================
def _carregar_fonte_ttf(nomes_preferidos):
    pasta_fontes = r"C:\Windows\Fonts"
    for nome in nomes_preferidos:
        caminho = os.path.join(pasta_fontes, nome)
        if os.path.exists(caminho):
            for f in bpy.data.fonts:
                if f.filepath and os.path.normcase(f.filepath) == os.path.normcase(caminho):
                    return f
            return bpy.data.fonts.load(caminho)
    return None


def _to_3d(u, v, w, plano):
    if plano == 'YZ':
        return (w, u, v)
    if plano == 'XZ':
        return (u, w, v)
    return (u, v, w)  # 'XY'


def _adicionar_faixa_polilinha_bm(bm, pts, fechada, largura, w_ini, w_fim, plano):
    """Cria uma fita 3D contínua e 100% manifold (sem auto-interseção!) ao longo de uma polilinha curva."""
    n = len(pts)
    if n < 2:
        return
    hw = largura / 2.0
    w_min, w_max = (w_ini, w_fim) if w_ini < w_fim else (w_fim, w_ini)

    esq_pts = []
    dir_pts = []
    for i in range(n):
        p_curr = pts[i]
        p_prev = pts[(i - 1) % n] if fechada else (pts[i - 1] if i > 0 else None)
        p_next = pts[(i + 1) % n] if fechada else (pts[i + 1] if i < n - 1 else None)

        n1 = n2 = None
        if p_prev is not None:
            du, dv = p_curr[0] - p_prev[0], p_curr[1] - p_prev[1]
            c = math.hypot(du, dv)
            if c > 1e-5:
                n1 = (-dv / c, du / c)
        if p_next is not None:
            du, dv = p_next[0] - p_curr[0], p_next[1] - p_curr[1]
            c = math.hypot(du, dv)
            if c > 1e-5:
                n2 = (-dv / c, du / c)

        if n1 is not None and n2 is not None:
            mx, my = n1[0] + n2[0], n1[1] + n2[1]
            mc = math.hypot(mx, my)
            if mc > 1e-4:
                mx, my = mx / mc, my / mc
                dot = max(0.55, mx * n1[0] + my * n1[1])
                escala = min(1.45, 1.0 / dot)
                nx, ny = mx * escala, my * escala
            else:
                nx, ny = n1
        elif n1 is not None:
            nx, ny = n1
        elif n2 is not None:
            nx, ny = n2
        else:
            nx, ny = (0.0, 1.0)

        esq_pts.append((p_curr[0] + nx * hw, p_curr[1] + ny * hw))
        dir_pts.append((p_curr[0] - nx * hw, p_curr[1] - ny * hw))

    lb = [bm.verts.new(_to_3d(u, v, w_min, plano)) for u, v in esq_pts]
    rb = [bm.verts.new(_to_3d(u, v, w_min, plano)) for u, v in dir_pts]
    lt = [bm.verts.new(_to_3d(u, v, w_max, plano)) for u, v in esq_pts]
    rt = [bm.verts.new(_to_3d(u, v, w_max, plano)) for u, v in dir_pts]

    num_quads = n if fechada else (n - 1)
    for i in range(num_quads):
        j = (i + 1) % n
        bm.faces.new([lb[i], rb[i], rb[j], lb[j]])
        bm.faces.new([lt[i], lt[j], rt[j], rt[i]])
        bm.faces.new([lb[i], lb[j], lt[j], lt[i]])
        bm.faces.new([rb[i], rt[i], rt[j], rb[j]])

    if not fechada:
        bm.faces.new([lb[0], lt[0], rt[0], rb[0]])
        bm.faces.new([lb[-1], rb[-1], rt[-1], lt[-1]])


def _adicionar_poligono_cheio_bm(bm, pts, w_ini, w_fim, plano):
    """Adiciona um prisma fechado (disco, seta, cápsula cheia) a partir de um contorno 2D convexo/simples."""
    if len(pts) < 3:
        return
    w_min, w_max = (w_ini, w_fim) if w_ini < w_fim else (w_fim, w_ini)
    vb = [bm.verts.new(_to_3d(u, v, w_min, plano)) for u, v in pts]
    vt = [bm.verts.new(_to_3d(u, v, w_max, plano)) for u, v in pts]
    bm.faces.new(vb[::-1])
    bm.faces.new(vt)
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new([vb[i], vb[j], vt[j], vt[i]])


def _pts_arco(cu, cv, r, ang_ini_deg, ang_fim_deg, n_seg=16):
    a0 = math.radians(ang_ini_deg)
    a1 = math.radians(ang_fim_deg)
    return [(cu + r * math.cos(a0 + (a1 - a0) * (i / float(n_seg))),
             cv + r * math.sin(a0 + (a1 - a0) * (i / float(n_seg)))) for i in range(n_seg + 1)]


def _pts_retangulo_arredondado(cu, cv, larg, alt, raio, n_canto=6):
    r = min(raio, larg / 2.0 - 0.05, alt / 2.0 - 0.05)
    hu, hv = larg / 2.0 - r, alt / 2.0 - r
    pts = []
    cantos = [
        (cu + hu, cv + hv, 0.0, 90.0),
        (cu - hu, cv + hv, 90.0, 180.0),
        (cu - hu, cv - hv, 180.0, 270.0),
        (cu + hu, cv - hv, 270.0, 360.0),
    ]
    for xc, yc, a0, a1 in cantos:
        for i in range(n_canto):
            ang = math.radians(a0 + (a1 - a0) * (i / float(n_canto)))
            pts.append((xc + r * math.cos(ang), yc + r * math.sin(ang)))
    return pts


def _pts_pilula(cu, cv, larg, alt, n_seg=12):
    """Contorno stadium/pílula 100% curvo (ideal para USB-C e contatos)."""
    if larg >= alt:
        r = alt / 2.0
        dx = max(0.0, (larg - alt) / 2.0)
        pts = _pts_arco(cu + dx, cv, r, -90.0, 90.0, n_seg)[:-1]
        pts += _pts_arco(cu - dx, cv, r, 90.0, 270.0, n_seg)[:-1]
    else:
        r = larg / 2.0
        dy = max(0.0, (alt - larg) / 2.0)
        pts = _pts_arco(cu, cv + dy, r, 0.0, 180.0, n_seg)[:-1]
        pts += _pts_arco(cu, cv - dy, r, 180.0, 360.0, n_seg)[:-1]
    return pts


def _criar_texto_ttf_obj(
    nome, texto, plano, u_centro, v_centro, w_min, w_max,
    alt_alvo_mm, escala_u=1.0, espelhar_u=False,
    fontes=('arialbd.ttf', 'segoeuib.ttf', 'bahnschrift.ttf'),
    espacamento=1.0, resolucao=6
):
    """Cria malha 3D 100% manifold a partir de fonte TrueType real com curvas suaves."""
    bpy.ops.object.text_add(location=(0.0, 0.0, 0.0))
    txt_obj = bpy.context.active_object
    txt_obj.name = nome
    fnt = _carregar_fonte_ttf(fontes)
    if fnt:
        txt_obj.data.font = fnt
    txt_obj.data.body = texto
    txt_obj.data.size = 10.0
    txt_obj.data.space_character = espacamento
    txt_obj.data.resolution_u = resolucao
    txt_obj.data.align_x = 'CENTER'
    txt_obj.data.align_y = 'CENTER'
    txt_obj.data.extrude = 0.5  # Extrusão temporária 1.0 total em Z (de -0.5 a +0.5)

    bpy.ops.object.select_all(action='DESELECT')
    txt_obj.select_set(True)
    bpy.context.view_layer.objects.active = txt_obj
    bpy.ops.object.convert(target='MESH')

    bm = bmesh.new()
    bm.from_mesh(txt_obj.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.002)

    xs = [v.co.x for v in bm.verts]
    ys = [v.co.y for v in bm.verts]
    zs = [v.co.z for v in bm.verts]
    h_atual = max(1e-4, max(ys) - min(ys))
    z_min_l, z_max_l = min(zs), max(zs)
    dz_l = max(1e-4, z_max_l - z_min_l)
    cx_l = (min(xs) + max(xs)) / 2.0
    cy_l = (min(ys) + max(ys)) / 2.0

    fator = alt_alvo_mm / h_atual
    sinal_u = -1.0 if espelhar_u else 1.0
    w_a, w_b = (w_min, w_max) if w_min < w_max else (w_max, w_min)

    for v in bm.verts:
        u = u_centro + sinal_u * (v.co.x - cx_l) * fator * escala_u
        vv = v_centro + (v.co.y - cy_l) * fator
        t = (v.co.z - z_min_l) / dz_l
        w = w_a + t * (w_b - w_a)
        v.co = _to_3d(u, vv, w, plano)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(txt_obj.data)
    bm.free()
    return txt_obj


# ==============================================================================
# 2. LINHAS TOPOGRÁFICAS CONTÍNUAS E SUAVIZADAS EM TODAS AS 6 FACES
# ==============================================================================
def _suavizar_polilinha(pts, fechada, iteracoes=2):
    """Suavização Laplaciana suave preservando extremidades abertas -> curvas orgânicas fluidas."""
    atual = list(pts)
    n = len(atual)
    if n < 3:
        return atual
    for _ in range(iteracoes):
        novo = list(atual)
        ini = 0 if fechada else 1
        fim = n if fechada else (n - 1)
        for i in range(ini, fim):
            p0 = atual[(i - 1) % n]
            p1 = atual[i]
            p2 = atual[(i + 1) % n]
            novo[i] = (0.25 * p0[0] + 0.50 * p1[0] + 0.25 * p2[0],
                       0.25 * p0[1] + 0.50 * p1[1] + 0.25 * p2[1])
        atual = novo
    return atual


def _encadear_segmentos_em_polilinhas(segs, tol=1e-3):
    if not segs:
        return []

    def _chave(p):
        return (round(p[0] / tol), round(p[1] / tol))

    adj = {}
    usados = [False] * len(segs)
    for idx, (u1, v1, u2, v2) in enumerate(segs):
        k1, k2 = _chave((u1, v1)), _chave((u2, v2))
        if k1 == k2:
            usados[idx] = True
            continue
        adj.setdefault(k1, []).append((idx, (u1, v1), (u2, v2)))
        adj.setdefault(k2, []).append((idx, (u2, v2), (u1, v1)))

    polilinhas = []
    for i in range(len(segs)):
        if usados[i]:
            continue
        usados[i] = True
        u1, v1, u2, v2 = segs[i]
        pts = [(u1, v1), (u2, v2)]

        while True:
            k_fim = _chave(pts[-1])
            achou = False
            for idx, _, p_next in adj.get(k_fim, []):
                if not usados[idx]:
                    usados[idx] = True
                    pts.append(p_next)
                    achou = True
                    break
            if not achou:
                break

        while True:
            k_ini = _chave(pts[0])
            achou = False
            for idx, _, p_prev in adj.get(k_ini, []):
                if not usados[idx]:
                    usados[idx] = True
                    pts.insert(0, p_prev)
                    achou = True
                    break
            if not achou:
                break

        fechada = len(pts) >= 4 and _chave(pts[0]) == _chave(pts[-1])
        if fechada:
            pts = pts[:-1]
        if len(pts) >= 2:
            pts_suaves = _suavizar_polilinha(pts, fechada, iteracoes=2)
            polilinhas.append((pts_suaves, fechada))
    return polilinhas


def _ponto_em_exclusoes(u, v, exclusoes):
    for eu1, eu2, ev1, ev2 in exclusoes:
        if eu1 <= u <= eu2 and ev1 <= v <= ev2:
            return True
    return False


def _extrair_contornos_marching_squares(func_campo, u_min, u_max, v_min, v_max, passo, niveis, exclusoes=None):
    exclusoes = exclusoes or []
    nu = max(4, int(round((u_max - u_min) / passo)))
    nv = max(4, int(round((v_max - v_min) / passo)))
    du = (u_max - u_min) / float(nu)
    dv = (v_max - v_min) / float(nv)

    grid = [
        [func_campo(u_min + iu * du, v_min + iv * dv) for iv in range(nv + 1)]
        for iu in range(nu + 1)
    ]

    segs = []
    for nivel in niveis:
        for iu in range(nu):
            u0 = u_min + iu * du
            u1 = u0 + du
            for iv in range(nv):
                v0 = v_min + iv * dv
                v1 = v0 + dv

                f00 = grid[iu][iv] - nivel
                f10 = grid[iu + 1][iv] - nivel
                f11 = grid[iu + 1][iv + 1] - nivel
                f01 = grid[iu][iv + 1] - nivel

                pts = []
                if (f00 < 0.0) != (f10 < 0.0):
                    t = f00 / (f00 - f10)
                    pts.append((u0 + t * du, v0))
                if (f10 < 0.0) != (f11 < 0.0):
                    t = f10 / (f10 - f11)
                    pts.append((u1, v0 + t * dv))
                if (f11 < 0.0) != (f01 < 0.0):
                    t = f11 / (f11 - f01)
                    pts.append((u1 - t * du, v1))
                if (f01 < 0.0) != (f00 < 0.0):
                    t = f01 / (f01 - f00)
                    pts.append((u0, v1 - t * dv))

                pares = [(pts[0], pts[1])] if len(pts) == 2 else (
                    [(pts[0], pts[1]), (pts[2], pts[3])] if len(pts) == 4 else []
                )
                for p1, p2 in pares:
                    um, vm = (p1[0] + p2[0]) / 2.0, (p1[1] + p2[1]) / 2.0
                    if not (_ponto_em_exclusoes(p1[0], p1[1], exclusoes)
                            or _ponto_em_exclusoes(p2[0], p2[1], exclusoes)
                            or _ponto_em_exclusoes(um, vm, exclusoes)):
                        segs.append((p1[0], p1[1], p2[0], p2[1]))
    return segs


def _criar_objeto_topografia_fitas(nome, segmentos, largura, plano, w_face_ext, dir_para_dentro, prof=PROF_GRAVACAO_EXT):
    polilinhas = _encadear_segmentos_em_polilinhas(segmentos)
    if not polilinhas:
        return None
    w_fora = w_face_ext - dir_para_dentro * 0.45
    w_dentro = w_face_ext + dir_para_dentro * prof

    bm = bmesh.new()
    for pts, fechada in polilinhas:
        _adicionar_faixa_polilinha_bm(bm, pts, fechada, largura, w_fora, w_dentro, plano)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(nome + "_Mesh")
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(nome, mesh)
    bpy.context.collection.objects.link(obj)
    return obj


def _campo_lat(y, z):
    p1 = 1.05 * math.exp(-(((y - 58.0) / 72.0) ** 2 + ((z - 154.0) / 56.0) ** 2))
    p2 = 0.92 * math.exp(-(((y + 62.0) / 68.0) ** 2 + ((z - 134.0) / 62.0) ** 2))
    p3 = 0.78 * math.exp(-(((y - 12.0) / 86.0) ** 2 + ((z - 62.0) / 48.0) ** 2))
    return p1 + p2 + p3 + 0.08 * math.sin(y * 0.032 + z * 0.025)


def _campo_ft(x, z):
    p1 = 0.98 * math.exp(-(((x - 36.0) / 42.0) ** 2 + ((z - 188.0) / 48.0) ** 2))
    p2 = 0.92 * math.exp(-(((x + 42.0) / 44.0) ** 2 + ((z - 52.0) / 46.0) ** 2))
    p3 = 0.68 * math.exp(-(((x + 12.0) / 55.0) ** 2 + ((z - 135.0) / 42.0) ** 2))
    return p1 + p2 + p3 + 0.07 * math.sin(x * 0.04 + z * 0.03)


def _campo_tb(x, y):
    p1 = 1.02 * math.exp(-(((x - 28.0) / 46.0) ** 2 + ((y - 95.0) / 65.0) ** 2))
    p2 = 0.95 * math.exp(-(((x + 32.0) / 44.0) ** 2 + ((y + 85.0) / 68.0) ** 2))
    p3 = 0.75 * math.exp(-(((x - 8.0) / 52.0) ** 2 + ((y + 10.0) / 58.0) ** 2))
    return p1 + p2 + p3 + 0.07 * math.sin(x * 0.045 + y * 0.028)


def aplicar_topografia_paineis(paineis_dict):
    """Aplica linhas topográficas orgânicas suaves (0.6 mm) em TODAS as 6 faces do gabinete (fora dos meshes!)."""
    x_ext_esq = -LARGURA_X / 2.0  # -70.0
    x_ext_dir =  LARGURA_X / 2.0  # +70.0
    z_ext_base = ALTURA_PE        #  14.0
    z_ext_topo = ALTURA_PE + ALTURA_Z  # 230.0

    niveis_7 = [0.20, 0.34, 0.48, 0.62, 0.76, 0.90, 1.04]
    niveis_6 = [0.18, 0.34, 0.50, 0.66, 0.82, 0.98]

    def _aplicar(cod, func, u1, u2, v1, v2, passo, niveis, excs, plano, w_ext, dir_in):
        segs = _extrair_contornos_marching_squares(func, u1, u2, v1, v2, passo=passo, niveis=niveis, exclusoes=excs)
        grav = _criar_objeto_topografia_fitas(
            f"Topo_Grav_{cod}", segs, LARG_LINHA_TOPO, plano, w_ext, dir_in, prof=PROF_GRAVACAO_EXT
        )
        if grav:
            aplicar_booleana(paineis_dict[cod], grav, 'DIFFERENCE', rapido_manifold=True)

    # 1. LATERAL ESQUERDA (05A..05D — 100% lisa!)
    for cod, y1, y2, z1, z2 in [
        ("05A", -143.0,  -1.0,  23.0, 121.0),
        ("05B",    1.0, 143.0,  23.0, 121.0),
        ("05C", -143.0,  -1.0, 123.0, 221.0),
        ("05D",    1.0, 143.0, 123.0, 221.0),
    ]:
        _aplicar(cod, _campo_lat, y1, y2, z1, z2, 7.5, niveis_7, [], 'YZ', x_ext_esq, +1.0)

    # 2. LATERAL DIREITA (06A..06D — todas as áreas lisas ao redor dos meshes e parafusos da fonte!)
    _aplicar("06A", _campo_lat, -143.0, -1.0, 23.0, 121.0, 7.5, niveis_7,
             [(-132.0, -10.0, 66.0, 112.0)], 'YZ', x_ext_dir, -1.0)
    _aplicar("06B", _campo_lat,    1.0, 143.0, 23.0, 121.0, 7.5, niveis_7,
             [(40.0, 138.0, 41.0, 115.0)], 'YZ', x_ext_dir, -1.0)  # Protege mesh + 4 parafusos da fonte
    _aplicar("06C", _campo_lat, -143.0, -1.0, 123.0, 221.0, 7.5, niveis_7,
             [(-130.0, -10.0, 132.0, 210.0)], 'YZ', x_ext_dir, -1.0)
    _aplicar("06D", _campo_lat,    1.0, 143.0, 123.0, 221.0, 7.5, niveis_7,
             [(10.0, 132.0, 132.0, 210.0)], 'YZ', x_ext_dir, -1.0)

    # 3. FRENTE (03A e 03B — faixas lisas fora dos 2 meshes, da badge em 03A e do Step-Down em 03B!)
    exc_badge_03a = (
        BADGE_X_CENTRO - (BADGE_LARG_X / 2.0) - 4.0,
        BADGE_X_CENTRO + (BADGE_LARG_X / 2.0) + 4.0,
        BADGE_Z_CENTRO - (BADGE_ALT_Z / 2.0) - 4.0,
        BADGE_Z_CENTRO + (BADGE_ALT_Z / 2.0) + 4.0,
    )
    _aplicar("03A", _campo_ft, -66.0, 66.0, 22.0, 121.0, 6.5, niveis_6,
             [(-56.0, 56.0, 40.0, 114.0), exc_badge_03a], 'XZ', y_ext_frente, +1.0)
    _aplicar("03B", _campo_ft, -66.0, 66.0, 123.0, 222.0, 6.5, niveis_6,
             [(-56.0, 56.0, 168.0, 210.0), (-39.0, 39.0, 130.0, 166.0)], 'XZ', y_ext_frente, +1.0)

    # 4. TRASEIRA (04A e 04B — faixas lisas fora dos meshes, do espelho I/O 11 e da janela AC da fonte!)
    _aplicar("04A", _campo_ft, -66.0, 66.0, 22.0, 121.0, 6.5, niveis_6,
             [(-66.0, -43.0, 35.0, 122.0), (-42.0, 24.0, 32.0, 114.0), (28.0, 68.0, 48.0, 106.0)],
             'XZ', y_ext_tras, -1.0)
    _aplicar("04B", _campo_ft, -66.0, 66.0, 123.0, 222.0, 6.5, niveis_6,
             [(-66.0, -43.0, 122.0, 160.0), (-42.0, 58.0, 132.0, 212.0)],
             'XZ', y_ext_tras, -1.0)

    # 5. TOPO (02A e 02B — áreas lisas fora das fans, radiador, módulo slide-in 10 e switch traseiro!)
    _aplicar("02A", _campo_tb, -66.0, 66.0, -148.0, -2.0, 7.0, niveis_6,
             [(-68.0, 70.0, -148.0, -120.0), (-62.0, 53.0, -118.0, -5.0)],
             'XY', z_ext_topo, -1.0)
    _aplicar("02B", _campo_tb, -66.0, 66.0, 2.0, 148.0, 7.0, niveis_6,
             [(-53.0, 53.0, 5.0, 119.0),
              (X_SWITCH_TOPO_TRAS - 20.0, X_SWITCH_TOPO_TRAS + 20.0, Y_SWITCH_TOPO_TRAS - 12.0, Y_SWITCH_TOPO_TRAS + 12.0)],
             'XY', z_ext_topo, -1.0)

    # 6. BASE / EMBAIXO (01A e 01B — áreas lisas fora das fans e das 4 posições dos pezinhos 08A..D!)
    _aplicar("01A", _campo_tb, -66.0, 66.0, -148.0, -2.0, 7.0, niveis_6,
             [(-53.0, 53.0, -119.0, -5.0), (-68.0, -44.0, -146.0, -104.0), (44.0, 68.0, -146.0, -104.0)],
             'XY', z_ext_base, +1.0)
    _aplicar("01B", _campo_tb, -66.0, 66.0, 2.0, 148.0, 7.0, niveis_6,
             [(-53.0, 53.0, 5.0, 119.0), (-68.0, -44.0, 104.0, 146.0), (44.0, 68.0, 104.0, 146.0)],
             'XY', z_ext_base, +1.0)


# ==============================================================================
# 2B. GRAVAÇÃO DO NOME DO PROJETO ("EMP Mk1") E ARTE TEMÁTICA GTA VI (VICE CITY!)
# ==============================================================================
def gravar_nome_projeto_frontal(painel_03a):
    """Grava 'EMP Mk1' em baixo-relevo (0.6 mm) no canto inferior esquerdo de 03A, espelhando a badge!"""
    w_fora = y_ext_frente - 0.45
    w_dentro = y_ext_frente + PROF_GRAVACAO_EXT
    txt_nome = _criar_texto_ttf_obj(
        "Nome_Projeto_Frontal", NOME_PROJETO, 'XZ', -34.0, BADGE_Z_CENTRO,
        w_fora, w_dentro,
        alt_alvo_mm=6.2, escala_u=1.08, espelhar_u=False,
        fontes=('segoeuib.ttf', 'arialbd.ttf'),
        espacamento=1.08, resolucao=6
    )
    aplicar_booleana(painel_03a, txt_nome, 'DIFFERENCE')


def _adicionar_folha_palmeira_bm(bm, y_copa, z_copa, comp, ang_deg, curvatura, largura, w_fora, w_dentro):
    """Cria uma folha de palmeira suavemente arqueada (curva quadrática) em BMesh."""
    a = math.radians(ang_deg)
    ca, sa = math.cos(a), math.sin(a)
    pts = []
    n_seg = 10
    for i in range(n_seg + 1):
        t = i / float(n_seg)
        u_loc = comp * t
        v_loc = curvatura * (t ** 1.75) * comp
        # Rotacionar e deslocar
        py = y_copa + u_loc * ca - v_loc * sa
        pz = z_copa + u_loc * sa + v_loc * ca
        pts.append((py, pz))
    _adicionar_faixa_polilinha_bm(bm, pts, False, largura, w_fora, w_dentro, 'YZ')


def aplicar_arte_gta6_lateral(paineis_dict):
    """
    Arte temática GTA VI — Vice City Sunset Edition em baixo-relevo (0.6 mm) na lateral esquerda inteira (05A..05D):
    - Sol retrô listrado (estilo Vice City) cruzando suavemente os painéis superiores 05C/05D
    - Monograma 'VI' imponente em fonte geométrica bold no centro do sol
    - Duas palmeiras inclinadas com troncos curvos e folhas arqueadas (esq. em 05B->05D e dir. em 05A->05C)
    - Linha de horizonte estilizada + assinatura 'VICE // EMP Mk1' na base (05A/05B)
    """
    x_ext_esq = -LARGURA_X / 2.0  # -70.0 mm
    w_fora = x_ext_esq - 0.45
    w_dentro = x_ext_esq + PROF_GRAVACAO_EXT

    # Construir toda a geometria da arte globalmente em (Y, Z) e cortar cada um dos 4 quadrantes (05A..05D)
    # garantindo alinhamento milimétrico nas juntas Y = 0 e Z = 122!
    def _criar_arte_global_gta6():
        bm = bmesh.new()

        # 1. SOL RETRÔ VICE CITY (centrado em Y = +6.0, Z = 148.0, raio R = 52 mm)
        yc_sol, zc_sol, r_sol = 6.0, 148.0, 52.0
        # Arco superior contínuo do sol (de 0° a 180°) + borda circular limpa
        pts_sol_arco = _pts_arco(yc_sol, zc_sol, r_sol, -10.0, 190.0, n_seg=40)
        _adicionar_faixa_polilinha_bm(bm, pts_sol_arco, False, 2.2, w_fora, w_dentro, 'YZ')

        # 6 faixas horizontais de pôr-do-sol dentro da metade inferior do sol (espessura crescente!)
        for dz_f, esp_f in [
            (-4.0, 1.5), (-13.0, 1.8), (-22.0, 2.2), (-31.0, 2.6), (-40.0, 3.0), (-47.5, 3.2)
        ]:
            if abs(dz_f) < r_sol - 2.0:
                dy_lim = math.sqrt(max(0.0, r_sol ** 2 - dz_f ** 2)) - 1.5
                _adicionar_faixa_polilinha_bm(
                    bm,
                    [(yc_sol - dy_lim, zc_sol + dz_f), (yc_sol + dy_lim, zc_sol + dz_f)],
                    False, esp_f, w_fora, w_dentro, 'YZ'
                )

        # 2. PALMEIRA ALTA À ESQUERDA (olhando de fora = +Y: nasce em Y=+116, Z=36 -> copa em Y=+76, Z=168!)
        pts_tronco_esq = [
            (118.0 - 42.0 * (t ** 1.35), 34.0 + 134.0 * t)
            for t in [i / 14.0 for i in range(15)]
        ]
        _adicionar_faixa_polilinha_bm(bm, pts_tronco_esq, False, 4.4, w_fora, w_dentro, 'YZ')
        yc1, zc1 = pts_tronco_esq[-1]
        for comp_f, ang_f, curv_f in [
            (48.0,  15.0, -0.35), (54.0,  48.0, -0.30), (42.0,  92.0, -0.25),
            (52.0, 145.0,  0.32), (48.0, 185.0,  0.34), (40.0, 218.0,  0.26),
        ]:
            _adicionar_folha_palmeira_bm(bm, yc1, zc1, comp_f, ang_f, curv_f, 2.4, w_fora, w_dentro)

        # 3. PALMEIRA MÉDIA À DIREITA (olhando de fora = -Y: nasce em Y=-116, Z=34 -> copa em Y=-78, Z=140!)
        pts_tronco_dir = [
            (-116.0 + 38.0 * (t ** 1.30), 34.0 + 106.0 * t)
            for t in [i / 12.0 for i in range(13)]
        ]
        _adicionar_faixa_polilinha_bm(bm, pts_tronco_dir, False, 3.8, w_fora, w_dentro, 'YZ')
        yc2, zc2 = pts_tronco_dir[-1]
        for comp_f, ang_f, curv_f in [
            (42.0,  -8.0, -0.32), (46.0,  34.0, -0.30), (38.0,  82.0, -0.22),
            (44.0, 138.0,  0.30), (40.0, 178.0,  0.32), (34.0, 212.0,  0.24),
        ]:
            _adicionar_folha_palmeira_bm(bm, yc2, zc2, comp_f, ang_f, curv_f, 2.1, w_fora, w_dentro)

        # 4. LINHAS DE HORIZONTE VICE CITY (embaixo das palmeiras, Z = 62 e Z = 54 mm)
        _adicionar_faixa_polilinha_bm(bm, [(-132.0, 62.0), (132.0, 62.0)], False, 2.0, w_fora, w_dentro, 'YZ')
        _adicionar_faixa_polilinha_bm(bm, [(-104.0, 54.0), (104.0, 54.0)], False, 1.3, w_fora, w_dentro, 'YZ')

        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        mesh_g = bpy.data.meshes.new("Arte_GTA6_Vetores_Mesh")
        bm.to_mesh(mesh_g)
        bm.free()
        obj_g = bpy.data.objects.new("Arte_GTA6_Vetores", mesh_g)
        bpy.context.collection.objects.link(obj_g)

        # 5. MONOGRAMA 'VI' IMPONENTE + SUBTÍTULO 'VICE // EMP Mk1' (espelhado em Y p/ leitura normal de fora!)
        txt_vi = _criar_texto_ttf_obj(
            "GTA6_VI_Monograma", "VI", 'YZ', yc_sol, 146.0, w_fora, w_dentro,
            alt_alvo_mm=56.0, escala_u=1.12, espelhar_u=True,
            fontes=('arialbd.ttf', 'segoeuib.ttf'),
            espacamento=1.06, resolucao=6
        )
        txt_sub = _criar_texto_ttf_obj(
            "GTA6_Subtitulo", f"VICE  //  {NOME_PROJETO}", 'YZ', 0.0, 38.0, w_fora, w_dentro,
            alt_alvo_mm=7.5, escala_u=1.10, espelhar_u=True,
            fontes=('segoeuib.ttf', 'arialbd.ttf'),
            espacamento=1.18, resolucao=6
        )
        return [obj_g, txt_vi, txt_sub]

    pecas_arte = _criar_arte_global_gta6()
    for cod in ["05A", "05B", "05C", "05D"]:
        for peca_src in pecas_arte:
            cp = peca_src.copy()
            cp.data = peca_src.data.copy()
            bpy.context.collection.objects.link(cp)
            aplicar_booleana(paineis_dict[cod], cp, 'DIFFERENCE')

    for peca_src in pecas_arte:
        bpy.data.objects.remove(peca_src, do_unlink=True)


def aplicar_arte_externa_gabinete(paineis_dict):
    """Aplica a gravação do nome do projeto (EMP Mk1) na frente + o estilo de arte configurado em config.py."""
    gravar_nome_projeto_frontal(paineis_dict["03A"])
    if ESTILO_ARTE_EXTERNA == "GTA6":
        aplicar_arte_gta6_lateral(paineis_dict)
    elif ESTILO_ARTE_EXTERNA == "TOPOGRAFIA":
        aplicar_topografia_paineis(paineis_dict)


# ==============================================================================
# 3. ÍCONES CURVOS SUAVES E "HDMI / 1.4" EM FONTE TRUETYPE REAL
# ==============================================================================
def _adicionar_tridente_usb_bm(bm, cu, cv, escala, horizontal, w_fora, w_dentro, plano, esp=0.75):
    """Desenha um tridente USB elegante com bolinha na base, ramos curvos suaves e ponta de seta."""
    def _tr(lu, lv):
        if horizontal:
            return (cu + lu * escala, cv + lv * escala)
        return (cu + lv * escala, cv + lu * escala)

    # Haste principal + bolinha redonda na base + ponta triangular
    _adicionar_faixa_polilinha_bm(bm, [_tr(-2.4, 0.0), _tr(2.0, 0.0)], False, esp, w_fora, w_dentro, plano)
    cx_b, cy_b = _tr(-2.5, 0.0)
    _adicionar_poligono_cheio_bm(bm, _pts_arco(cx_b, cy_b, 0.72 * escala, 0.0, 360.0, 14)[:-1], w_fora, w_dentro, plano)
    _adicionar_poligono_cheio_bm(bm, [_tr(2.8, 0.0), _tr(1.7, 0.72), _tr(1.7, -0.72)], w_fora, w_dentro, plano)

    # Ramo curvo superior (com bolinha na ponta)
    pts_sup = [_tr(-1.2, 0.0), _tr(-0.7, 0.65), _tr(-0.1, 1.15), _tr(0.75, 1.25)]
    _adicionar_faixa_polilinha_bm(bm, _suavizar_polilinha(pts_sup, False, 2), False, esp * 0.9, w_fora, w_dentro, plano)
    cx_s, cy_s = _tr(0.95, 1.25)
    _adicionar_poligono_cheio_bm(bm, _pts_arco(cx_s, cy_s, 0.48 * escala, 0.0, 360.0, 12)[:-1], w_fora, w_dentro, plano)

    # Ramo curvo inferior (com quadradinho arredondado na ponta)
    pts_inf = [_tr(-0.5, 0.0), _tr(0.0, -0.65), _tr(0.55, -1.15), _tr(1.25, -1.25)]
    _adicionar_faixa_polilinha_bm(bm, _suavizar_polilinha(pts_inf, False, 2), False, esp * 0.9, w_fora, w_dentro, plano)
    cx_i, cy_i = _tr(1.45, -1.25)
    _adicionar_poligono_cheio_bm(bm, _pts_retangulo_arredondado(cx_i, cy_i, 0.9 * escala, 0.9 * escala, 0.22 * escala, 4), w_fora, w_dentro, plano)


def gravar_icones_espelho_traseiro(espelho_obj):
    """
    Grava ícones curvos suaves (0.6 mm) na face traseira (+Y = 152.0 mm, tanto em 11 quanto em TESTE_02):
    - RJ45: ícone de rede arredondado compacto
    - USB-C: cápsula stadium 100% curva (sem overlap com HDMI!)
    - HDMI 1.4: EM PÉ (orientação normal de leitura!), "HDMI" em cima e "1.4" embaixo em fonte TrueType bold!
    - USB 3.0: "SS" itálico suave + tridente USB curvo
    - SD Card: cartão chanfrado com cantos arredondados e 3 contatos em pílula
    """
    w_fora = y_ext_tras + 0.45
    w_dentro = y_ext_tras - PROF_GRAVACAO_EXT

    bm = bmesh.new()

    # 1. RJ45 (rede compacta com nós arredondados, em X = -48.6, Z = 146.0)
    xr, zr = -48.6, z_rj45_real
    _adicionar_faixa_polilinha_bm(bm, _pts_retangulo_arredondado(xr, zr + 2.3, 2.0, 1.6, 0.4, 4), True, 0.65, w_fora, w_dentro, 'XZ')
    _adicionar_faixa_polilinha_bm(bm, [(xr, zr + 1.5), (xr, zr + 0.1)], False, 0.65, w_fora, w_dentro, 'XZ')
    _adicionar_faixa_polilinha_bm(bm, [(xr - 1.5, zr - 1.0), (xr - 1.5, zr + 0.1), (xr + 1.5, zr + 0.1), (xr + 1.5, zr - 1.0)],
                                  False, 0.65, w_fora, w_dentro, 'XZ')
    _adicionar_faixa_polilinha_bm(bm, _pts_retangulo_arredondado(xr - 1.5, zr - 1.9, 1.8, 1.5, 0.4, 4), True, 0.65, w_fora, w_dentro, 'XZ')
    _adicionar_faixa_polilinha_bm(bm, _pts_retangulo_arredondado(xr + 1.5, zr - 1.9, 1.8, 1.5, 0.4, 4), True, 0.65, w_fora, w_dentro, 'XZ')

    # 2. USB-C: silhueta cápsula/stadium 100% curva + lingueta interna arredondada (em X = -51.4, Z = 130.5)
    xc, zc = -51.4, z_usbc_real
    _adicionar_faixa_polilinha_bm(bm, _pts_pilula(xc, zc, 2.6, 6.2, n_seg=12), True, 0.75, w_fora, w_dentro, 'XZ')
    _adicionar_poligono_cheio_bm(bm, _pts_pilula(xc, zc, 0.85, 3.6, n_seg=8), w_fora, w_dentro, 'XZ')

    # 3. USB 3.0: tridente USB curvo abaixo do "SS" (em X = -51.2, Z = 91.5)
    _adicionar_tridente_usb_bm(bm, -51.2, z_usb3_real - 2.4, escala=1.15, horizontal=True,
                               w_fora=w_fora, w_dentro=w_dentro, plano='XZ', esp=0.70)

    # 4. SD Card: cartão chanfrado com cantos arredondados e 3 contatos suaves (em X = -51.4, Z = 69.3)
    xs, zs = -51.4, z_sd_real
    pts_sd = [
        (xs - 2.3, zs - 3.6), (xs + 2.3, zs - 3.6),
        (xs + 2.7, zs - 3.2), (xs + 2.7, zs + 1.8),
        (xs + 0.9, zs + 3.6), (xs - 2.3, zs + 3.6),
        (xs - 2.7, zs + 3.2), (xs - 2.7, zs - 3.2),
    ]
    _adicionar_faixa_polilinha_bm(bm, pts_sd, True, 0.72, w_fora, w_dentro, 'XZ')
    for dx_c, h_c in [(-1.25, 1.8), (0.0, 1.8), (1.25, 1.2)]:
        _adicionar_poligono_cheio_bm(bm, _pts_pilula(xs + dx_c, zs + 1.4, 0.65, h_c, n_seg=6), w_fora, w_dentro, 'XZ')

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh_ic = bpy.data.meshes.new("Icones_Tras_Curvos_Mesh")
    bm.to_mesh(mesh_ic)
    bm.free()
    obj_ic = bpy.data.objects.new("Icones_Tras_Curvos", mesh_ic)
    bpy.context.collection.objects.link(obj_ic)

    # Textos TrueType suaves (espelhados em X para leitura normal olhando de trás +Y -> -Y!):
    # - HDMI em orientação normal horizontal + 1.4 embaixo (compacto ao lado da porta HDMI!)
    txt_hdmi = _criar_texto_ttf_obj(
        "Txt_HDMI_Tras", "HDMI", 'XZ', -51.4, z_hdmi_real + 1.45, w_dentro, w_fora,
        alt_alvo_mm=2.0, escala_u=1.12, espelhar_u=True, fontes=('arialbd.ttf', 'bahnschrift.ttf'),
        espacamento=1.06, resolucao=6
    )
    txt_v14 = _criar_texto_ttf_obj(
        "Txt_14_Tras", "1.4", 'XZ', -51.4, z_hdmi_real - 1.45, w_dentro, w_fora,
        alt_alvo_mm=1.75, escala_u=1.04, espelhar_u=True, fontes=('arialbd.ttf', 'bahnschrift.ttf'),
        espacamento=1.04, resolucao=6
    )
    txt_ss = _criar_texto_ttf_obj(
        "Txt_SS_Tras", "SS", 'XZ', -51.2, z_usb3_real + 2.6, w_dentro, w_fora,
        alt_alvo_mm=2.4, escala_u=1.05, espelhar_u=True, fontes=('arialbi.ttf', 'segoeuiz.ttf'),
        espacamento=1.0, resolucao=6
    )

    ferr = unir_objetos([obj_ic, txt_hdmi, txt_v14, txt_ss])
    aplicar_booleana(espelho_obj, ferr, 'DIFFERENCE')


def gravar_icones_modulo_topo(
    painel_alvo, x_bot, c_p2_x, c_usb1_x, c_usb2_x, x_centro_leds,
    y_ref_io, z_face_ext_topo, dir_ext_para_int
):
    """
    Grava ícones curvos suaves (0.6 mm) na face externa do módulo superior (10 e TESTE_03A):
    - SEM ícone no botão Power (a pedido do usuário!)
    - P2: fone de ouvido curvo suave
    - USB 2.0 (2x): tridentes USB curvos suaves
    - LED esquerdo: lâmpada acesa curva com raios
    - LED direito: bateria arredondada com raio suave no meio
    """
    w_fora = z_face_ext_topo - dir_ext_para_int * 0.45
    w_dentro = z_face_ext_topo + dir_ext_para_int * PROF_GRAVACAO_EXT

    bm = bmesh.new()
    y_ico = y_ref_io - 6.0

    # 1. P2: fone de ouvido com arco circular 20 segmentos + conchas em pílula arredondada
    _adicionar_faixa_polilinha_bm(bm, _pts_arco(c_p2_x, y_ico - 0.1, 2.25, 0.0, 180.0, 20),
                                  False, 0.72, w_fora, w_dentro, 'XY')
    _adicionar_poligono_cheio_bm(bm, _pts_pilula(c_p2_x - 2.15, y_ico - 1.15, 1.05, 2.35, 8), w_fora, w_dentro, 'XY')
    _adicionar_poligono_cheio_bm(bm, _pts_pilula(c_p2_x + 2.15, y_ico - 1.15, 1.05, 2.35, 8), w_fora, w_dentro, 'XY')

    # 2. USB 2.0 (2x): tridentes USB curvos elegantes
    for cx_u in [c_usb1_x, c_usb2_x]:
        _adicionar_tridente_usb_bm(bm, cx_u, y_ico, escala=1.22, horizontal=True,
                                   w_fora=w_fora, w_dentro=w_dentro, plano='XY', esp=0.72)

    # 3. LED Esquerdo: lâmpada acesa curva (bulbo circular 20 segs + base arredondada + 5 raios de luz)
    xl = x_centro_leds - (PITCH_LEDS_X / 2.0)
    yl = y_ref_io - 5.2
    _adicionar_faixa_polilinha_bm(bm, _pts_arco(xl, yl + 0.65, 1.45, -55.0, 235.0, 18),
                                  False, 0.72, w_fora, w_dentro, 'XY')
    _adicionar_poligono_cheio_bm(bm, _pts_pilula(xl, yl - 0.95, 1.65, 0.72, 6), w_fora, w_dentro, 'XY')
    _adicionar_poligono_cheio_bm(bm, _pts_pilula(xl, yl - 1.85, 1.15, 0.65, 6), w_fora, w_dentro, 'XY')
    for ang_deg in [20.0, 55.0, 90.0, 125.0, 160.0]:
        a = math.radians(ang_deg)
        p1 = (xl + 2.15 * math.cos(a), yl + 0.65 + 2.15 * math.sin(a))
        p2 = (xl + 2.95 * math.cos(a), yl + 0.65 + 2.95 * math.sin(a))
        _adicionar_faixa_polilinha_bm(bm, [p1, p2], False, 0.62, w_fora, w_dentro, 'XY')

    # 4. LED Direito: bateria com cantos arredondados + polo + raio centralizado
    xb = x_centro_leds + (PITCH_LEDS_X / 2.0)
    yb = y_ref_io - 5.2
    _adicionar_faixa_polilinha_bm(bm, _pts_retangulo_arredondado(xb, yb - 0.1, 3.2, 4.4, 0.55, 5),
                                  True, 0.68, w_fora, w_dentro, 'XY')
    _adicionar_poligono_cheio_bm(bm, _pts_pilula(xb, yb + 2.55, 1.45, 0.65, 6), w_fora, w_dentro, 'XY')
    # Raio limpo dentro da bateria
    pts_raio = [(xb + 0.45, yb + 1.35), (xb - 0.55, yb + 0.05), (xb + 0.55, yb - 0.05), (xb - 0.45, yb - 1.35)]
    _adicionar_faixa_polilinha_bm(bm, pts_raio, False, 0.62, w_fora, w_dentro, 'XY')

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh_tp = bpy.data.meshes.new("Icones_Topo_Curvos_Mesh")
    bm.to_mesh(mesh_tp)
    bm.free()
    obj_tp = bpy.data.objects.new("Icones_Topo_Curvos", mesh_tp)
    bpy.context.collection.objects.link(obj_tp)
    aplicar_booleana(painel_alvo, obj_tp, 'DIFFERENCE')


# ==============================================================================
# 4. BADGE 100% PLANA (RENTE À FRENTE 03A, CANTO INFERIOR DIREITO) EM 4 CORES:
#    - 19A_Badge_Fundo_Preto (preto fosco, encaixe press-fit na cavidade 2.0 mm)
#    - 19B_Badge_Borda_Cinza (moldura cinza plana rente a Y = -152.0 mm)
#    - 19C_Badge_Barrinha_Vermelha (barrinha vermelha plana rente a Y = -152.0 mm)
#    - 19D_Badge_Texto_Branco ("Made by: / Eduardo Portilho" em TrueType branco plano!)
# ==============================================================================
def criar_badge_assinatura_e_cavidade(painel_03a):
    y_ext = y_ext_frente  # -152.0 mm (plano exato da face frontal externa!)
    r_canto = 2.0
    esp_inlay = 0.6       # Espessura dos elementos embutidos planos (3 camadas de 0.2 mm face-down!)

    def _extrudar_xz(nome, pts_xz, y_min_p, y_max_p):
        bm = bmesh.new()
        _adicionar_poligono_cheio_bm(bm, pts_xz, y_min_p, y_max_p, 'XZ')
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        mesh = bpy.data.meshes.new(nome + "_Mesh")
        bm.to_mesh(mesh)
        bm.free()
        obj = bpy.data.objects.new(nome, mesh)
        bpy.context.collection.objects.link(obj)
        return obj

    # 1. Cavidade cega de 2.0 mm em 03A (canto inferior direito frontal, 4.0 mm sólidos atrás!)
    pts_cav = _pts_retangulo_arredondado(BADGE_X_CENTRO, BADGE_Z_CENTRO, BADGE_LARG_X, BADGE_ALT_Z, r_canto, 8)
    cav_badge = _extrudar_xz("Cav_Badge_Temp", pts_cav, y_ext - 0.4, y_ext + BADGE_PROF_CAV)
    aplicar_booleana(painel_03a, cav_badge, 'DIFFERENCE', rapido_manifold=True)

    # 2. 19A: Fundo preto 100% PLANO (rente a Y = -152.0 mm, de -152.0 a -150.0 mm)
    lx_b = BADGE_LARG_X - 2.0 * BADGE_FOLGA
    az_b = BADGE_ALT_Z - 2.0 * BADGE_FOLGA
    pts_ext = _pts_retangulo_arredondado(BADGE_X_CENTRO, BADGE_Z_CENTRO, lx_b, az_b, r_canto - 0.15, 8)
    badge_fundo = _extrudar_xz("19A_Badge_Fundo_Preto", pts_ext, y_ext, y_ext + BADGE_PROF_CAV)

    # 3. 19B: Borda cinza 100% PLANA (1.4 mm de largura, rente de Y = -152.0 a -151.4 mm)
    esp_borda = 1.4
    badge_borda = _extrudar_xz("19B_Badge_Borda_Cinza", pts_ext, y_ext, y_ext + esp_inlay)
    pts_int = _pts_retangulo_arredondado(
        BADGE_X_CENTRO, BADGE_Z_CENTRO, lx_b - 2.0 * esp_borda, az_b - 2.0 * esp_borda, max(0.7, r_canto - esp_borda), 8
    )
    miolo_borda = _extrudar_xz("Miolo_Borda_Temp", pts_int, y_ext - 0.5, y_ext + esp_inlay + 0.5)
    aplicar_booleana(badge_borda, miolo_borda, 'DIFFERENCE', rapido_manifold=True)

    # 4. 19C: Barrinha vermelha 100% PLANA (lado esquerdo da badge olhando de frente = -X!)
    x_barra = BADGE_X_CENTRO - (lx_b / 2.0) + 4.4
    pts_barra = _pts_retangulo_arredondado(x_barra, BADGE_Z_CENTRO, 2.6, az_b - 5.2, 0.65, 5)
    badge_barra = _extrudar_xz("19C_Badge_Barrinha_Vermelha", pts_barra, y_ext, y_ext + esp_inlay)

    # 5. 19D: Texto branco 100% PLANO em fonte TrueType suave (Segoe UI Bold, leitura direta em +X!)
    x_c_txt = BADGE_X_CENTRO + 2.2
    txt_1 = _criar_texto_ttf_obj(
        "Badge_Txt_1", "Made by:", 'XZ', x_c_txt, BADGE_Z_CENTRO + 2.9,
        y_ext, y_ext + esp_inlay,
        alt_alvo_mm=2.6, escala_u=1.0, espelhar_u=False,
        fontes=('segoeuib.ttf', 'arialbd.ttf'), espacamento=1.02, resolucao=6
    )
    txt_2 = _criar_texto_ttf_obj(
        "Badge_Txt_2", "Eduardo Portilho", 'XZ', x_c_txt, BADGE_Z_CENTRO - 2.6,
        y_ext, y_ext + esp_inlay,
        alt_alvo_mm=3.5, escala_u=1.0, espelhar_u=False,
        fontes=('segoeuib.ttf', 'arialbd.ttf'), espacamento=1.02, resolucao=6
    )
    badge_texto = unir_objetos([txt_1, txt_2])
    badge_texto.name = "19D_Badge_Texto_Branco"

    # Rebaixar 0.6 mm no fundo preto (19A) exatamente onde encaixam borda, barra e texto (zero z-fighting!)
    cortes_inlay = []
    for src_obj in (badge_borda, badge_barra, badge_texto):
        cp = src_obj.copy()
        cp.data = src_obj.data.copy()
        bpy.context.collection.objects.link(cp)
        bm_c = bmesh.new()
        bm_c.from_mesh(cp.data)
        for v in bm_c.verts:
            if v.co.y < y_ext + 0.15:
                v.co.y = y_ext - 0.35
        bm_c.to_mesh(cp.data)
        bm_c.free()
        cortes_inlay.append(cp)

    aplicar_booleana(badge_fundo, unir_objetos(cortes_inlay), 'DIFFERENCE')

    # Materiais finais da badge plana (4 cores!)
    atribuir_cor(badge_fundo, "Mat_Gabinete_PETG_Preto",     (0.045, 0.048, 0.052, 1.0), roughness=0.42)
    atribuir_cor(badge_borda, "Mat_Badge_Borda_Cinza",       (0.45,  0.47,  0.51,  1.0), roughness=0.38)
    atribuir_cor(badge_barra, "Mat_Tampa_Switch_Vermelha",   (0.85,  0.08,  0.09,  1.0), roughness=0.35)
    atribuir_cor(badge_texto, "Mat_Badge_Texto_Branco",      (0.95,  0.96,  0.97,  1.0), roughness=0.35)

    return [badge_fundo, badge_borda, badge_barra, badge_texto]


# ==============================================================================
# 5. CHANFROS EXTERNOS 45° (2.0 MM) EM TODAS AS 12 ARESTAS DO GABINETE
# ==============================================================================
def _criar_prisma_chanfro_borda(eixo, p_fixo1, s1, p_fixo2, s2, comp_ini, comp_fim, c=CHANFRO_BORDA_EXT):
    folga = 0.6
    p0 = (p_fixo1 + s1 * folga,       p_fixo2 + s2 * folga)
    p1 = (p_fixo1 - s1 * (c + folga), p_fixo2 + s2 * folga)
    p2 = (p_fixo1 + s1 * folga,       p_fixo2 - s2 * (c + folga))

    bm = bmesh.new()
    if eixo == 'X':
        v_a = [bm.verts.new((comp_ini, py, pz)) for py, pz in (p0, p1, p2)]
        v_b = [bm.verts.new((comp_fim, py, pz)) for py, pz in (p0, p1, p2)]
    elif eixo == 'Y':
        v_a = [bm.verts.new((px, comp_ini, pz)) for px, pz in (p0, p1, p2)]
        v_b = [bm.verts.new((px, comp_fim, pz)) for px, pz in (p0, p1, p2)]
    else:
        v_a = [bm.verts.new((px, py, comp_ini)) for px, py in (p0, p1, p2)]
        v_b = [bm.verts.new((px, py, comp_fim)) for px, py in (p0, p1, p2)]

    bm.faces.new(v_a)
    bm.faces.new(v_b[::-1])
    for i in range(3):
        j = (i + 1) % 3
        bm.faces.new([v_a[i], v_a[j], v_b[j], v_b[i]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

    mesh = bpy.data.meshes.new("Chanfro_Temp_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new("Chanfro_Temp", mesh)
    bpy.context.collection.objects.link(obj)
    return obj


def aplicar_chanfros_externos_gabinete(paineis_dict, mod_topo_io=None):
    x_min, x_max = -LARGURA_X / 2.0, LARGURA_X / 2.0
    y_min, y_max = -PROFUNDIDADE_Y / 2.0, PROFUNDIDADE_Y / 2.0
    z_min, z_max = ALTURA_PE, ALTURA_PE + ALTURA_Z
    ext = 4.0

    arestas_por_painel = {
        "01A": [('X', y_min, -1, z_min, -1), ('Y', x_min, -1, z_min, -1), ('Y', x_max, +1, z_min, -1),
                ('Z', x_min, -1, y_min, -1), ('Z', x_max, +1, y_min, -1)],
        "01B": [('X', y_max, +1, z_min, -1), ('Y', x_min, -1, z_min, -1), ('Y', x_max, +1, z_min, -1),
                ('Z', x_min, -1, y_max, +1), ('Z', x_max, +1, y_max, +1)],
        "02A": [('X', y_min, -1, z_max, +1), ('Y', x_min, -1, z_max, +1), ('Y', x_max, +1, z_max, +1),
                ('Z', x_min, -1, y_min, -1), ('Z', x_max, +1, y_min, -1)],
        "02B": [('X', y_max, +1, z_max, +1), ('Y', x_min, -1, z_max, +1), ('Y', x_max, +1, z_max, +1),
                ('Z', x_min, -1, y_max, +1), ('Z', x_max, +1, y_max, +1)],
        "03A": [('Z', x_min, -1, y_min, -1), ('Z', x_max, +1, y_min, -1)],
        "03B": [('Z', x_min, -1, y_min, -1), ('Z', x_max, +1, y_min, -1)],
        "04A": [('Z', x_min, -1, y_max, +1), ('Z', x_max, +1, y_max, +1)],
        "04B": [('Z', x_min, -1, y_max, +1), ('Z', x_max, +1, y_max, +1)],
    }

    limites = {
        'X': (x_min - ext, x_max + ext),
        'Y': (y_min - ext, y_max + ext),
        'Z': (z_min - ext, z_max + ext),
    }

    for cod, lista_arestas in arestas_por_painel.items():
        painel = paineis_dict[cod]
        for eixo, p1, s1, p2, s2 in lista_arestas:
            corte = _criar_prisma_chanfro_borda(eixo, p1, s1, p2, s2, limites[eixo][0], limites[eixo][1])
            aplicar_booleana(painel, corte, 'DIFFERENCE', rapido_manifold=True)

    if mod_topo_io is not None:
        c_mod = _criar_prisma_chanfro_borda('Y', x_max, +1, z_max, +1, y_min - ext, y_max + ext)
        aplicar_booleana(mod_topo_io, c_mod, 'DIFFERENCE', rapido_manifold=True)
