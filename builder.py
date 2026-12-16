# ==============================================================================
# ORQUESTRADOR DE CONSTRUÇÃO DO GABINETE 3D (RECARREGADO AUTOMATICAMENTE PELO main.py)
# Projeto: EMP Mk1 — Mini PC / Console (Placa-Mãe Acer Aspire A515-51G LA-E892P)
# ==============================================================================
import importlib
import bpy

import config
import utils
import vetorizar_stencil
import decoracao
import io_modular
import modulos_internos
import paineis
import referencias
import testes


def recarregar_todos_modulos():
    for mod in (config, utils, vetorizar_stencil, decoracao, io_modular, modulos_internos, paineis, referencias, testes):
        importlib.reload(mod)


def construir_gabinete_completo():
    recarregar_todos_modulos()

    # A. Limpar e configurar cena em milímetros (Snap desativado por padrão)
    utils.configurar_cena_limpa()

    # B. Criar os 16 painéis estruturais principais
    paineis_dict, paineis_lista, pinos_map, furos_map = paineis.criar_paineis_estruturais()

    # C. Criar módulos internos e registrar furos nos painéis correspondentes
    modulos_lista = []

    # C.1 - 4 Pezinhos Modulares (08A..08D)
    modulos_lista.extend(
        modulos_internos.criar_todos_pezinhos(paineis_dict["01A"], paineis_dict["01B"], furos_map)
    )

    # C.2 - 4 Suportes Snap-Fit das Ventoinhas de 120 mm FUNDIDOS em 01A/01B/02A/02B + Exaustor do Radiador
    modulos_lista.extend(
        modulos_internos.criar_suportes_fans_e_exaustor(
            paineis_dict["01A"], paineis_dict["01B"],
            paineis_dict["02A"], paineis_dict["02B"],
            paineis_dict["05C"], paineis_dict["06C"],
            paineis_dict["05D"], paineis_dict["06D"],
            pinos_map, furos_map
        )
    )

    # C.2B - 2 Suportes Superiores Compactos para Controles de Xbox 360 / Series (20A e 20B em 02A/02B)
    modulos_lista.extend(
        modulos_internos.criar_suportes_controles_xbox_topo(
            paineis_dict["02A"], paineis_dict["02B"], furos_map
        )
    )

    # C.3 - Módulo Deslizante Superior de Botões + USB/P2/LEDs (10) e Trava em "L" (16)
    mod_topo_io, coords_usb_gab = io_modular.criar_modulo_slide_topo_io(
        "10_Modulo_Slide_Topo_IO_Botoes",
        config.X_INI_MOD_TOPO, config.X_FIM_MOD_TOPO,
        config.y_io_topo, config.z_topo_c,
        config.x_junta_dir - config.ESP_PILAR_DIR_USB,
        x_bot=config.X_BOTAO_POWER, pino_dir_na_parede=True
    )
    modulos_lista.append(mod_topo_io)

    x_ini_u, x_deg_u, x_fim_u, y_io_u, y_pcb_u = coords_usb_gab
    trava_usb_l = io_modular.criar_trava_usb_p2_medidas_caderno(
        "16_Trava_Formato_L_Placa_USB_P2",
        x_ini_u, x_deg_u, x_fim_u, y_io_u, y_pcb_u,
        config.z_junta_topo, -1.0,
        pino_dir_na_parede=True, painel_lat_dir=paineis_dict["06C"], furos_map=furos_map
    )
    modulos_lista.append(trava_usb_l)

    # C.4 - Módulo Deslizante do Espelho Traseiro de I/O da Placa-Mãe (11)
    mod_espelho_tras = io_modular.criar_modulo_slide_espelho_traseiro()
    modulos_lista.append(mod_espelho_tras)

    # C.5 - Suporte da Fonte em 2 Abraçadeiras em "U" Parafusadas (4x M2.5 x 7 mm em 06B)
    modulos_lista.extend(
        modulos_internos.criar_abracadeiras_fonte_parafusadas(
            paineis_dict["06B"], furos_map, incluir_enrolador=True
        )
    )

    # C.5B - Suporte Parafusado do Módulo Step-Down DC-DC (2x M2.5 x 7 mm na Frente 03B)
    modulos_lista.append(
        modulos_internos.criar_suporte_stepdown_parafusado(
            frontal_sup=paineis_dict["03B"], furos_map=furos_map
        )
    )

    # C.6 - Prendedores de Cabo de 4.2 mm na Parede Direita (14A e 14B)
    z_prendedores = 59.5
    modulos_lista.append(
        modulos_internos.criar_prendedor_fio_42mm_modular(
            "14A_Prendedor_Cabo_42mm_01", config.x_junta_dir, -55.0, z_prendedores,
            painel_lat_alvo=paineis_dict["06A"], furos_map=furos_map
        )
    )
    modulos_lista.append(
        modulos_internos.criar_prendedor_fio_42mm_modular(
            "14B_Prendedor_Cabo_42mm_02", config.x_junta_dir, -105.0, z_prendedores,
            painel_lat_alvo=paineis_dict["06A"], furos_map=furos_map
        )
    )

    # C.7 - 4 Standoffs Fêmea Calibrados da Placa-Mãe FUNDIDOS diretamente em 05A..05D (P1, P2, P5, P6)
    modulos_lista.extend(
        modulos_internos.criar_standoffs_placa_mae(
            paineis_dict["05A"], paineis_dict["05B"],
            paineis_dict["05C"], paineis_dict["05D"],
            pinos_map, furos_map
        )
    )

    # C.8 - Suporte de Chão do DC Jack + Plugue em "L" 90° (15)
    sup_dc_chao = modulos_internos.criar_suporte_chao_dc_jack_33mm(
        "15_Suporte_Chao_DC_Jack_33mm",
        config.x_junta_dir, -135.0, config.z_junta_base,
        painel_chao_alvo=paineis_dict["01A"], furos_map=furos_map
    )
    modulos_lista.append(sup_dc_chao)

    # D. Aplicar Espigas (Pinos/Furos) e as 16 Cavidades Cegas de Travas Borboleta nos Painéis
    paineis.aplicar_espigas_e_cavidades_borboleta(paineis_dict, paineis_lista, pinos_map, furos_map)

    # D.2 - Acabamento Estético: Arte Externa (Mapa Náutico + Black Flag), 2 Badges Planas (03A) e Chanfros 45°!
    decoracao.aplicar_arte_externa_gabinete(paineis_dict)
    badge_pecas = decoracao.criar_badge_assinatura_e_cavidade(paineis_dict["03A"])
    badge_pecas += decoracao.criar_badge_neofetch_specs_e_cavidade(paineis_dict["03A"])
    decoracao.aplicar_chanfros_externos_gabinete(paineis_dict, mod_topo_io=mod_topo_io)

    # E. Gerar as 16 Travas Borboleta separadas (deitadas no plano XY em Z = 0)
    travas_borboleta = modulos_internos.criar_todas_travas_borboleta_separadas()

    # F. Modelos de Referência 3D (Placa-Mãe, Switch, Step-Down e Plaquinha USB)
    refs_lista = referencias.criar_modelos_referencia() if config.MOSTRAR_MODELOS_REFERENCIA else []

    # G. Peças de Teste Independentes (Grade organizada a +250 mm do gabinete, longe do grafo)
    pecas_teste = testes.criar_pecas_de_teste()

    # H. Aplicar material PETG Preto Fosco em todas as peças impressas do gabinete (preservando cores da badge!)
    cor_petg_preto = (0.045, 0.048, 0.052, 1.0)
    for obj in paineis_lista + modulos_lista + travas_borboleta + pecas_teste:
        utils.atribuir_cor(obj, "Mat_Gabinete_PETG_Preto", cor_petg_preto, roughness=0.42)

    # I. Organizar todos os objetos em Coleções limpas no Outliner do Blender
    for obj in paineis_lista:
        utils.mover_para_colecao(obj, "01_Paineis_Estruturais")
    for obj in modulos_lista + badge_pecas:
        utils.mover_para_colecao(obj, "02_Modulos_Internos_e_IO")
    for obj in travas_borboleta:
        utils.mover_para_colecao(obj, "03_Travas_Borboleta")
    for obj in refs_lista:
        utils.mover_para_colecao(obj, "04_Modelos_Referencia")
    for obj in pecas_teste:
        utils.mover_para_colecao(obj, "05_Pecas_de_Teste")

    bpy.ops.object.select_all(action='DESELECT')
    print(f"Gabinete 3D {config.NOME_PROJETO} gerado com sucesso (Arte: {config.ESTILO_ARTE_EXTERNA})!")
