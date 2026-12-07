# ==============================================================================
# LOADER PERMANENTE PARA O BLENDER (COLE UMA ÚNICA VEZ NA ABA "SCRIPTING"!)
# Nunca mais precisa re-colar: toda a lógica fica em builder.py e recarrega
# automaticamente do disco sempre que você pressionar Alt + P!
# ==============================================================================
import os
import sys
import importlib
import bpy

PASTA_PROJETO_PADRAO = r"c:\Users\Eduardo\Desktop\Pessoal\gabinete3D"
try:
    _arq_atual = bpy.data.filepath or __file__
    _dir_detectado = os.path.dirname(os.path.abspath(_arq_atual))
    PASTA_PROJETO = _dir_detectado if os.path.exists(os.path.join(_dir_detectado, "builder.py")) else PASTA_PROJETO_PADRAO
except Exception:
    PASTA_PROJETO = PASTA_PROJETO_PADRAO

if PASTA_PROJETO not in sys.path:
    sys.path.insert(0, PASTA_PROJETO)

import builder
importlib.reload(builder)


def construir_gabinete_completo():
    builder.construir_gabinete_completo()


if __name__ == "__main__":
    construir_gabinete_completo()
