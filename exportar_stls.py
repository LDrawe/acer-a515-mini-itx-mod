# ==============================================================================
# EXPORTADOR AUTOMÁTICO DE STLs PRONTOS PARA FATIAR (Bambu Studio / OrcaSlicer)
# - Constrói o gabinete completo, gira cada peça para a orientação ÓTIMA DE IMPRESSÃO
#   (zero suportes onde possível, face externa/badges deitadas na mesa em Z = 0!)
# - Salva tudo organizado em gabinete3D/stl_impressao/
#
# COMO RODAR:
#   No terminal:
#     & "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b -P "c:\Users\Eduardo\Desktop\Pessoal\gabinete3D\exportar_stls.py"
#   Ou direto no Blender (Scripting -> abrir exportar_stls.py -> Alt + P).
# ==============================================================================
import os
import sys
import math
import bpy
from mathutils import Euler, Vector

PASTA_PROJETO = os.path.dirname(os.path.abspath(__file__))
if PASTA_PROJETO not in sys.path:
    sys.path.insert(0, PASTA_PROJETO)

import main


def _rotacao_impressao_rad(nome):
    """
    Retorna a rotação (rx, ry, rz) em graus para colocar cada peça na melhor face
    de apoio na mesa de impressão (Z = 0, mínimo/zero suportes!):
    """
    # Base (01A/B): face externa (-Z) já está p/ baixo -> 0° (pinos/cavidades p/ cima!)
    if nome.startswith(("01A_", "01B_")):
        return (0.0, 0.0, 0.0)
    # Topo (02A/B): virar 180° em X -> face externa (+Z) na mesa, cavidades p/ cima!
    if nome.startswith(("02A_", "02B_")):
        return (180.0, 0.0, 0.0)
    # Frente (03A/B): deitar face externa (-Y) na mesa (+90° em X) -> cavidades e topografia perfeitas!
    if nome.startswith(("03A_", "03B_")):
        return (90.0, 0.0, 0.0)
    # Traseira (04A/B): deitar face externa (+Y) na mesa (-90° em X)
    if nome.startswith(("04A_", "04B_")):
        return (-90.0, 0.0, 0.0)
    # Lateral Esquerda (05A..D): deitar face externa (-X) na mesa (-90° em Y) -> standoffs crescem retos p/ cima!
    if nome.startswith(("05A_", "05B_", "05C_", "05D_")):
        return (0.0, -90.0, 0.0)
    # Lateral Direita (06A..D): deitar face externa (+X) na mesa (+90° em Y)
    if nome.startswith(("06A_", "06B_", "06C_", "06D_")):
        return (0.0, 90.0, 0.0)
    # Molduras Fan Base (09A/B): já estão na orientação certa (colar plano p/ baixo, garras p/ cima!)
    if nome.startswith(("09A_", "09B_")):
        return (0.0, 0.0, 0.0)
    # Molduras Fan Topo (09C/D): virar 180° em X -> colar plano na mesa, garras p/ cima (0 suportes!)
    if nome.startswith(("09C_", "09D_")):
        return (180.0, 0.0, 0.0)
    # Módulo Superior I/O (10): virar 180° em X -> face externa c/ ícones para baixo na mesa
    if nome.startswith("10_"):
        return (180.0, 0.0, 0.0)
    # Espelho Traseiro I/O (11): face externa (+Y) para baixo na mesa (-90° em X)
    if nome.startswith("11_"):
        return (-90.0, 0.0, 0.0)
    # Badges 4 cores (19A..D e 21A..D): FACE COLORIDA (-Y) PARA BAIXO NA MESA (+90° em X -> acabamento liso PEI!)
    if nome.startswith(("19A_", "19B_", "19C_", "19D_", "21A_", "21B_", "21C_", "21D_")):
        return (90.0, 0.0, 0.0)
    # Suportes laterais Xbox 360 (20A/B): deitar de lado (+90° em X) -> camadas acompanham os ganchos (máx. força, 0 suportes!)
    if nome.startswith(("20A_", "20B_")):
        return (90.0, 0.0, 0.0)
    # Abraçadeiras da fonte (07A/B): deitar no plano de encaixe da parede direita (+90° em Y)
    if nome.startswith(("07A_", "07B_")):
        return (0.0, 90.0, 0.0)
    # Suporte Step-Down (18): face de encosto frontal (-Y) na mesa (+90° em X)
    if nome.startswith("18_"):
        return (90.0, 0.0, 0.0)
    # Trava em "L" (16): deitar lateral plana no plano XY (+90° em X -> 0 suportes!)
    if nome.startswith("16_"):
        return (90.0, 0.0, 0.0)
    # Pés (08A..D), Prendedores (14A/B), DC Jack (15), Borboletas (17A..P), Testes: orientação natural
    return (0.0, 0.0, 0.0)


def _subpasta_destino(nome):
    if nome.startswith(("01", "02", "03", "04", "05", "06")):
        return "01_paineis"
    if nome.startswith("17"):
        return "03_borboletas"
    if nome.startswith(("19", "21")):
        return "04_badges_4cores"
    if nome.startswith("TESTE_"):
        return "05_testes"
    return "02_modulos"


def exportar_todos_stls():
    main.construir_gabinete_completo()
    pasta_saida = os.path.join(PASTA_PROJETO, "stl_impressao")
    for sub in ("01_paineis", "02_modulos", "03_borboletas", "04_badges_4cores", "05_testes"):
        os.makedirs(os.path.join(pasta_saida, sub), exist_ok=True)

    # Exportar cada peça imprimível (ignora modelos de referência REF_*)
    total = 0
    for obj in list(bpy.data.objects):
        if obj.type != 'MESH' or obj.name.startswith("REF_"):
            continue

        # Criar cópia temporária para girar e assentar em (X=0, Y=0, Z_min=0) sem mexer na cena original
        cp = obj.copy()
        cp.data = obj.data.copy()
        bpy.context.collection.objects.link(cp)

        rx, ry, rz = _rotacao_impressao_rad(obj.name)
        cp.rotation_euler = Euler((math.radians(rx), math.radians(ry), math.radians(rz)), 'XYZ')
        bpy.context.view_layer.update()

        # Para as 4 peças de cada badge (19A..D e 21A..D), NÃO centralizar individualmente em XY
        # para que no fatiador (Import as single object / multi-part) elas caiam 100% alinhadas!
        eh_badge = obj.name.startswith(("19", "21"))
        coords = [cp.matrix_world @ Vector(c) for c in cp.bound_box]
        z_min = min(v.z for v in coords)
        if not eh_badge:
            cx = (min(v.x for v in coords) + max(v.x for v in coords)) * 0.5
            cy = (min(v.y for v in coords) + max(v.y for v in coords)) * 0.5
            cp.location -= Vector((cx, cy, z_min))
        else:
            # Alinhar apenas Z_min da badge inteira (face colorida em Z = 0.0 mm!)
            # Como 19A/21A é recuado 0.04 mm, usamos referência exata da face Y=-152.0 girada +90° em X -> Z = +152.0
            cp.location -= Vector((0.0, 0.0, 152.0))
            if obj.name.startswith(("19A_", "21A_")):
                # Z_min fica em +0.04 mm (ou 0.00 mm alinhado com 19B/C/D)
                pass
        bpy.context.view_layer.update()

        bpy.ops.object.select_all(action='DESELECT')
        cp.select_set(True)
        bpy.context.view_layer.objects.active = cp

        caminho_stl = os.path.join(pasta_saida, _subpasta_destino(obj.name), f"{obj.name}.stl")
        bpy.ops.wm.stl_export(filepath=caminho_stl, export_selected_objects=True, ascii_format=False)
        bpy.data.objects.remove(cp, do_unlink=True)
        total += 1

    print(f"EXPORTACAO CONCLUIDA: {total} arquivos STL prontos em {pasta_saida}")


if __name__ == "__main__":
    exportar_todos_stls()
