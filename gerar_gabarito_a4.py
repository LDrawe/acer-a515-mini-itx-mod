# ==============================================================================
# GERADOR DE GABARITO VETORIAL 1:1 EM FOLHA A4 (PLANO CARTESIANO EM MILÍMETROS)
# Lê as coordenadas exatas diretamente de config.py e gera:
#   gabarito_placa_A4_1x1.pdf
#
# IMPRESSÃO: Sempre selecionar "Tamanho real" / "Escala 100%" (NÃO "Ajustar à página").
# ==============================================================================
import math
import os
import sys

PASTA_ATUAL = os.path.dirname(os.path.abspath(__file__))
if PASTA_ATUAL not in sys.path:
    sys.path.insert(0, PASTA_ATUAL)

import config

MM_TO_PT = 72.0 / 25.4
PAGE_W_MM = 297.0  # A4 Paisagem
PAGE_H_MM = 210.0

# Origem (0, 0) do Plano Cartesiano na página A4:
#   d_tras = 0 mm -> Borda reta traseira do I/O (à direita da folha, X_page = 272.0 mm)
#   z_rel  = 0 mm -> Borda reta inferior de 130 mm (Y_page = 34.0 mm)
# Assim, d_tras cresce para a ESQUERDA (0..250 mm) e z_rel cresce para CIMA (-15..155 mm),
# acompanhando exatamente a visão da placa-mãe com a CPU para cima e as portas I/O à direita!
ORIGIN_X_MM = 272.0
ORIGIN_Y_MM = 34.0

D_MIN, D_MAX = -10, 250   # mm ao longo do eixo horizontal (distância da borda traseira)
Z_MIN, Z_MAX = -15, 155   # mm ao longo do eixo vertical (altura a partir da borda inferior reta)


def pt(mm_val):
    return mm_val * MM_TO_PT


def to_page(d_tras_mm, z_rel_mm):
    """Converte (dist_da_borda_traseira, altura_da_base) em coordenadas PDF (pt)."""
    return pt(ORIGIN_X_MM - d_tras_mm), pt(ORIGIN_Y_MM + z_rel_mm)


def pdf_escape(text):
    return text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def draw_line(cmds, d1, z1, d2, z2):
    x1, y1 = to_page(d1, z1)
    x2, y2 = to_page(d2, z2)
    cmds.append(f"{x1:.3f} {y1:.3f} m {x2:.3f} {y2:.3f} l S")


def draw_rect_board(cmds, d_min, z_min, d_max, z_max, stroke=True, fill=False):
    x1, y1 = to_page(d_max, z_min)
    x2, y2 = to_page(d_min, z_max)
    w, h = x2 - x1, y2 - y1
    op = "B" if (stroke and fill) else ("f" if fill else "S")
    cmds.append(f"{x1:.3f} {y1:.3f} {w:.3f} {h:.3f} re {op}")


def draw_circle_board(cmds, dc, zc, radius_mm, segments=48):
    pts = []
    for i in range(segments):
        ang = 2.0 * math.pi * i / segments
        px, py = to_page(dc + radius_mm * math.cos(ang), zc + radius_mm * math.sin(ang))
        pts.append((px, py))
    cmds.append(f"{pts[0][0]:.3f} {pts[0][1]:.3f} m")
    for px, py in pts[1:]:
        cmds.append(f"{px:.3f} {py:.3f} l")
    cmds.append("h S")


def draw_text_pt(cmds, x_pt, y_pt, text, size_pt=7.0, rgb=(0.15, 0.15, 0.15)):
    r, g, b = rgb
    cmds.append(f"BT /F1 {size_pt:.2f} Tf {r:.3f} {g:.3f} {b:.3f} rg {x_pt:.3f} {y_pt:.3f} Td ({pdf_escape(text)}) Tj ET")


def draw_text_board(cmds, d_mm, z_mm, text, size_pt=7.0, dx_mm=0.0, dy_mm=0.0, rgb=(0.15, 0.15, 0.15)):
    x_pt, y_pt = to_page(d_mm, z_mm)
    draw_text_pt(cmds, x_pt + pt(dx_mm), y_pt + pt(dy_mm), text, size_pt=size_pt, rgb=rgb)


def construir_conteudo_pdf():
    cmds = []

    # 1. Sub-grade de 5 mm em todo o plano cartesiano
    cmds.append("q 0.22 w 0.87 0.87 0.87 RG [] 0 d")
    for d in range(D_MIN, D_MAX + 1, 5):
        if d % 10 != 0:
            draw_line(cmds, d, Z_MIN, d, Z_MAX)
    for z in range(Z_MIN, Z_MAX + 1, 5):
        if z % 10 != 0:
            draw_line(cmds, D_MIN, z, D_MAX, z)
    cmds.append("Q")

    # 2. Micro-grade de 1 mm (quadrado 16 x 16 mm) em volta de cada um dos 4 furos (P1, P2, P5, P6)
    cmds.append("q 0.14 w 0.86 0.86 0.92 RG [] 0 d")
    for cod, (yp, zp) in config.COORDENADAS_PARAFUSOS_PLACA.items():
        dc = config.y_borda_dir_pcb - yp
        zc = zp - config.z_base_pcb_real
        d0, d1 = int(round(dc)) - 8, int(round(dc)) + 8
        z0, z1 = int(round(zc)) - 8, int(round(zc)) + 8
        for d in range(d0, d1 + 1):
            draw_line(cmds, d, z0, d, z1)
        for z in range(z0, z1 + 1):
            draw_line(cmds, d0, z, d1, z)
    cmds.append("Q")

    # 3. Grade principal de 10 mm (1 cm) no plano cartesiano
    cmds.append("q 0.45 w 0.72 0.72 0.72 RG [] 0 d")
    for d in range(D_MIN, D_MAX + 1, 10):
        draw_line(cmds, d, Z_MIN, d, Z_MAX)
    for z in range(Z_MIN, Z_MAX + 1, 10):
        draw_line(cmds, D_MIN, z, D_MAX, z)
    cmds.append("Q")

    # 4. Eixos principais do Plano Cartesiano:
    #    - X = 0 mm (Borda reta traseira do I/O)
    #    - Z = 0 mm (Borda reta inferior de 130 mm)
    cmds.append("q 1.15 w 0.08 0.25 0.65 RG [] 0 d")
    draw_line(cmds, 0.0, Z_MIN, 0.0, Z_MAX)   # Eixo vertical X = 0 (Borda Traseira I/O)
    draw_line(cmds, D_MIN, 0.0, D_MAX, 0.0)   # Eixo horizontal Z = 0 (Borda Inferior Reta)
    cmds.append("Q")

    # Numeração dos eixos a cada 10 mm
    for d in range(0, D_MAX + 1, 10):
        draw_text_board(cmds, d, Z_MIN, f"{d}", size_pt=6.2, dx_mm=-2.4, dy_mm=-3.8, rgb=(0.15, 0.15, 0.15))
    for z in range(-10, Z_MAX + 1, 10):
        draw_text_board(cmds, D_MAX, z, f"{z}", size_pt=6.2, dx_mm=-7.8, dy_mm=-0.9, rgb=(0.15, 0.15, 0.15))

    draw_text_board(
        cmds, 125.0, Z_MIN,
        "Eixo X: Distancia a partir da Borda Traseira do I/O (mm)  |  0 -> 100 = 10,0 cm exatos",
        size_pt=7.2, dx_mm=-48.0, dy_mm=-8.5, rgb=(0.08, 0.25, 0.65)
    )
    draw_text_board(
        cmds, 0.0, Z_MAX,
        "X = 0 (Borda I/O)", size_pt=6.8, dx_mm=-11.0, dy_mm=2.0, rgb=(0.08, 0.25, 0.65)
    )
    draw_text_board(
        cmds, D_MIN, 0.0,
        "Z = 0", size_pt=6.8, dx_mm=1.2, dy_mm=-0.8, rgb=(0.08, 0.25, 0.65)
    )

    # 5. Contorno de referência da placa-mãe LA-E892P (ajustado pelo traçado de caneta real)
    contorno_dz = [
        (246.5, 0.0),
        (214.0, 0.0),
        (214.0, 4.4),
        (147.5, 4.4),
        (147.5, 0.0),
        (17.5,  0.0),
        (17.5, -5.0),
        (0.0,  -5.0),
        (0.0,  107.0),
        (26.5, 107.0),
        (50.0, 139.0),
        (196.0, 139.0),
        (196.0, 56.0),
        (210.0, 56.0),
        (214.0, 42.0),
        (246.5, 42.0),
    ]
    cmds.append("q 0.85 w 0.05 0.50 0.20 RG [4 2] 0 d")
    x0, y0 = to_page(*contorno_dz[0])
    cmds.append(f"{x0:.3f} {y0:.3f} m")
    for dp, zp in contorno_dz[1:]:
        px, py = to_page(dp, zp)
        cmds.append(f"{px:.3f} {py:.3f} l")
    cmds.append("h S Q")

    # 6. Marcação das 5 portas traseiras sobre a linha X = 0 (RJ45, USB-C, HDMI, USB 3.0, SD Card)
    portas_io = [
        ("RJ45",  config.z_rj45_real - config.z_base_pcb_real, config.COMP_CARCACA_RJ45),
        ("USB-C", config.z_usbc_real - config.z_base_pcb_real, config.ALT_USBC),
        ("HDMI",  config.z_hdmi_real - config.z_base_pcb_real, config.ALT_HDMI),
        ("USB3",  config.z_usb3_real - config.z_base_pcb_real, config.ALT_USB3),
        ("SD",    config.z_sd_real   - config.z_base_pcb_real, config.ALT_SD_NOMINAL),
    ]
    cmds.append("q 0.80 w 0.15 0.15 0.15 RG 0.92 0.95 1.00 rg [] 0 d")
    for nome_p, zc_p, alt_p in portas_io:
        draw_rect_board(cmds, -4.5, zc_p - alt_p / 2.0, 0.0, zc_p + alt_p / 2.0, stroke=True, fill=True)
    cmds.append("Q")
    for nome_p, zc_p, alt_p in portas_io:
        draw_text_board(cmds, -5.5, zc_p, nome_p, size_pt=6.2, dx_mm=0.5, dy_mm=-0.8, rgb=(0.1, 0.1, 0.1))

    # 7. Os 4 furos de fixação da placa-mãe (P1, P2, P5, P6) com mira + círculo real + base standoff
    for cod, (yp, zp) in config.COORDENADAS_PARAFUSOS_PLACA.items():
        dc = config.y_borda_dir_pcb - yp
        zc = zp - config.z_base_pcb_real
        diam_furo_pcb = 4.0 if cod in config.STANDOFFS_COM_COLARINHO else 3.0

        # Base do standoff (Ø 5.5 mm tracejado)
        cmds.append("q 0.55 w 0.85 0.35 0.05 RG [2 1.5] 0 d")
        draw_circle_board(cmds, dc, zc, config.DIAM_BASE_STANDOFF / 2.0)
        cmds.append("Q")

        # Furo real na placa (Ø 3.0 mm em P1/P2, Ø 4.0 mm em P5/P6) + cruz de mira no centro exato
        cmds.append("q 0.90 w 0.85 0.05 0.05 RG [] 0 d")
        draw_circle_board(cmds, dc, zc, diam_furo_pcb / 2.0)
        draw_line(cmds, dc - 5.5, zc, dc + 5.5, zc)
        draw_line(cmds, dc, zc - 5.5, dc, zc + 5.5)
        cmds.append("Q")

        # Rótulo com coordenada exata (mm)
        dy_lbl = 5.0 if zc > 80.0 else 5.5
        dx_lbl = -16.0 if cod in ("P1", "P2") else 4.5
        label = f"{cod} ({dc:.1f}, {zc:.1f}) D={diam_furo_pcb:.0f}mm"
        draw_text_board(cmds, dc, zc, label, size_pt=7.2, dx_mm=dx_lbl, dy_mm=dy_lbl, rgb=(0.75, 0.05, 0.05))

    # 8. Cabeçalho e instruções de conferência de escala
    draw_text_pt(
        cmds, pt(16.0), pt(PAGE_H_MM - 8.5),
        "GABARITO 1:1 PLACA-MAE ACER LA-E892P (PLANO CARTESIANO EM mm)  -  IMPRIMIR EM ESCALA 100% / TAMANHO REAL",
        size_pt=9.2, rgb=(0.05, 0.05, 0.05)
    )
    draw_text_pt(
        cmds, pt(16.0), pt(PAGE_H_MM - 13.5),
        "Grade: 10mm (sub-grade 5mm | micro-grade 1mm ao redor de P1, P2, P5, P6). Confira com a regua: 0->100mm = 10,0 cm nos dois eixos!",
        size_pt=7.2, rgb=(0.25, 0.25, 0.25)
    )

    return "\n".join(cmds).encode("latin-1")


def salvar_pdf(caminho_saida):
    stream = construir_conteudo_pdf()
    w_pt = pt(PAGE_W_MM)
    h_pt = pt(PAGE_H_MM)

    objs = [
        b"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n",
        b"2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n",
        (
            f"3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {w_pt:.3f} {h_pt:.3f}] "
            f"/Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>\nendobj\n"
        ).encode("latin-1"),
        b"4 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>\nendobj\n",
        (
            f"5 0 obj\n<< /Length {len(stream)} >>\nstream\n".encode("latin-1")
            + stream
            + b"\nendstream\nendobj\n"
        ),
    ]

    pdf = bytearray(b"%PDF-1.4\n")
    offsets = [0]
    for obj in objs:
        offsets.append(len(pdf))
        pdf.extend(obj)

    xref_pos = len(pdf)
    pdf.extend(f"xref\n0 {len(objs) + 1}\n".encode("latin-1"))
    pdf.extend(b"0000000000 65535 f \n")
    for off in offsets[1:]:
        pdf.extend(f"{off:010d} 00000 n \n".encode("latin-1"))

    pdf.extend(
        f"trailer\n<< /Size {len(objs) + 1} /Root 1 0 R >>\nstartxref\n{xref_pos}\n%%EOF\n".encode("latin-1")
    )

    with open(caminho_saida, "wb") as f:
        f.write(pdf)
    print(f"PDF 1:1 gerado com sucesso: {caminho_saida} ({len(pdf)} bytes)")


if __name__ == "__main__":
    saida = os.path.join(PASTA_ATUAL, "gabarito_placa_A4_1x1.pdf")
    salvar_pdf(saida)
