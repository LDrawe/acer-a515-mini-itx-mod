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
    SPECS_BADGE_X_CENTRO, SPECS_BADGE_Z_CENTRO, SPECS_BADGE_LARG_X, SPECS_BADGE_ALT_Z,
    X_STEPDOWN, Z_STEPDOWN, X_SWITCH_TOPO_TRAS, Y_SWITCH_TOPO_TRAS,
    y_ext_tras, y_ext_frente,
    z_rj45_real, z_usbc_real, z_hdmi_real, z_usb3_real, z_sd_real,
    PITCH_LEDS_X,
)
from utils import (
    atribuir_cor, unir_objetos, aplicar_booleana,
)
from vetorizar_stencil import criar_malha_relevo_de_stencil, aplicar_gravacao_stencil_limpa


# ==============================================================================
# 1. PRIMITIVAS CURVAS SUAVES E FONTE TRUETYPE 100% MANIFOLD
# ==============================================================================
def _carregar_fonte_ttf(nomes_preferidos):
    candidatos = [os.path.join(r"C:\Windows\Fonts", n) for n in nomes_preferidos] + [
        "/usr/share/fonts/noto/NotoSans-Bold.ttf",
        "/usr/share/fonts/TTF/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/liberation/LiberationSans-Bold.ttf",
        "/usr/share/fonts/gnu-free/FreeSansBold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    ]
    for caminho in candidatos:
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
    fontes=('arialbd.ttf', 'segoeuib.ttf'),
    espacamento=1.0, resolucao=6, alinhar_u='CENTER'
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
    if alinhar_u == 'LEFT':
        ref_x_l = min(xs)
    elif alinhar_u == 'RIGHT':
        ref_x_l = max(xs)
    else:
        ref_x_l = (min(xs) + max(xs)) / 2.0
    cy_l = (min(ys) + max(ys)) / 2.0

    fator = alt_alvo_mm / h_atual
    sinal_u = -1.0 if espelhar_u else 1.0
    w_a, w_b = (w_min, w_max) if w_min < w_max else (w_max, w_min)

    for v in bm.verts:
        u = u_centro + sinal_u * (v.co.x - ref_x_l) * fator * escala_u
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

    # 1. LATERAL ESQUERDA (05A..05D — com respiro limpo ao redor dos 2 suportes laterais de controle em 05C/05D!)
    exc_ctrl_5c = [(-118.0, -42.0, 157.0, 187.0)]
    exc_ctrl_5d = [(  42.0, 118.0, 157.0, 187.0)]
    for cod, y1, y2, z1, z2, excs in [
        ("05A", -143.0,  -1.0,  23.0, 121.0, []),
        ("05B",    1.0, 143.0,  23.0, 121.0, []),
        ("05C", -143.0,  -1.0, 123.0, 221.0, exc_ctrl_5c),
        ("05D",    1.0, 143.0, 123.0, 221.0, exc_ctrl_5d),
    ]:
        _aplicar(cod, _campo_lat, y1, y2, z1, z2, 7.5, niveis_7, excs, 'YZ', x_ext_esq, +1.0)

    # 2. LATERAL DIREITA (06A..06D — todas as áreas lisas ao redor dos meshes e parafusos da fonte!)
    _aplicar("06A", _campo_lat, -143.0, -1.0, 23.0, 121.0, 7.5, niveis_7,
             [(-132.0, -10.0, 66.0, 112.0)], 'YZ', x_ext_dir, -1.0)
    _aplicar("06B", _campo_lat,    1.0, 143.0, 23.0, 121.0, 7.5, niveis_7,
             [(40.0, 138.0, 41.0, 115.0)], 'YZ', x_ext_dir, -1.0)  # Protege mesh + 4 parafusos da fonte
    _aplicar("06C", _campo_lat, -143.0, -1.0, 123.0, 221.0, 7.5, niveis_7,
             [(-130.0, -10.0, 132.0, 210.0)], 'YZ', x_ext_dir, -1.0)
    _aplicar("06D", _campo_lat,    1.0, 143.0, 123.0, 221.0, 7.5, niveis_7,
             [(10.0, 132.0, 132.0, 210.0)], 'YZ', x_ext_dir, -1.0)

    # 3. FRENTE (03A e 03B — faixas lisas fora dos 2 meshes, das 2 badges simétricas em 03A e do Step-Down em 03B!)
    exc_badge_03a = (
        BADGE_X_CENTRO - (BADGE_LARG_X / 2.0) - 3.5,
        BADGE_X_CENTRO + (BADGE_LARG_X / 2.0) + 3.5,
        BADGE_Z_CENTRO - (BADGE_ALT_Z / 2.0) - 3.5,
        BADGE_Z_CENTRO + (BADGE_ALT_Z / 2.0) + 3.5,
    )
    exc_specs_03a = (
        SPECS_BADGE_X_CENTRO - (SPECS_BADGE_LARG_X / 2.0) - 3.5,
        SPECS_BADGE_X_CENTRO + (SPECS_BADGE_LARG_X / 2.0) + 3.5,
        SPECS_BADGE_Z_CENTRO - (SPECS_BADGE_ALT_Z / 2.0) - 3.5,
        SPECS_BADGE_Z_CENTRO + (SPECS_BADGE_ALT_Z / 2.0) + 3.5,
    )
    _aplicar("03A", _campo_ft, -66.0, 66.0, 22.0, 121.0, 6.5, niveis_6,
             [(-56.0, 56.0, 40.0, 114.0), exc_badge_03a, exc_specs_03a], 'XZ', y_ext_frente, +1.0)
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


# ==============================================================================
# 2C. ARTE TEMÁTICA ASSASSIN'S CREED IV: BLACK FLAG (PIRATARIA EM TODAS AS FACES!)
# ==============================================================================
def _gravar_bmesh_no_painel(painel_alvo, bm, nome_temp):
    if len(bm.verts) == 0:
        bm.free()
        return
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    mesh_tmp = bpy.data.meshes.new(nome_temp + "_Mesh")
    bm.to_mesh(mesh_tmp)
    bm.free()
    obj_tmp = bpy.data.objects.new(nome_temp, mesh_tmp)
    bpy.context.collection.objects.link(obj_tmp)
    aplicar_booleana(painel_alvo, obj_tmp, 'DIFFERENCE')


def _adicionar_rosa_ventos_bm(bm, cu, cv, raio, w_a, w_b, plano, completa=True):
    """Rosa dos Ventos náutica de 8 pontas (losangos cardeais + diagonais + anel externo)."""
    esp = max(0.85, raio * 0.085)
    # Pequeno deslocamento de 0.03 mm entre anel e pontas evita faces coplanares no boolean EXACT (0 non-manifold!)
    w_min, w_max = (w_a, w_b) if w_a < w_b else (w_b, w_a)
    w_star_a, w_star_b = w_min - 0.03, w_max + 0.03
    # Anel externo + anel interno
    _adicionar_faixa_polilinha_bm(bm, _pts_arco(cu, cv, raio * 0.78, 0.0, 360.0, 28)[:-1], True, esp, w_min, w_max, plano)
    if completa:
        _adicionar_faixa_polilinha_bm(bm, _pts_arco(cu, cv, raio * 0.24, 0.0, 360.0, 18)[:-1], True, esp * 0.85, w_min, w_max, plano)
    # 4 pontas cardeais (N/S/L/O) em losango alongado
    for ang_deg in [0.0, 90.0, 180.0, 270.0]:
        a = math.radians(ang_deg)
        ca, sa = math.cos(a), math.sin(a)
        px, py = -sa, ca
        r_tip = raio * (1.08 if ang_deg == 90.0 else 1.0)
        w_l = raio * 0.16
        pts_p = [
            (cu + ca * (raio * 0.16), cv + sa * (raio * 0.16)),
            (cu + ca * (raio * 0.42) + px * w_l, cv + sa * (raio * 0.42) + py * w_l),
            (cu + ca * r_tip, cv + sa * r_tip),
            (cu + ca * (raio * 0.42) - px * w_l, cv + sa * (raio * 0.42) - py * w_l),
        ]
        _adicionar_poligono_cheio_bm(bm, pts_p, w_star_a, w_star_b, plano)
    # 4 pontas diagonais (NE/NO/SE/SO)
    if completa:
        for ang_deg in [45.0, 135.0, 225.0, 315.0]:
            a = math.radians(ang_deg)
            ca, sa = math.cos(a), math.sin(a)
            px, py = -sa, ca
            w_l = raio * 0.10
            pts_d = [
                (cu + ca * (raio * 0.22), cv + sa * (raio * 0.22)),
                (cu + ca * (raio * 0.44) + px * w_l, cv + sa * (raio * 0.44) + py * w_l),
                (cu + ca * (raio * 0.72), cv + sa * (raio * 0.72)),
                (cu + ca * (raio * 0.44) - px * w_l, cv + sa * (raio * 0.44) - py * w_l),
            ]
            _adicionar_poligono_cheio_bm(bm, pts_d, w_star_a, w_star_b, plano)


def _adicionar_leme_navio_bm(bm, cu, cv, raio, w_a, w_b, plano):
    """Leme de navio pirata (anel duplo + cubo central + 8 raios com punhos externos)."""
    esp = max(0.85, raio * 0.11)
    _adicionar_faixa_polilinha_bm(bm, _pts_arco(cu, cv, raio * 0.72, 0.0, 360.0, 28)[:-1], True, esp * 1.15, w_a, w_b, plano)
    _adicionar_faixa_polilinha_bm(bm, _pts_arco(cu, cv, raio * 0.24, 0.0, 360.0, 16)[:-1], True, esp, w_a, w_b, plano)
    for i in range(8):
        a = math.radians(i * 45.0)
        ca, sa = math.cos(a), math.sin(a)
        _adicionar_faixa_polilinha_bm(
            bm,
            [(cu + ca * (raio * 0.24), cv + sa * (raio * 0.24)), (cu + ca * raio, cv + sa * raio)],
            False, esp * 0.92, w_a, w_b, plano
        )
        # Pontinha arredondada do punho
        _adicionar_poligono_cheio_bm(
            bm, _pts_arco(cu + ca * raio, cv + sa * raio, esp * 0.72, 0.0, 360.0, 10)[:-1], w_a, w_b, plano
        )


def _adicionar_ancora_bm(bm, cu, cv, alt, w_a, w_b, plano):
    """Âncora náutica pirata (argola superior + haste + cepo + braços curvos com patas triangulares)."""
    esp = max(0.95, alt * 0.078)
    r_top = alt * 0.12
    # Argola superior
    _adicionar_faixa_polilinha_bm(
        bm, _pts_arco(cu, cv + alt * 0.38, r_top, 0.0, 360.0, 16)[:-1], True, esp * 0.85, w_a, w_b, plano
    )
    # Haste vertical + cepo horizontal
    _adicionar_faixa_polilinha_bm(
        bm, [(cu, cv + alt * 0.26), (cu, cv - alt * 0.44)], False, esp * 1.05, w_a, w_b, plano
    )
    _adicionar_faixa_polilinha_bm(
        bm, [(cu - alt * 0.24, cv + alt * 0.16), (cu + alt * 0.24, cv + alt * 0.16)], False, esp, w_a, w_b, plano
    )
    # Arco inferior dos braços + pontas em flecha
    r_bra = alt * 0.34
    pts_arco_a = _pts_arco(cu, cv - alt * 0.10, r_bra, 195.0, 345.0, 20)
    _adicionar_faixa_polilinha_bm(bm, pts_arco_a, False, esp * 1.05, w_a, w_b, plano)
    for sx in [-1.0, 1.0]:
        px_f, py_f = cu + sx * r_bra * math.cos(math.radians(15.0)), cv - alt * 0.10 - r_bra * math.sin(math.radians(15.0))
        pts_pata = [
            (px_f + sx * esp * 0.9, py_f + esp * 1.9),
            (px_f - sx * esp * 1.2, py_f + esp * 0.4),
            (px_f + sx * esp * 1.3, py_f - esp * 0.8),
        ]
        _adicionar_poligono_cheio_bm(bm, pts_pata, w_a, w_b, plano)


def _adicionar_sabres_cruzados_bm(bm, cu, cv, raio, w_a, w_b, plano, esp_mult=1.0):
    """Dois sabres piratas (cutlasses) curvos cruzados em X com guarda-mão e empunhadura."""
    esp = max(0.95, raio * 0.11 * esp_mult)
    for sx in [-1.0, 1.0]:
        # Lâmina curva indo da empunhadura (baixo) até a ponta (alto oposto)
        pts_lam = []
        for i in range(11):
            t = i / 10.0
            u_loc = sx * (-0.52 + 1.48 * t) * raio
            v_loc = (-0.65 + 1.45 * t + 0.14 * math.sin(t * math.pi)) * raio
            pts_lam.append((cu + u_loc, cv + v_loc))
        _adicionar_faixa_polilinha_bm(bm, pts_lam, False, esp * 1.15, w_a, w_b, plano)
        # Empunhadura (cabo)
        u_h0, v_h0 = cu + sx * (-0.52) * raio, cv + (-0.65) * raio
        u_h1, v_h1 = cu + sx * (-0.82) * raio, cv + (-0.92) * raio
        _adicionar_faixa_polilinha_bm(bm, [(u_h0, v_h0), (u_h1, v_h1)], False, esp * 0.95, w_a, w_b, plano)
        # Guarda-mão transversal
        _adicionar_faixa_polilinha_bm(
            bm,
            [(u_h0 - sx * 0.14 * raio, v_h0 + 0.16 * raio), (u_h0 + sx * 0.18 * raio, v_h0 - 0.12 * raio)],
            False, esp * 0.90, w_a, w_b, plano
        )


def _adicionar_navio_jackdaw_bm(bm, cu, cv, larg, w_a, w_b, plano):
    """Silhueta estilizada do brigue Jackdaw (casco + 2 mastros com velas enfunadas + bandeira + ondas)."""
    s = larg / 56.0
    esp = max(1.0, 1.35 * s)
    # 1. Casco curvo + gurupés (proa apontando p/ -u)
    pts_casco = [
        (cu - 24.0 * s, cv - 4.0 * s),
        (cu - 16.0 * s, cv - 12.0 * s),
        (cu + 16.0 * s, cv - 12.0 * s),
        (cu + 22.0 * s, cv - 2.0 * s),
        (cu + 17.0 * s, cv - 5.5 * s),
        (cu - 14.0 * s, cv - 5.5 * s),
    ]
    _adicionar_poligono_cheio_bm(bm, pts_casco, w_a, w_b, plano)
    # Gurupés na proa
    _adicionar_faixa_polilinha_bm(
        bm, [(cu - 20.0 * s, cv - 5.0 * s), (cu - 30.0 * s, cv + 2.0 * s)], False, esp * 0.9, w_a, w_b, plano
    )
    # 2. Mastro principal (centro) e mastro dianteiro + velas enfunadas
    for xm, h_m, w_v1, w_v2 in [(-6.0, 28.0, 11.5, 8.5), (9.5, 24.0, 10.0, 7.2)]:
        _adicionar_faixa_polilinha_bm(
            bm, [(cu + xm * s, cv - 5.5 * s), (cu + xm * s, cv + h_m * s)], False, esp * 0.95, w_a, w_b, plano
        )
        # Vela inferior arqueada pelo vento
        pts_v1 = [
            (cu + (xm - w_v1 * 0.65) * s, cv + 12.0 * s),
            (cu + (xm - w_v1 * 0.90) * s, cv + 5.5 * s),
            (cu + (xm - w_v1 * 0.55) * s, cv - 0.5 * s),
            (cu + (xm + w_v1 * 0.55) * s, cv - 0.5 * s),
            (cu + (xm + w_v1 * 0.35) * s, cv + 5.5 * s),
            (cu + (xm + w_v1 * 0.55) * s, cv + 12.0 * s),
        ]
        _adicionar_faixa_polilinha_bm(bm, pts_v1, True, esp * 0.9, w_a, w_b, plano)
        # Vela superior arqueada
        pts_v2 = [
            (cu + (xm - w_v2 * 0.60) * s, cv + (h_m - 4.5) * s),
            (cu + (xm - w_v2 * 0.85) * s, cv + (h_m - 9.0) * s),
            (cu + (xm - w_v2 * 0.50) * s, cv + 14.5 * s),
            (cu + (xm + w_v2 * 0.50) * s, cv + 14.5 * s),
            (cu + (xm + w_v2 * 0.30) * s, cv + (h_m - 9.0) * s),
            (cu + (xm + w_v2 * 0.50) * s, cv + (h_m - 4.5) * s),
        ]
        _adicionar_faixa_polilinha_bm(bm, pts_v2, True, esp * 0.85, w_a, w_b, plano)
    # Bandeira pirata (flâmula) no topo do mastro principal
    pts_band = [
        (cu - 6.0 * s, cv + 28.0 * s),
        (cu + 2.5 * s, cv + 26.2 * s),
        (cu - 6.0 * s, cv + 24.4 * s),
    ]
    _adicionar_poligono_cheio_bm(bm, pts_band, w_a, w_b, plano)
    # 3. Duas ondas oceânicas estilizadas embaixo do casco
    for dz_o, amp_o, larg_o in [(-15.5, 2.2, 28.0), (-19.5, 1.7, 22.0)]:
        pts_onda = [
            (cu + (-larg_o + 2.0 * larg_o * (i / 18.0)) * s,
             cv + (dz_o + amp_o * math.sin(i * 0.72)) * s)
            for i in range(19)
        ]
        _adicionar_faixa_polilinha_bm(bm, pts_onda, False, esp * 0.9, w_a, w_b, plano)


def _adicionar_brasao_black_flag_bm(bm, cu, cv, escala, w_a, w_b, plano, com_extras=True):
    """
    Brasão icônico de Assassin's Creed IV: Black Flag:
    - Insígnia curva em 'A' da Irmandade dos Assassinos (lâminas duplas convergindo no ápice)
    - Caveira pirata Jolly Roger integrada no coração do brasão (crânio, órbitas, nariz, maxilar e dentes)
    - Sabres cruzados atrás + anel de astrolábio náutico (interrompido no topo p/ não tocar 20A/20B!)
    """
    s = escala
    esp_a = max(1.0, 2.6 * s)

    # 1. Lâminas externas curvas do 'A' dos Assassinos (esquerda e direita)
    for sx in [-1.0, 1.0]:
        pts_ext = [
            (cu,                  cv + 62.0 * s),
            (cu + sx * 10.5 * s,  cv + 42.0 * s),
            (cu + sx * 24.5 * s,  cv + 14.0 * s),
            (cu + sx * 38.0 * s,  cv - 16.0 * s),
            (cu + sx * 44.5 * s,  cv - 38.0 * s),
            (cu + sx * 34.0 * s,  cv - 44.0 * s),
            (cu + sx * 25.0 * s,  cv - 22.0 * s),
            (cu + sx * 14.0 * s,  cv +  8.0 * s),
            (cu,                  cv + 44.0 * s),
        ]
        _adicionar_faixa_polilinha_bm(bm, _suavizar_polilinha(pts_ext, False, 1), False, esp_a, w_a, w_b, plano)

    # 2. Arco crescente inferior (travessa curva do 'A' com ponta central inferior)
    pts_base_a = [
        (cu - 34.0 * s, cv - 36.0 * s),
        (cu - 18.0 * s, cv - 26.0 * s),
        (cu,            cv - 33.0 * s),
        (cu + 18.0 * s, cv - 26.0 * s),
        (cu + 34.0 * s, cv - 36.0 * s),
    ]
    _adicionar_faixa_polilinha_bm(bm, _suavizar_polilinha(pts_base_a, False, 1), False, esp_a * 0.95, w_a, w_b, plano)
    # Ponta de adaga no centro inferior
    _adicionar_poligono_cheio_bm(
        bm,
        [(cu - 6.0 * s, cv - 32.0 * s), (cu + 6.0 * s, cv - 32.0 * s), (cu, cv - 47.0 * s)],
        w_a, w_b, plano
    )

    # 3. CAVEIRA PIRATA (JOLLY ROGER) integrada no coração do brasão!
    if com_extras or s >= 0.35:
        esp_c = max(0.9, 2.0 * s)
        # Contorno do crânio (cúpula arredondada + maçãs do rosto)
        pts_cranio = _pts_arco(cu, cv + 2.0 * s, 14.5 * s, -22.0, 202.0, 22)
        pts_cranio.extend([
            (cu - 10.5 * s, cv - 11.5 * s),
            (cu - 8.2 * s,  cv - 17.5 * s),
            (cu + 8.2 * s,  cv - 17.5 * s),
            (cu + 10.5 * s, cv - 11.5 * s),
        ])
        _adicionar_faixa_polilinha_bm(bm, pts_cranio, True, esp_c, w_a, w_b, plano)

        # Órbitas oculares piratas inclinadas (sólidas gravadas)
        for sx in [-1.0, 1.0]:
            pts_olho = [
                (cu + sx * 2.2 * s, cv - 1.5 * s),
                (cu + sx * 9.2 * s, cv + 1.5 * s),
                (cu + sx * 10.0 * s, cv - 4.2 * s),
                (cu + sx * 4.2 * s, cv - 6.0 * s),
            ]
            _adicionar_poligono_cheio_bm(bm, pts_olho, w_a, w_b, plano)

        # Cavidade nasal em triângulo invertido
        _adicionar_poligono_cheio_bm(
            bm,
            [(cu, cv - 5.2 * s), (cu - 2.3 * s, cv - 10.2 * s), (cu + 2.3 * s, cv - 10.2 * s)],
            w_a, w_b, plano
        )
        # 4 dentes verticais nítidos no maxilar
        for dx_d in [-5.4, -1.8, 1.8, 5.4]:
            _adicionar_faixa_polilinha_bm(
                bm,
                [(cu + dx_d * s, cv - 13.0 * s), (cu + dx_d * s, cv - 17.5 * s)],
                False, max(0.8, 1.35 * s), w_a, w_b, plano
            )

    # 4. Extras da lateral principal: Sabres cruzados + Anel náutico de astrolábio interrompido (livre de 20A/20B!)
    if com_extras:
        _adicionar_sabres_cruzados_bm(bm, cu, cv - 8.0 * s, 56.0 * s, w_a, w_b, plano, esp_mult=0.52)
        # Anel de astrolábio em 2 arcos laterais/inferiores (para não cruzar os suportes Xbox 20A/20B em Z=161..183!)
        for a0, a1 in [(135.0, 260.0), (280.0, 405.0)]:
            _adicionar_faixa_polilinha_bm(
                bm, _pts_arco(cu, cv - 2.0 * s, 58.0 * s, a0, a1, 24), False, 1.5 * s, w_a, w_b, plano
            )
            # Tracinhos de graus náuticos ao longo do arco
            ang = a0 + 15.0
            while ang < a1 - 5.0:
                ar = math.radians(ang)
                ca, sa = math.cos(ar), math.sin(ar)
                _adicionar_faixa_polilinha_bm(
                    bm,
                    [(cu + ca * 55.0 * s, cv - 2.0 * s + sa * 55.0 * s),
                     (cu + ca * 61.5 * s, cv - 2.0 * s + sa * 61.5 * s)],
                    False, 1.15 * s, w_a, w_b, plano
                )
                ang += 15.0


def aplicar_arte_black_flag_gabinete(paineis_dict):
    """
    Tema Collector's Edition Assassin's Creed IV: Black Flag vetorizado em alto detalhe
    (baixo-relevo 0.70..0.75 mm 100% manifold via EXACT + triangulação BEAUTY -> ZERO estrias!)
    - Lateral Esquerda (05A..05D): MURAL FULL-BLEED 282 x 192 mm preenchendo TODA a lateral (com moldura náutica,
      Brasão Black Flag c/ caveira/pistolas/sabres, Jackdaw, mapa real do Caribe/Cuba/Flórida, Kraken e nuvens,
      mantendo limpas apenas as bases dos suportes de controle 20A/20B!)
    - Lateral Direita (06A): Banner panorâmico com Rosa dos Ventos barroca + Kraken + Rota X + Medalhão Jolly Roger
    - Frente (03A/03B): Rosa dos Ventos barroca 16 pontas (03A) + Leme com corda & Âncora enrolada (03B) + Caveira no topo (03B)
    - Traseira (04A/04B): Caveira c/ Pistolas & Sabres bem perto da fonte (04A, X=+48.5, Z=34) + Leme com corda (04B)
    - Topo (02B) & Base (01A/01B): Âncora, Rosa dos Ventos barroca e Leme nos espaços lisos
    """
    x_ext_esq = -LARGURA_X / 2.0  # -70.0
    x_ext_dir =  LARGURA_X / 2.0  # +70.0
    z_ext_base = ALTURA_PE        #  14.0
    z_ext_topo = ALTURA_PE + ALTURA_Z  # 230.0
    prof_mural = 0.85
    prof_emb   = 0.80

    # Recortes exatos dos 4 quadrantes da folha 2x2 de emblemas minimalistas (assets_arte/black_flag_emblemas.jpg)
    CROP_ROSA    = (0.00, 0.50, 0.50, 1.00)  # Topo-Esq: Rosa dos Ventos limpa 8 pontas
    CROP_LEME    = (0.50, 0.50, 1.00, 1.00)  # Topo-Dir: Leme de navio limpo
    CROP_ANCORA  = (0.00, 0.00, 0.50, 0.50)  # Base-Esq: Âncora pirata limpa
    CROP_CAVEIRA = (0.50, 0.00, 1.00, 0.50)  # Base-Dir: Caveira Jolly Roger c/ sabres cruzados (sem logo Assassin!)

    def _gravar_stencil(painel_alvo, nome, arq, plano, cu, cv, lu, lv, w_a, w_b,
                        crop_uv=None, max_dim=140, espelhar_u=False, min_area=0.14,
                        tol_dp=0.05, engrossar=0):
        obj_s = criar_malha_relevo_de_stencil(
            nome, arq, plano, cu, cv, lu, lv, w_a, w_b,
            crop_uv=crop_uv, auto_crop=True, max_dim=max_dim,
            iso=0.52, espelhar_u=espelhar_u, min_area_mm2=min_area,
            tol_dp_mm=tol_dp, engrossar=engrossar
        )
        aplicar_gravacao_stencil_limpa(painel_alvo, obj_s)

    # 1. LATERAL ESQUERDA (05A..05D): MAPA NÁUTICO LIMPO DO CARIBE 1715 (282 x 192 mm full-bleed, 0.70 mm prof.!)
    #    iso=0.46 + engrossar=1 apaga fronteiras cinzas internas e deixa costas/rumos/bússola/rota X ultra nítidos!
    #    Máscara limpa sob as 2 bases dos suportes de controle Xbox 360 (20A em Y=-80, 20B em Y=+80, Z=172)!
    w_esq_fora = x_ext_esq - 0.50
    w_esq_in   = x_ext_esq + 0.80
    exc_hooks_lat = [
        (-116.0, -44.0, 159.0, 185.0),
        (  44.0, 116.0, 159.0, 185.0),
    ]
    for cod, jan_q in [
        ("05A", (-144.0,  -0.6,  23.0, 121.4)),
        ("05B", (   0.6, 144.0,  23.0, 121.4)),
        ("05C", (-144.0,  -0.6, 122.6, 221.0)),
        ("05D", (   0.6, 144.0, 122.6, 221.0)),
    ]:
        obj_q = criar_malha_relevo_de_stencil(
            f"Arte_BF_Lat_{cod}", "black_flag_lateral_esq.jpg", 'YZ',
            0.0, 122.0, 282.0, 192.0, w_esq_fora, w_esq_in,
            crop_uv=None, auto_crop=True, max_dim=360,
            iso=0.50, espelhar_u=True, min_area_mm2=0.20, tol_dp_mm=0.05,
            exclusoes_uv=exc_hooks_lat, janela_uv=jan_q, preencher_exato=True, engrossar=2
        )
        aplicar_gravacao_stencil_limpa(paineis_dict[cod], obj_q)

    # 2. LATERAL DIREITA (06A): Brigue Jackdaw realista navegando nas ondas (recorte limpo sem borda do astrolábio!)
    w_dir_fora = x_ext_dir + 0.50
    w_dir_in   = x_ext_dir - prof_emb
    _gravar_stencil(
        paineis_dict["06A"], "Arte_BF_Jackdaw_06A", "black_flag_jackdaw_src.jpg", 'YZ',
        -71.0, 44.0, 72.0, 38.0, w_dir_in, w_dir_fora,
        crop_uv=(0.06, 0.09, 0.305, 0.59), max_dim=190, espelhar_u=False, min_area=0.18, tol_dp=0.06, engrossar=0
    )

    # 3. FRENTE (03B): Leme & Âncora ladeando o Step-Down + Caveira/Sabres no topo (03A abriga as 2 badges planas!)
    w_fr_fora = y_ext_frente - 0.50
    w_fr_in   = y_ext_frente + prof_emb
    _gravar_stencil(
        paineis_dict["03B"], "Arte_BF_Leme_03B", "black_flag_emblemas.jpg", 'XZ',
        -52.5, Z_STEPDOWN, 21.0, 21.0, w_fr_fora, w_fr_in,
        crop_uv=CROP_LEME, max_dim=110, espelhar_u=False, min_area=0.22, tol_dp=0.06, engrossar=0
    )
    _gravar_stencil(
        paineis_dict["03B"], "Arte_BF_Ancora_03B", "black_flag_emblemas.jpg", 'XZ',
        52.5, Z_STEPDOWN, 21.0, 21.0, w_fr_fora, w_fr_in,
        crop_uv=CROP_ANCORA, max_dim=140, espelhar_u=False, min_area=0.12, tol_dp=0.04, engrossar=0
    )
    _gravar_stencil(
        paineis_dict["03B"], "Arte_BF_Caveira_03B", "black_flag_emblemas.jpg", 'XZ',
        0.0, 216.5, 13.0, 13.0, w_fr_fora, w_fr_in,
        crop_uv=CROP_CAVEIRA, max_dim=125, espelhar_u=False, min_area=0.10, tol_dp=0.04, engrossar=0
    )

    # 4. TRASEIRA (04A e 04B): Caveira c/ Sabres BEM PERTO DA FONTE (04A, logo abaixo da tomada AC!) + Leme (04B)
    w_tr_fora = y_ext_tras + 0.50
    w_tr_in   = y_ext_tras - prof_emb
    _gravar_stencil(
        paineis_dict["04A"], "Arte_BF_Caveira_04A", "black_flag_emblemas.jpg", 'XZ',
        48.5, 34.0, 20.0, 20.0, w_tr_in, w_tr_fora,
        crop_uv=CROP_CAVEIRA, max_dim=140, espelhar_u=True, min_area=0.12, tol_dp=0.04, engrossar=0
    )
    _gravar_stencil(
        paineis_dict["04B"], "Arte_BF_Leme_04B", "black_flag_emblemas.jpg", 'XZ',
        10.0, 217.5, 13.5, 13.5, w_tr_in, w_tr_fora,
        crop_uv=CROP_LEME, max_dim=110, espelhar_u=True, min_area=0.22, tol_dp=0.06, engrossar=0
    )

    # 5. TOPO TRASEIRO (02B): Âncora e Rosa dos Ventos ladeando o interruptor caça (Y=+134.5, X=±40)
    w_tp_fora = z_ext_topo + 0.50
    w_tp_in   = z_ext_topo - prof_emb
    _gravar_stencil(
        paineis_dict["02B"], "Arte_BF_Ancora_02B", "black_flag_emblemas.jpg", 'XY',
        -40.0, Y_SWITCH_TOPO_TRAS, 16.5, 16.5, w_tp_in, w_tp_fora,
        crop_uv=CROP_ANCORA, max_dim=130, espelhar_u=False, min_area=0.10, tol_dp=0.04, engrossar=0
    )
    _gravar_stencil(
        paineis_dict["02B"], "Arte_BF_Rosa_02B", "black_flag_emblemas.jpg", 'XY',
        40.0, Y_SWITCH_TOPO_TRAS, 16.5, 16.5, w_tp_in, w_tp_fora,
        crop_uv=CROP_ROSA, max_dim=130, espelhar_u=False, min_area=0.10, tol_dp=0.04, engrossar=0
    )

    # 6. BASE (01A e 01B): Rosa dos Ventos (01A) e Leme (01B) nos espaços lisos (Y=±134.5)
    w_bs_fora = z_ext_base - 0.50
    w_bs_in   = z_ext_base + prof_emb
    _gravar_stencil(
        paineis_dict["01A"], "Arte_BF_Rosa_01A", "black_flag_emblemas.jpg", 'XY',
        0.0, -134.5, 17.0, 17.0, w_bs_fora, w_bs_in,
        crop_uv=CROP_ROSA, max_dim=130, espelhar_u=False, min_area=0.10, tol_dp=0.04, engrossar=0
    )
    _gravar_stencil(
        paineis_dict["01B"], "Arte_BF_Leme_01B", "black_flag_emblemas.jpg", 'XY',
        0.0, 134.5, 17.0, 17.0, w_bs_fora, w_bs_in,
        crop_uv=CROP_LEME, max_dim=110, espelhar_u=False, min_area=0.20, tol_dp=0.06, engrossar=0
    )


def aplicar_arte_externa_gabinete(paineis_dict):
    """Aplica o estilo de arte configurado em config.py (e o nome do projeto na frente apenas se preenchido)."""
    if NOME_PROJETO:
        gravar_nome_projeto_frontal(paineis_dict["03A"])
    if ESTILO_ARTE_EXTERNA == "BLACK_FLAG":
        aplicar_arte_black_flag_gabinete(paineis_dict)
    elif ESTILO_ARTE_EXTERNA == "GTA6":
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

    # 2. USB 3.0: tridente USB curvo abaixo do "SS" (em X = -51.2, Z = 91.5) — USB-C removido (placa A315-53 não possui!)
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
    r_canto = 1.4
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

    # 2. 19A: Fundo preto 100% PLANO (recuado 0.04 mm da face Y=-152.0 p/ ZERO z-fighting na viewport!)
    lx_b = BADGE_LARG_X - 2.0 * BADGE_FOLGA
    az_b = BADGE_ALT_Z - 2.0 * BADGE_FOLGA
    pts_ext = _pts_retangulo_arredondado(BADGE_X_CENTRO, BADGE_Z_CENTRO, lx_b, az_b, r_canto - 0.12, 8)
    badge_fundo = _extrudar_xz("19A_Badge_Fundo_Preto", pts_ext, y_ext + 0.04, y_ext + BADGE_PROF_CAV)

    # 3. 19B: Borda cinza 100% PLANA (1.0 mm de largura, rente de Y = -152.0 a -151.4 mm)
    esp_borda = 1.0
    badge_borda = _extrudar_xz("19B_Badge_Borda_Cinza", pts_ext, y_ext, y_ext + esp_inlay)
    pts_int = _pts_retangulo_arredondado(
        BADGE_X_CENTRO, BADGE_Z_CENTRO, lx_b - 2.0 * esp_borda, az_b - 2.0 * esp_borda, max(0.5, r_canto - esp_borda), 8
    )
    miolo_borda = _extrudar_xz("Miolo_Borda_Temp", pts_int, y_ext - 0.5, y_ext + esp_inlay + 0.5)
    aplicar_booleana(badge_borda, miolo_borda, 'DIFFERENCE', rapido_manifold=True)

    # 4. 19C: Barrinha vermelha 100% PLANA (lado esquerdo da badge olhando de frente = -X!)
    x_barra = BADGE_X_CENTRO - (lx_b / 2.0) + 2.7
    pts_barra = _pts_retangulo_arredondado(x_barra, BADGE_Z_CENTRO, 1.5, az_b - 3.6, 0.4, 5)
    badge_barra = _extrudar_xz("19C_Badge_Barrinha_Vermelha", pts_barra, y_ext, y_ext + esp_inlay)

    # 5. 19D: Texto branco 100% PLANO ALINHADO À ESQUERDA, sem dois pontos ("Made by" / "Eduardo Portilho")!
    x_txt_esq = x_barra + 2.0
    txt_1 = _criar_texto_ttf_obj(
        "Badge_Txt_1", "Made by", 'XZ', x_txt_esq, BADGE_Z_CENTRO + 1.85,
        y_ext, y_ext + esp_inlay,
        alt_alvo_mm=1.85, escala_u=1.0, espelhar_u=False,
        fontes=('segoeuib.ttf', 'arialbd.ttf'), espacamento=1.02, resolucao=6, alinhar_u='LEFT'
    )
    txt_2 = _criar_texto_ttf_obj(
        "Badge_Txt_2", "Eduardo Portilho", 'XZ', x_txt_esq, BADGE_Z_CENTRO - 1.55,
        y_ext, y_ext + esp_inlay,
        alt_alvo_mm=2.45, escala_u=0.95, espelhar_u=False,
        fontes=('segoeuib.ttf', 'arialbd.ttf'), espacamento=1.01, resolucao=6, alinhar_u='LEFT'
    )
    badge_texto = unir_objetos([txt_1, txt_2])
    badge_texto.name = "19D_Badge_Texto_Branco"

    # Rebaixar 0.65 mm no fundo preto (19A) SEQUENCIALMENTE para borda, barra e texto (zero faces coplanares!)
    for src_obj in (badge_borda, badge_barra, badge_texto):
        cp = src_obj.copy()
        cp.data = src_obj.data.copy()
        bpy.context.collection.objects.link(cp)
        bm_c = bmesh.new()
        bm_c.from_mesh(cp.data)
        for v in bm_c.verts:
            if v.co.y < y_ext + 0.15:
                v.co.y = y_ext - 0.35
            elif v.co.y > y_ext + esp_inlay - 0.15:
                v.co.y = y_ext + esp_inlay + 0.06
        bm_c.to_mesh(cp.data)
        bm_c.free()
        aplicar_booleana(badge_fundo, cp, 'DIFFERENCE')

    # Materiais finais da badge plana (4 cores!)
    atribuir_cor(badge_fundo, "Mat_Gabinete_PETG_Preto",     (0.045, 0.048, 0.052, 1.0), roughness=0.42)
    atribuir_cor(badge_borda, "Mat_Badge_Borda_Cinza",       (0.45,  0.47,  0.51,  1.0), roughness=0.38)
    atribuir_cor(badge_barra, "Mat_Tampa_Switch_Vermelha",   (0.85,  0.08,  0.09,  1.0), roughness=0.35)
    atribuir_cor(badge_texto, "Mat_Badge_Texto_Branco",      (0.95,  0.96,  0.97,  1.0), roughness=0.35)

    return [badge_fundo, badge_borda, badge_barra, badge_texto]


# ==============================================================================
# 4B. BADGE NEOFETCH DE SPECS DO PC (03A, CANTO INFERIOR ESQUERDO) — 4 CORES PLANAS!
#     - 21A_Specs_Fundo_Preto (preto fosco, press-fit 2.0 mm em 03A)
#     - 21B_Specs_Borda_Cinza (borda cinza 1.0 mm rente a Y = -152.0 mm)
#     - 21C_Specs_Icones_Vermelhos (CPU chip, GPU card+fan, RAM stick, logo CachyOS!)
#     - 21D_Specs_Texto_Branco ("i5-8250U", "MX130", "4GB RAM", "CachyOS")
# ==============================================================================
def criar_badge_neofetch_specs_e_cavidade(painel_03a):
    y_ext = y_ext_frente  # -152.0 mm
    r_canto = 1.4
    esp_inlay = 0.6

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

    cx = SPECS_BADGE_X_CENTRO
    cz = SPECS_BADGE_Z_CENTRO
    lx_cav = SPECS_BADGE_LARG_X
    az_cav = SPECS_BADGE_ALT_Z

    # 1. Cavidade cega de 2.0 mm em 03A (canto inferior esquerdo)
    pts_cav = _pts_retangulo_arredondado(cx, cz, lx_cav, az_cav, r_canto, 8)
    cav = _extrudar_xz("Cav_Specs_Temp", pts_cav, y_ext - 0.4, y_ext + BADGE_PROF_CAV)
    aplicar_booleana(painel_03a, cav, 'DIFFERENCE', rapido_manifold=True)

    # 2. 21A: Fundo preto plano (recuado 0.04 mm p/ zero z-fighting na viewport)
    lx_b = lx_cav - 2.0 * BADGE_FOLGA
    az_b = az_cav - 2.0 * BADGE_FOLGA
    pts_ext = _pts_retangulo_arredondado(cx, cz, lx_b, az_b, r_canto - 0.12, 8)
    specs_fundo = _extrudar_xz("21A_Specs_Fundo_Preto", pts_ext, y_ext + 0.04, y_ext + BADGE_PROF_CAV)

    # 3. 21B: Borda cinza plana (1.0 mm)
    esp_borda = 1.0
    specs_borda = _extrudar_xz("21B_Specs_Borda_Cinza", pts_ext, y_ext, y_ext + esp_inlay)
    pts_int = _pts_retangulo_arredondado(
        cx, cz, lx_b - 2.0 * esp_borda, az_b - 2.0 * esp_borda, max(0.5, r_canto - esp_borda), 8
    )
    miolo = _extrudar_xz("Miolo_Specs_Temp", pts_int, y_ext - 0.5, y_ext + esp_inlay + 0.5)
    aplicar_booleana(specs_borda, miolo, 'DIFFERENCE', rapido_manifold=True)

    # 4. 21C: 4 Ícones vetoriais compactos (vermelho — mesma paleta de 4 cores e tamanho 34.0 x 10.5 mm da badge 19!)
    #    Padding 100% simétrico nas duas pontas (~1.3 mm esq/dir dentro da borda cinza [-61.85, -30.15])!
    x_ic1 = cx - 13.30  # -59.30 mm
    x_ic2 = cx +  2.15  # -43.85 mm
    z_l1  = cz +  1.88  #  33.38 mm
    z_l2  = cz -  1.88  #  29.62 mm
    y0, y1 = y_ext, y_ext + esp_inlay

    bm_ic = bmesh.new()

    # 4.1 - Ícone CPU (i5-8250U): chip compacto + 8 pinos
    _adicionar_faixa_polilinha_bm(bm_ic, _pts_retangulo_arredondado(x_ic1, z_l1, 1.38, 1.38, 0.20, 4), True, 0.36, y0, y1, 'XZ')
    _adicionar_poligono_cheio_bm(bm_ic, _pts_retangulo_arredondado(x_ic1, z_l1, 0.54, 0.54, 0.10, 3), y0, y1, 'XZ')
    for off in (-0.36, 0.36):
        _adicionar_poligono_cheio_bm(bm_ic, _pts_retangulo_arredondado(x_ic1 + off, z_l1 + 1.12, 0.26, 0.42, 0.06, 2), y0, y1, 'XZ')
        _adicionar_poligono_cheio_bm(bm_ic, _pts_retangulo_arredondado(x_ic1 + off, z_l1 - 1.12, 0.26, 0.42, 0.06, 2), y0, y1, 'XZ')
        _adicionar_poligono_cheio_bm(bm_ic, _pts_retangulo_arredondado(x_ic1 - 1.12, z_l1 + off, 0.42, 0.26, 0.06, 2), y0, y1, 'XZ')
        _adicionar_poligono_cheio_bm(bm_ic, _pts_retangulo_arredondado(x_ic1 + 1.12, z_l1 + off, 0.42, 0.26, 0.06, 2), y0, y1, 'XZ')

    # 4.2 - Ícone GPU (MX130): placa de vídeo compacta (espelho lateral + 2 ventoinhas + PCIe!)
    _adicionar_faixa_polilinha_bm(
        bm_ic,
        [(x_ic2 - 1.46, z_l1 + 0.94), (x_ic2 - 1.22, z_l1 + 0.94), (x_ic2 - 1.22, z_l1 - 0.94)],
        False, 0.28, y0, y1, 'XZ'
    )
    _adicionar_faixa_polilinha_bm(
        bm_ic, _pts_retangulo_arredondado(x_ic2 + 0.12, z_l1 + 0.09, 2.28, 1.36, 0.18, 4), True, 0.30, y0, y1, 'XZ'
    )
    for dx_fan in (-0.38, 0.62):
        _adicionar_faixa_polilinha_bm(
            bm_ic, _pts_arco(x_ic2 + dx_fan, z_l1 + 0.09, 0.38, 0.0, 360.0, 14)[:-1], True, 0.24, y0, y1, 'XZ'
        )
        _adicionar_poligono_cheio_bm(
            bm_ic, _pts_arco(x_ic2 + dx_fan, z_l1 + 0.09, 0.14, 0.0, 360.0, 8)[:-1], y0, y1, 'XZ'
        )
    _adicionar_poligono_cheio_bm(
        bm_ic, _pts_retangulo_arredondado(x_ic2 - 0.06, z_l1 - 0.86, 1.28, 0.24, 0.05, 2), y0, y1, 'XZ'
    )

    # 4.3 - Ícone RAM (4GB): pente DIMM horizontal compacto + 3 chips + contatos
    _adicionar_faixa_polilinha_bm(bm_ic, _pts_retangulo_arredondado(x_ic1, z_l2 + 0.15, 2.48, 1.24, 0.20, 4), True, 0.34, y0, y1, 'XZ')
    for dx_ch in (-0.66, 0.0, 0.66):
        _adicionar_poligono_cheio_bm(bm_ic, _pts_retangulo_arredondado(x_ic1 + dx_ch, z_l2 + 0.15, 0.38, 0.50, 0.06, 2), y0, y1, 'XZ')
    for dx_p in (-0.82, -0.32, 0.32, 0.82):
        _adicionar_poligono_cheio_bm(bm_ic, _pts_retangulo_arredondado(x_ic1 + dx_p, z_l2 - 0.78, 0.28, 0.30, 0.05, 2), y0, y1, 'XZ')

    # 4.4 - Ícone CachyOS: logo geométrico hexagonal aberto em "C" + 2 pontos
    r_c = 0.94
    pts_cachy = [
        (x_ic2 + r_c * math.cos(math.radians(ang)), z_l2 + r_c * math.sin(math.radians(ang)))
        for ang in (42.0, 90.0, 150.0, 210.0, 270.0, 318.0)
    ]
    _adicionar_faixa_polilinha_bm(bm_ic, pts_cachy, False, 0.44, y0, y1, 'XZ')
    _adicionar_poligono_cheio_bm(bm_ic, _pts_arco(x_ic2 + 0.72, z_l2 + 0.24, 0.22, 0.0, 360.0, 10)[:-1], y0, y1, 'XZ')
    _adicionar_poligono_cheio_bm(bm_ic, _pts_arco(x_ic2 + 0.94, z_l2 - 0.32, 0.17, 0.0, 360.0, 10)[:-1], y0, y1, 'XZ')

    bmesh.ops.recalc_face_normals(bm_ic, faces=bm_ic.faces[:])
    mesh_ic = bpy.data.meshes.new("21C_Specs_Icones_Vermelhos_Mesh")
    bm_ic.to_mesh(mesh_ic)
    bm_ic.free()
    specs_icones = bpy.data.objects.new("21C_Specs_Icones_Vermelhos", mesh_ic)
    bpy.context.collection.objects.link(specs_icones)

    # 5. 21D: Textos brancos compactos alinhados à esquerda com padding simétrico (~1.4 mm nas duas pontas!)
    x_t1 = x_ic1 + 2.00   # -57.30 mm
    x_t2 = x_ic2 + 2.00   # -41.85 mm
    specs_txts = [
        _criar_texto_ttf_obj(
            "Specs_Txt_CPU", "i5-8250U", 'XZ', x_t1, z_l1, y0, y1,
            alt_alvo_mm=1.88, escala_u=0.95, espelhar_u=False,
            fontes=('segoeuib.ttf', 'arialbd.ttf'), espacamento=1.01, resolucao=6, alinhar_u='LEFT'
        ),
        _criar_texto_ttf_obj(
            "Specs_Txt_GPU", "MX130", 'XZ', x_t2, z_l1, y0, y1,
            alt_alvo_mm=1.88, escala_u=0.96, espelhar_u=False,
            fontes=('segoeuib.ttf', 'arialbd.ttf'), espacamento=1.01, resolucao=6, alinhar_u='LEFT'
        ),
        _criar_texto_ttf_obj(
            "Specs_Txt_RAM", "4GB", 'XZ', x_t1, z_l2, y0, y1,
            alt_alvo_mm=1.88, escala_u=0.96, espelhar_u=False,
            fontes=('segoeuib.ttf', 'arialbd.ttf'), espacamento=1.01, resolucao=6, alinhar_u='LEFT'
        ),
        _criar_texto_ttf_obj(
            "Specs_Txt_OS", "CachyOS", 'XZ', x_t2, z_l2 - 0.18, y0, y1,
            alt_alvo_mm=2.34, escala_u=0.94, espelhar_u=False,
            fontes=('segoeuib.ttf', 'arialbd.ttf'), espacamento=1.01, resolucao=6, alinhar_u='LEFT'
        ),
    ]
    specs_texto = unir_objetos(specs_txts)
    specs_texto.name = "21D_Specs_Texto_Branco"

    # Rebaixar 0.65 mm no fundo preto (21A) sequencialmente para borda, ícones e texto
    for src_obj in (specs_borda, specs_icones, specs_texto):
        cp = src_obj.copy()
        cp.data = src_obj.data.copy()
        bpy.context.collection.objects.link(cp)
        bm_c = bmesh.new()
        bm_c.from_mesh(cp.data)
        for v in bm_c.verts:
            if v.co.y < y_ext + 0.15:
                v.co.y = y_ext - 0.35
            elif v.co.y > y_ext + esp_inlay - 0.15:
                v.co.y = y_ext + esp_inlay + 0.06
        bm_c.to_mesh(cp.data)
        bm_c.free()
        aplicar_booleana(specs_fundo, cp, 'DIFFERENCE')

    atribuir_cor(specs_fundo,  "Mat_Gabinete_PETG_Preto",   (0.045, 0.048, 0.052, 1.0), roughness=0.42)
    atribuir_cor(specs_borda,  "Mat_Badge_Borda_Cinza",     (0.45,  0.47,  0.51,  1.0), roughness=0.38)
    atribuir_cor(specs_icones, "Mat_Tampa_Switch_Vermelha", (0.85,  0.08,  0.09,  1.0), roughness=0.35)
    atribuir_cor(specs_texto,  "Mat_Badge_Texto_Branco",    (0.95,  0.96,  0.97,  1.0), roughness=0.35)

    return [specs_fundo, specs_borda, specs_icones, specs_texto]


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
