# ==============================================================================
# LOADER PERMANENTE PARA O BLENDER (COLE UMA ÚNICA VEZ NA ABA "SCRIPTING"!)
# Nunca mais precisa re-colar: toda a lógica fica em builder.py e recarrega
# automaticamente do disco sempre que você pressionar Alt + P!
# ==============================================================================
import os
import sys
import importlib
import bpy

_CANDIDATOS = [
    os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else "",
    os.path.dirname(os.path.abspath(bpy.data.filepath)) if bpy.data.filepath else "",
    "/home/eduardo/Projetos/gabinete3D",
    os.path.expanduser("~/Projetos/gabinete3D"),
    r"c:\Users\Eduardo\Desktop\Pessoal\gabinete3D",
]
PASTA_PROJETO = next(
    (p for p in _CANDIDATOS if p and os.path.exists(os.path.join(p, "builder.py"))),
    "/home/eduardo/Projetos/gabinete3D",
)

if PASTA_PROJETO not in sys.path:
    sys.path.insert(0, PASTA_PROJETO)

import builder
importlib.reload(builder)


def construir_gabinete_completo():
    builder.construir_gabinete_completo()


if __name__ == "__main__":
    construir_gabinete_completo()
