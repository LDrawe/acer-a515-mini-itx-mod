# ==============================================================================
# MODELOS DE REFERÊNCIA 3D (NÃO IMPRESSOS):
# - REF_01_Placa_Mae_Completa_Unica (Acer LA-E892P c/ Radiador, Blower, Heatpipe e I/O)
# - REF_02_Interruptor_Fans_12V (Interruptor Caça 12V 20A no Topo Traseiro 02B)
# - REF_03_StepDown_DC_Visor (Módulo Step-Down DC-DC 51x20x26.2 mm em 06C)
# - REF_04_Plaquinha_USB_P2_LEDs (Plaquinha em "L" c/ relevo do P2, vão 3.5 mm USBs, LEDs e FPC)
# ==============================================================================
import bpy
import math
from config import (
    ESP_PAREDE, X_FACE_PCB, ESP_PCB_PLACA, RAIO_FURO_PLACA,
    COORDENADAS_PARAFUSOS_PLACA,
    COMP_CARCACA_RJ45, ALT_CARCACA_RJ45_PLACA, COMP_FURO_CABO_RJ45,
    BORDA_BASE_CARCACA_RJ45, PROF_CASINHA_RJ45_Y,
    ALT_USBC, LARG_USBC, ALT_HDMI, ACIMA_PCB_HDMI, AFUNDADO_PCB_HDMI,
    ALT_USB3, LARG_TOTAL_USB3, ACIMA_PCB_USB3, AFUNDADO_PCB_USB3,
    ALT_SD, LARG_SD,
    PAREDE_Z_SWITCH_FAN, X_SWITCH_TOPO_TRAS, Y_SWITCH_TOPO_TRAS, PROF_CORPO_SWITCH_Z,
    X_STEPDOWN, Z_STEPDOWN, x_junta_dir, z_junta_topo, y_io_topo, y_junta_frente,
    LARG_USB2, DIST_ENTRE_BORDAS_USB2, DIST_BORDA_USB2_P2, DIST_BORDA_USB2_FIM_PCB,
    COMP_TOTAL_PLACA_USB_X, COMP_CAUDA_L_USB_X, LARG_CORPO_USB_Y, LARG_CAUDA_L_USB_Y,
    RAIO_FILLET_L_USB, VAO_PCB_LATERAL_USB_Z, VAO_PCB_ENTRE_USBS_Z,
    LARG_ENTALHE_P2_X, ALT_PAREDE_DIR_ENT_Z, ALT_PAREDE_ESQ_ENT_Z, LARG_ILHA_P2_X, ALT_ILHA_P2_Z,
    LARG_PECA_LED_X, PROF_PECA_LED_Y, ALT_TOTAL_LED_Z, PITCH_LEDS_X, ESP_PILAR_DIR_USB,
    z_base_pcb_real, y_borda_dir_pcb,
    z_rj45_real, z_usbc_real, z_hdmi_real, z_usb3_real, z_sd_real,
)
from utils import (
    atribuir_cor, unir_objetos,
    extrudar_perfil_2d_xz, extrudar_perfil_2d_yz, aplicar_booleana,
)


def criar_modelos_referencia():
    x_face_con = X_FACE_PCB
    x_face_cpu = X_FACE_PCB + ESP_PCB_PLACA
    y_tras_pcb = y_borda_dir_pcb
    y_frente_pcb = y_tras_pcb - 246.5   # Comprimento real calibrado na foto c/ régua (~246.5 mm)
    z_base_pcb = z_base_pcb_real

    # Contorno real validado pelo traçado de caneta no gabarito A4 (altura 139.0 mm)
    pts_pcb_exato = [
        (y_frente_pcb,                   z_base_pcb),
        (y_tras_pcb - 214.0,             z_base_pcb),
        (y_tras_pcb - 214.0,             z_base_pcb + 4.4),
        (y_tras_pcb - 147.5,             z_base_pcb + 4.4),
        (y_tras_pcb - 147.5,             z_base_pcb),
        (y_tras_pcb - 17.5,              z_base_pcb),
        (y_tras_pcb - 17.5,              z_base_pcb - 5.0),
        (y_tras_pcb,                     z_base_pcb - 5.0),
        (y_tras_pcb,                     z_base_pcb + 107.0),
        (y_tras_pcb - 26.5,              z_base_pcb + 107.0),
        (y_tras_pcb - 50.0,              z_base_pcb + 139.0),
        (y_tras_pcb - 196.0,             z_base_pcb + 139.0),
        (y_tras_pcb - 196.0,             z_base_pcb + 56.0),
        (y_tras_pcb - 210.0,             z_base_pcb + 56.0),
        (y_tras_pcb - 214.0,             z_base_pcb + 42.0),
        (y_frente_pcb,                   z_base_pcb + 42.0),
    ]
    pcb_obj = extrudar_perfil_2d_yz(
        "REF_PCB_Temp", pts_pcb_exato, x_face_con + (ESP_PCB_PLACA / 2.0), ESP_PCB_PLACA
    )

    cortes_pcb_ref = []
    for z_mm, alt_mm, comp_mm in [
        (z_rj45_real, COMP_FURO_CABO_RJ45, PROF_CASINHA_RJ45_Y),
        (z_hdmi_real, ALT_HDMI, 12.0),
        (z_usb3_real, ALT_USB3, 14.0),
    ]:
        bpy.ops.mesh.primitive_cube_add(
            size=1, location=(x_face_con + (ESP_PCB_PLACA / 2.0), y_tras_pcb - (comp_mm / 2.0) + 1.0, z_mm)
        )
        c_mm = bpy.context.active_object
        c_mm.scale = (ESP_PCB_PLACA * 4.0, comp_mm + 2.0, alt_mm + 0.2)
        cortes_pcb_ref.append(c_mm)

    for cod_p, (yp, zp) in COORDENADAS_PARAFUSOS_PLACA.items():
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=28, radius=RAIO_FURO_PLACA, depth=ESP_PCB_PLACA * 4.0,
            location=(x_face_con + (ESP_PCB_PLACA / 2.0), yp, zp),
            rotation=(0.0, math.pi / 2.0, 0.0)
        )
        cortes_pcb_ref.append(bpy.context.active_object)

    aplicar_booleana(pcb_obj, unir_objetos(cortes_pcb_ref), 'DIFFERENCE')
    atribuir_cor(pcb_obj, "Mat_PCB_Verde", (0.04, 0.42, 0.18, 1.0))

    y_rad_c = y_frente_pcb + 34.0
    z_ponta_mais_baixa = z_base_pcb - 5.0
    z_rad_topo = z_ponta_mais_baixa + 143.0
    alt_rad = 16.0
    z_rad_c = z_rad_topo - (alt_rad / 2.0)

    bpy.ops.mesh.primitive_cube_add(size=1, location=(x_face_cpu + 3.5, y_rad_c, z_rad_c))
    rad_corpo = bpy.context.active_object
    rad_corpo.scale = (13.0, 68.0, alt_rad)
    bpy.ops.object.transform_apply(scale=True)
    atribuir_cor(rad_corpo, "Mat_Radiador_Aluminio", (0.28, 0.30, 0.33, 1.0))

    y_fan70_c = y_frente_pcb + 36.0
    z_fan70_c = z_rad_topo - alt_rad - 35.0
    x_fan70_c = x_face_cpu + 3.2

    bpy.ops.mesh.primitive_cube_add(size=1, location=(x_fan70_c, y_fan70_c, z_fan70_c + 12.0))
    f70_topo = bpy.context.active_object
    f70_topo.scale = (9.5, 70.0, 46.0)

    bpy.ops.mesh.primitive_cylinder_add(
        vertices=48, radius=35.0, depth=9.5,
        location=(x_fan70_c, y_fan70_c, z_fan70_c), rotation=(0, math.pi / 2.0, 0)
    )
    f70_circ = bpy.context.active_object
    carcaca_70 = unir_objetos([f70_topo, f70_circ])

    bpy.ops.mesh.primitive_cylinder_add(
        vertices=40, radius=27.0, depth=8.0,
        location=(x_fan70_c + 2.5, y_fan70_c, z_fan70_c), rotation=(0, math.pi / 2.0, 0)
    )
    aplicar_booleana(carcaca_70, bpy.context.active_object, 'DIFFERENCE')

    bpy.ops.mesh.primitive_cylinder_add(
        vertices=32, radius=12.0, depth=8.5,
        location=(x_fan70_c + 1.0, y_fan70_c, z_fan70_c), rotation=(0, math.pi / 2.0, 0)
    )
    rotor_70 = bpy.context.active_object
    fan_7x7_final = unir_objetos([carcaca_70, rotor_70])
    atribuir_cor(fan_7x7_final, "Mat_Blower_Metal", (0.55, 0.58, 0.62, 1.0))

    pecas_cobre = []
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x_face_cpu + 1.8, y_frente_pcb + 102.0, z_base_pcb + 107.0))
    prato_gpu = bpy.context.active_object
    prato_gpu.scale = (2.5, 44.0, 34.0)
    pecas_cobre.append(prato_gpu)

    bpy.ops.mesh.primitive_cube_add(size=1, location=(x_face_cpu + 1.8, y_frente_pcb + 178.0, z_base_pcb + 73.0))
    prato_cpu = bpy.context.active_object
    prato_cpu.scale = (2.5, 36.0, 32.0)
    pecas_cobre.append(prato_cpu)

    pts_hp_exato = [
        (y_frente_pcb + 2.0,   z_rad_c - 2.0),
        (y_frente_pcb + 72.0,  z_rad_c - 2.0),
        (y_frente_pcb + 92.0,  z_base_pcb + 117.0),
        (y_frente_pcb + 135.0, z_base_pcb + 78.0),
        (y_frente_pcb + 206.0, z_base_pcb + 78.0),
        (y_frente_pcb + 212.0, z_base_pcb + 73.0),
        (y_frente_pcb + 206.0, z_base_pcb + 68.0),
        (y_frente_pcb + 130.0, z_base_pcb + 68.0),
        (y_frente_pcb + 86.0,  z_base_pcb + 107.0),
        (y_frente_pcb + 68.0,  z_rad_c - 11.0),
        (y_frente_pcb + 2.0,   z_rad_c - 11.0),
    ]
    tubo_hp = extrudar_perfil_2d_yz("Tubo_Heatpipe", pts_hp_exato, x_face_cpu + 4.2, 3.2)
    pecas_cobre.append(tubo_hp)

    obj_cobre = unir_objetos(pecas_cobre)
    atribuir_cor(obj_cobre, "Mat_Cobre_Real", (0.78, 0.38, 0.14, 1.0))

    cy_rj = PROF_CASINHA_RJ45_Y
    yc_rj = y_tras_pcb - (cy_rj / 2.0)
    bpy.ops.mesh.primitive_cube_add(
        size=1, location=(x_face_con - (ALT_CARCACA_RJ45_PLACA / 2.0), yc_rj, z_rj45_real)
    )
    con_rj45 = bpy.context.active_object
    con_rj45.scale = (ALT_CARCACA_RJ45_PLACA, cy_rj, COMP_CARCACA_RJ45)
    bpy.ops.object.transform_apply(scale=True)

    x_vao_rj = x_face_con - (ALT_CARCACA_RJ45_PLACA - BORDA_BASE_CARCACA_RJ45) + 1.5
    bpy.ops.mesh.primitive_cube_add(
        size=1, location=(x_vao_rj, yc_rj + 0.8, z_rj45_real)
    )
    vao_rj = bpy.context.active_object
    vao_rj.scale = (3.0, cy_rj, COMP_FURO_CABO_RJ45)
    aplicar_booleana(con_rj45, vao_rj, 'DIFFERENCE')
    atribuir_cor(con_rj45, "Mat_RJ45_Preto", (0.12, 0.13, 0.15, 1.0))

    y_borda_con = y_tras_pcb

    cy_uc = 9.5
    yc_uc = y_borda_con - (cy_uc / 2.0)
    r_ext_uc = LARG_USBC / 2.0
    dz_uc = (ALT_USBC / 2.0) - r_ext_uc
    xc_uc = x_face_con - r_ext_uc

    pts_ext_uc, pts_int_uc = [], []
    r_int_uc = r_ext_uc - 0.35
    for i in range(13):
        ang = math.pi * (i / 12.0)
        pts_ext_uc.append((xc_uc + r_ext_uc * math.cos(ang), (z_usbc_real + dz_uc) + r_ext_uc * math.sin(ang)))
        pts_int_uc.append((xc_uc + r_int_uc * math.cos(ang), (z_usbc_real + dz_uc) + r_int_uc * math.sin(ang)))
    for i in range(13):
        ang = math.pi + math.pi * (i / 12.0)
        pts_ext_uc.append((xc_uc + r_ext_uc * math.cos(ang), (z_usbc_real - dz_uc) + r_ext_uc * math.sin(ang)))
        pts_int_uc.append((xc_uc + r_int_uc * math.cos(ang), (z_usbc_real - dz_uc) + r_int_uc * math.sin(ang)))

    con_usbc = extrudar_perfil_2d_xz("REF_Conector_02_USBC_Oval", pts_ext_uc, yc_uc, cy_uc)
    corte_int_uc = extrudar_perfil_2d_xz("Corte_Int_USBC", pts_int_uc, yc_uc + 1.0, cy_uc)
    aplicar_booleana(con_usbc, corte_int_uc, 'DIFFERENCE')

    bpy.ops.mesh.primitive_cube_add(size=1, location=(xc_uc, yc_uc + 0.5, z_usbc_real))
    ling_uc = bpy.context.active_object
    ling_uc.scale = (0.6, cy_uc - 2.0, ALT_USBC - 2.4)
    con_usbc = unir_objetos([con_usbc, ling_uc])
    atribuir_cor(con_usbc, "Mat_Conector_Metal", (0.72, 0.75, 0.78, 1.0))

    cy_hd = 12.0
    yc_hd = y_borda_con - (cy_hd / 2.0)
    x_reta_ext = x_face_con - ACIMA_PCB_HDMI
    x_chanfro_int = x_face_con + AFUNDADO_PCB_HDMI
    meia_hd = ALT_HDMI / 2.0
    dx_ch, dz_ch = 1.5, 2.2

    pts_ext_hd = [
        (x_reta_ext, z_hdmi_real + meia_hd),
        (x_reta_ext, z_hdmi_real - meia_hd),
        (x_chanfro_int - dx_ch, z_hdmi_real - meia_hd),
        (x_chanfro_int, z_hdmi_real - meia_hd + dz_ch),
        (x_chanfro_int, z_hdmi_real + meia_hd - dz_ch),
        (x_chanfro_int - dx_ch, z_hdmi_real + meia_hd),
    ]
    esp_chapa_hd = 0.4
    pts_int_hd = [
        (x_reta_ext + esp_chapa_hd, z_hdmi_real + meia_hd - esp_chapa_hd),
        (x_reta_ext + esp_chapa_hd, z_hdmi_real - meia_hd + esp_chapa_hd),
        (x_chanfro_int - dx_ch - 0.2, z_hdmi_real - meia_hd + esp_chapa_hd),
        (x_chanfro_int - esp_chapa_hd, z_hdmi_real - meia_hd + dz_ch + 0.2),
        (x_chanfro_int - esp_chapa_hd, z_hdmi_real + meia_hd - dz_ch - 0.2),
        (x_chanfro_int - dx_ch - 0.2, z_hdmi_real + meia_hd - esp_chapa_hd),
    ]
    con_hdmi = extrudar_perfil_2d_xz("REF_Conector_03_HDMI_Chanfrado", pts_ext_hd, yc_hd, cy_hd)
    corte_int_hd = extrudar_perfil_2d_xz("Corte_Int_HDMI", pts_int_hd, yc_hd + 1.0, cy_hd)
    aplicar_booleana(con_hdmi, corte_int_hd, 'DIFFERENCE')

    bpy.ops.mesh.primitive_cube_add(
        size=1, location=((x_reta_ext + x_chanfro_int) / 2.0, yc_hd + 0.5, z_hdmi_real)
    )
    ling_hd = bpy.context.active_object
    ling_hd.scale = (0.9, cy_hd - 2.0, ALT_HDMI - 4.0)
    con_hdmi = unir_objetos([con_hdmi, ling_hd])
    atribuir_cor(con_hdmi, "Mat_Conector_Metal", (0.72, 0.75, 0.78, 1.0))

    cy_u3 = 14.0
    yc_u3 = y_borda_con - (cy_u3 / 2.0)
    x_ext_u3 = x_face_con - ACIMA_PCB_USB3
    x_int_u3 = x_face_con + AFUNDADO_PCB_USB3
    xc_u3 = (x_ext_u3 + x_int_u3) / 2.0

    bpy.ops.mesh.primitive_cube_add(size=1, location=(xc_u3, yc_u3, z_usb3_real))
    con_usb3 = bpy.context.active_object
    con_usb3.scale = (LARG_TOTAL_USB3, cy_u3, ALT_USB3)
    bpy.ops.object.transform_apply(scale=True)

    bpy.ops.mesh.primitive_cube_add(size=1, location=(xc_u3, yc_u3 + 1.0, z_usb3_real))
    vao_u3 = bpy.context.active_object
    vao_u3.scale = (LARG_TOTAL_USB3 - 0.8, cy_u3, ALT_USB3 - 0.8)
    aplicar_booleana(con_usb3, vao_u3, 'DIFFERENCE')

    bpy.ops.mesh.primitive_cube_add(size=1, location=(xc_u3 - 0.9, yc_u3 + 0.5, z_usb3_real))
    ling_u3 = bpy.context.active_object
    ling_u3.scale = (1.4, cy_u3 - 2.0, ALT_USB3 - 1.8)
    con_usb3 = unir_objetos([con_usb3, ling_u3])
    atribuir_cor(con_usb3, "Mat_Conector_Metal", (0.72, 0.75, 0.78, 1.0))

    cy_sd = 18.0
    yc_sd = y_borda_con - (cy_sd / 2.0)
    xc_sd = x_face_con - (LARG_SD / 2.0)

    bpy.ops.mesh.primitive_cube_add(size=1, location=(xc_sd, yc_sd, z_sd_real))
    con_sd = bpy.context.active_object
    con_sd.scale = (LARG_SD, cy_sd, ALT_SD)
    bpy.ops.object.transform_apply(scale=True)

    bpy.ops.mesh.primitive_cube_add(size=1, location=(xc_sd, yc_sd + 2.0, z_sd_real))
    fenda_sd = bpy.context.active_object
    fenda_sd.scale = (1.8, cy_sd, ALT_SD - 2.4)
    aplicar_booleana(con_sd, fenda_sd, 'DIFFERENCE')
    atribuir_cor(con_sd, "Mat_Conector_Metal", (0.72, 0.75, 0.78, 1.0))

    placa_unica = unir_objetos([
        pcb_obj, rad_corpo, fan_7x7_final, obj_cobre,
        con_rj45, con_usbc, con_hdmi, con_usb3, con_sd
    ])
    placa_unica.name = "REF_01_Placa_Mae_Completa_Unica"

    # Modelo de Referência 3D do Interruptor Caça 12V 20A (real: 28.0 x 15.7 x 20.0 mm) no Topo Traseiro 02B!
    z_topo_ext = z_junta_topo + ESP_PAREDE               # 230.0 mm
    z_assento_sw = z_topo_ext - PAREDE_Z_SWITCH_FAN      # 228.2 mm
    bpy.ops.mesh.primitive_cube_add(
        size=1, location=(X_SWITCH_TOPO_TRAS, Y_SWITCH_TOPO_TRAS, z_assento_sw - (PROF_CORPO_SWITCH_Z / 2.0))
    )
    sw_corpo = bpy.context.active_object
    sw_corpo.scale = (28.0, 15.7, PROF_CORPO_SWITCH_Z)
    atribuir_cor(sw_corpo, "Mat_RJ45_Preto", (0.12, 0.13, 0.15, 1.0))

    bpy.ops.mesh.primitive_cylinder_add(
        vertices=32, radius=11.5 / 2.0, depth=12.0,
        location=(X_SWITCH_TOPO_TRAS, Y_SWITCH_TOPO_TRAS, z_assento_sw + 6.0)
    )
    sw_rosca = bpy.context.active_object
    atribuir_cor(sw_rosca, "Mat_Conector_Metal", (0.72, 0.75, 0.78, 1.0))

    bpy.ops.mesh.primitive_cube_add(
        size=1, location=(X_SWITCH_TOPO_TRAS + 2.0, Y_SWITCH_TOPO_TRAS, z_topo_ext + 8.5)
    )
    sw_tampa = bpy.context.active_object
    sw_tampa.scale = (34.0, 16.5, 15.0)
    atribuir_cor(sw_tampa, "Mat_Tampa_Switch_Vermelha", (0.82, 0.08, 0.10, 1.0))

    sw_ref = unir_objetos([sw_corpo, sw_rosca, sw_tampa])
    sw_ref.name = "REF_02_Interruptor_Fans_12V"

    # Modelo de Referência 3D do Módulo Step-Down DC-DC HW-035 V3.0.0 (51.0 x 20.0 x 26.2 mm) na Frente 03B!
    y_face_sd = y_junta_frente - 2.5                      # Encostado no rebaixo de 2.5 mm da frente 03B
    bpy.ops.mesh.primitive_cube_add(
        size=1, location=(X_STEPDOWN, y_face_sd + 10.0, Z_STEPDOWN)
    )
    sd_corpo = bpy.context.active_object
    sd_corpo.scale = (51.0, 20.0, 26.2)
    atribuir_cor(sd_corpo, "Mat_StepDown_Azul", (0.06, 0.24, 0.58, 1.0))

    # Dois visores 7-segmentos (2481BS-2) empilhados visíveis pela janelinha frontal!
    partes_sd = [sd_corpo]
    for dz_v, nome_mat_v, cor_v in [
        (+5.2, "Mat_Tampa_Switch_Vermelha", (0.85, 0.10, 0.10, 1.0)),
        (-5.2, "Mat_LED_Verde_Display",     (0.10, 0.78, 0.28, 1.0)),
    ]:
        bpy.ops.mesh.primitive_cube_add(
            size=1, location=(X_STEPDOWN, y_face_sd + 0.4, Z_STEPDOWN + dz_v)
        )
        v_obj = bpy.context.active_object
        v_obj.scale = (35.0, 1.4, 9.2)
        atribuir_cor(v_obj, nome_mat_v, cor_v)
        partes_sd.append(v_obj)

    sd_ref = unir_objetos(partes_sd)
    sd_ref.name = "REF_03_StepDown_DC_Visor"

    # Modelo de Referência 3D da Plaquinha USB 2.0 + P2 + LEDs (encaixada em 10 + 16!)
    # Relevo exato validado pelo usuário:
    # - Cabeça dos USBs em Z = 228.0 mm (rente ao degrau parede_z_usb = 2.0 mm)
    # - PCB à esq. do USB1 e à dir. do USB2 (lado LEDs): 1.5 mm abaixo da cabeça dos USBs
    # - Vão reto APENAS entre USB1 e USB2: 3.5 mm abaixo da cabeça dos USBs
    # - Ilha do P2 (15.0 mm CENTRADA na cabeça do P2): +1.2 mm acima do nível lateral dos USBs
    # - Entalhe à esq. da ilha (1.5 mm): parede direita 2.5 mm, parede esquerda 1.0 mm
    # - LEDs + bloco preto no lado +Y (atrás); conector branco do cabo flat (FPC) no lado -Y (frente)!
    x_fim_u = x_junta_dir - ESP_PILAR_DIR_USB             # +58.0 mm
    x_ini_u = x_fim_u - COMP_TOTAL_PLACA_USB_X            # -24.1 mm
    x_deg_u = x_ini_u + COMP_CAUDA_L_USB_X                #  -2.6 mm
    y_eixo_u = y_io_topo + 0.4                            # -134.1 mm (mesmo eixo PCB do módulo 10!)

    # Posições X dos componentes idênticas às de cortar_usb2_p2_caderno_exato
    borda_dir_u2 = x_fim_u - DIST_BORDA_USB2_FIM_PCB      # +45.0 mm
    x_c_leds     = x_fim_u - (DIST_BORDA_USB2_FIM_PCB / 2.0)
    c_u2_x       = borda_dir_u2 - (LARG_USB2 / 2.0)       # +38.4 mm
    borda_esq_u2 = borda_dir_u2 - LARG_USB2               # +31.8 mm
    borda_dir_u1 = borda_esq_u2 - DIST_ENTRE_BORDAS_USB2  # +24.1 mm
    c_u1_x       = borda_dir_u1 - (LARG_USB2 / 2.0)       # +17.5 mm
    borda_esq_u1 = borda_dir_u1 - LARG_USB2               # +10.9 mm
    c_p2_ref_x   = (borda_esq_u1 - DIST_BORDA_USB2_P2) - 3.0  # -1.6 mm

    z_cabeca_usb     = z_topo_ext - 2.0                               # 228.0 mm
    z_pcb_lateral    = z_cabeca_usb - VAO_PCB_LATERAL_USB_Z           # 226.5 mm (1.5 mm abaixo da cabeça USB!)
    z_pcb_entre_usbs = z_cabeca_usb - VAO_PCB_ENTRE_USBS_Z            # 224.5 mm (3.5 mm só entre USB1 e USB2!)
    z_pcb_ilha       = z_pcb_lateral + ALT_ILHA_P2_Z                  # 227.7 mm (+1.2 mm elevado no P2!)
    z_fundo_ent      = z_pcb_ilha - ALT_PAREDE_DIR_ENT_Z              # 225.2 mm (parede direita 2.5 mm!)
    z_pcb_cauda      = z_fundo_ent + ALT_PAREDE_ESQ_ENT_Z             # 226.2 mm (parede esquerda 1.0 mm!)
    z_base_corpo     = z_pcb_lateral - LARG_CORPO_USB_Y               # 209.5 mm
    z_base_cauda     = z_pcb_lateral - LARG_CAUDA_L_USB_Y             # 196.0 mm

    # Ilha do P2 (15.0 mm) centrada EXATAMENTE na cabeça do P2 (c_p2_ref_x = -1.6 mm)!
    x_ilha_ini = c_p2_ref_x - (LARG_ILHA_P2_X / 2.0)                  #  -9.1 mm
    x_ilha_fim = c_p2_ref_x + (LARG_ILHA_P2_X / 2.0)                  #  +5.9 mm
    x_ent_fim  = x_ilha_ini                                           #  -9.1 mm
    x_ent_ini  = x_ent_fim - LARG_ENTALHE_P2_X                        # -10.6 mm

    r_l = RAIO_FILLET_L_USB                               # 6.0 mm (border-radius interno da plaquinha)
    cx_l = x_deg_u + r_l
    cz_l = z_base_corpo - r_l
    arc_pcb_l = [
        (cx_l + r_l * math.cos((math.pi / 2.0) + (math.pi / 2.0) * (i / 12.0)),
         cz_l + r_l * math.sin((math.pi / 2.0) + (math.pi / 2.0) * (i / 12.0)))
        for i in range(13)
    ]

    pts_pcb_usb = (
        [
            (x_ini_u,      z_pcb_cauda),
            (x_ent_ini,    z_pcb_cauda),
            (x_ent_ini,    z_fundo_ent),
            (x_ent_fim,    z_fundo_ent),
            (x_ent_fim,    z_pcb_ilha),
            (x_ilha_fim,   z_pcb_ilha),
            (x_ilha_fim,   z_pcb_lateral),
            (borda_dir_u1, z_pcb_lateral),
            (borda_dir_u1, z_pcb_entre_usbs),
            (borda_esq_u2, z_pcb_entre_usbs),
            (borda_esq_u2, z_pcb_lateral),
            (x_fim_u,      z_pcb_lateral),
            (x_fim_u,      z_base_corpo),
        ]
        + arc_pcb_l
        + [
            (x_deg_u,      z_base_cauda),
            (x_ini_u,      z_base_cauda),
        ]
    )
    pcb_usb_obj = extrudar_perfil_2d_xz("REF_PCB_USB_Temp", pts_pcb_usb, y_eixo_u, 1.5)
    atribuir_cor(pcb_usb_obj, "Mat_PCB_Verde", (0.04, 0.42, 0.18, 1.0))

    partes_usb_ref = [pcb_usb_obj]

    # 2 portas USB 2.0 metálicas (13.0 x 5.8 x 13.5 mm, cabeças em z_cabeca_usb = 228.0 mm)
    for cx_u in [c_u1_x, c_u2_x]:
        bpy.ops.mesh.primitive_cube_add(
            size=1, location=(cx_u, y_io_topo, z_cabeca_usb - (13.5 / 2.0))
        )
        u_shell = bpy.context.active_object
        u_shell.scale = (13.0, 5.8, 13.5)
        atribuir_cor(u_shell, "Mat_Conector_Metal", (0.72, 0.75, 0.78, 1.0))
        partes_usb_ref.append(u_shell)

    # Jack P2 (CENTRADO na ilha de 15 mm): bocal cilíndrico Ø 5.6 mm (topo em 229.0 mm) + corpo quadrado 7.1 x 5.0 mm
    z_boca_p2 = z_topo_ext - 1.0  # 229.0 mm
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=28, radius=5.6 / 2.0, depth=2.0,
        location=(c_p2_ref_x, y_io_topo, z_boca_p2 - 1.0)
    )
    p2_boca = bpy.context.active_object
    atribuir_cor(p2_boca, "Mat_RJ45_Preto", (0.12, 0.13, 0.15, 1.0))
    partes_usb_ref.append(p2_boca)

    bpy.ops.mesh.primitive_cube_add(
        size=1, location=(c_p2_ref_x, y_io_topo, (z_boca_p2 - 1.5) - (12.0 / 2.0))
    )
    p2_quad = bpy.context.active_object
    p2_quad.scale = (7.1, 5.0, 12.0)
    atribuir_cor(p2_quad, "Mat_RJ45_Preto", (0.12, 0.13, 0.15, 1.0))
    partes_usb_ref.append(p2_quad)

    # Peça plástica dos 2 LEDs no lado +Y (OUTRO LADO dos USBs/cabo flat!):
    # base em U de 12.4 mm x 7.0 mm + 2 pinos 1.5 x 3.0 mm espaçados 4.0 mm, alt total 11.5 mm
    y_led_ref = y_io_topo + 1.5
    z_ponta_led = z_topo_ext - 0.2
    z_base_led  = z_ponta_led - ALT_TOTAL_LED_Z           # 218.3 mm
    bpy.ops.mesh.primitive_cube_add(
        size=1, location=(x_c_leds, y_led_ref + 0.5, z_base_led + (PROF_PECA_LED_Y / 2.0))
    )
    led_base = bpy.context.active_object
    led_base.scale = (LARG_PECA_LED_X, 3.0, PROF_PECA_LED_Y)
    atribuir_cor(led_base, "Mat_RJ45_Preto", (0.12, 0.13, 0.15, 1.0))
    partes_usb_ref.append(led_base)

    for s_l in [-1.0, 1.0]:
        bpy.ops.mesh.primitive_cube_add(
            size=1, location=(x_c_leds + s_l * (PITCH_LEDS_X / 2.0), y_led_ref, z_ponta_led - 3.5)
        )
        pino_l = bpy.context.active_object
        pino_l.scale = (1.5, 3.0, 7.0)
        atribuir_cor(pino_l, "Mat_LED_Difusor", (0.85, 0.90, 0.96, 1.0))
        partes_usb_ref.append(pino_l)

    # Conector branco do cabo flat (FPC) na FRENTE (-Y) do PCB: 5.0 mm x 2.0 mm, 1.0 mm abaixo da borda
    bpy.ops.mesh.primitive_cube_add(
        size=1, location=(x_ini_u + 2.5, y_eixo_u - (1.5 / 2.0) - 1.0, (z_pcb_cauda - 1.0) - 3.0)
    )
    fpc_ref = bpy.context.active_object
    fpc_ref.scale = (5.0, 2.0, 6.0)
    atribuir_cor(fpc_ref, "Mat_FPC_Branco", (0.94, 0.94, 0.92, 1.0))
    partes_usb_ref.append(fpc_ref)

    plaquinha_usb_ref = unir_objetos(partes_usb_ref)
    plaquinha_usb_ref.name = "REF_04_Plaquinha_USB_P2_LEDs"

    return [placa_unica, sw_ref, sd_ref, plaquinha_usb_ref]
