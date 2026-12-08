"""RoboCars V2 boards: the single source of truth.

Every part, its footprint, where it sits and which net each pad is on. Read by
gen_board.py (PCB) and gen_schematic.py (schematic). Pin plan: ../PINPLAN.md.

Positions are in ROBOT coordinates (mm): x across (0 = left edge of the 180 mm footprint,
90 = middle), y along (0 = front, 280 = back), as in docs/layout/layout.svg. A part's
(x, y) is the centre of its courtyard. rot = degrees, KiCad's sense (counter-clockwise).
"""

FP = "/app/extensions/Library/footprints"      # KiCad library inside the flatpak
LIB3D = "${KICAD10_3DMODEL_DIR}"
CUSTOM = "robocars_v2"                          # project footprint library

# main board = the robot's floor
MAIN_OUTLINE = (23.0, 46.0, 157.0, 276.0)       # x0, y0, x1, y1 (robot coords)
MAIN_CORNER_R = 6.0
PANEL_SIZE = (116.0, 63.0)

# nets that carry real current: width in mm (others: 0.3 mm signal tracks)
POWER_NETS = {
    "BAT_N": 3.0, "CELL1": 3.0, "CELL2": 3.0, "CELL3": 3.0, "BAT_P": 3.0,
    "FUSED": 3.0, "VBUS": 3.0,  # GND: thin tracks + pours on both layers
    "+5V_PI": 2.5,
    "ML_OUT1": 1.5, "ML_OUT2": 1.5, "MR_OUT1": 1.5, "MR_OUT2": 1.5,
    "+5V_AON": 0.6, "+3V3_PI": 0.6, "GND": 0.6, "+3V3_PICO": 0.6,
}


def P(ref, fp, value, x, y, rot=0, pads=None, models=None, note=""):
    return dict(ref=ref, fp=fp, value=value, x=x, y=y, rot=rot, pads=pads or {},
                models=models, note=note)


R_AX = "Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal"

# --------------------------------------------------------------------------- main board
MAIN = [
    # --- 4x 18650 in series, through-hole holders, under the LiDAR (pad 1 = +, 2 = -)
    P("BT1", "Battery:BatteryHolder_MPD_BH-18650-PC", "18650 #1", 90, 59, 0,
      {"1": "CELL1", "2": "BAT_N"},
      models=[f"{LIB3D}/Battery.3dshapes/BatteryHolder_MPD_BH-18650-PC2.step"]),
    P("BT2", "Battery:BatteryHolder_MPD_BH-18650-PC", "18650 #2", 90, 81.5, 0,
      {"1": "CELL2", "2": "CELL1"},
      models=[f"{LIB3D}/Battery.3dshapes/BatteryHolder_MPD_BH-18650-PC2.step"]),
    P("BT3", "Battery:BatteryHolder_MPD_BH-18650-PC", "18650 #3", 90, 104, 0,
      {"1": "CELL3", "2": "CELL2"},
      models=[f"{LIB3D}/Battery.3dshapes/BatteryHolder_MPD_BH-18650-PC2.step"]),
    P("BT4", "Battery:BatteryHolder_MPD_BH-18650-PC", "18650 #4", 90, 126.5, 0,
      {"1": "BAT_P", "2": "CELL3"},
      models=[f"{LIB3D}/Battery.3dshapes/BatteryHolder_MPD_BH-18650-PC2.step"]),

    # --- BMS + charger (right strip)
    P("U1", f"{CUSTOM}:BMS_4S_WireLinked", "4S BMS (generic)", 143, 70.5, 90,
      {"1": "BAT_N", "2": "CELL1", "3": "CELL2", "4": "CELL3", "5": "BAT_P", "6": "GND"},
      note="B-, B1, B2, B3, B+, P-; system ground is P-"),
    P("U2", f"{CUSTOM}:Charger_PD_4S_WireLinked", "USB-C PD 4S charger (IP2368, generic)", 144, 113, 0,
      {"1": "BAT_P", "2": "GND"}, note="USB-C sticks out of the right edge"),

    # --- power switch: fuse -> P-MOSFET high side, switched by a small slide switch
    P("F1", "Fuse:Fuseholder_Blade_Mini_Keystone_3568", "15 A mini blade", 37, 53, 0,
      {"1": "BAT_P", "2": "FUSED"}),
    P("Q1", "Package_TO_SOT_THT:TO-220-3_Vertical", "IRF4905 (P-MOSFET)", 37, 68, 0,
      {"1": "GATE", "2": "VBUS", "3": "FUSED"}),
    P("SW1", "Button_Switch_THT:SW_E-Switch_EG1224_SPDT_Angled", "Main power", 28, 80, 270,
      {"1": "GND", "2": "GATE_SW", "3": ""}, note="actuator out of the left edge"),
    P("R1", R_AX, "100k", 41, 80, 90, {"1": "GATE", "2": "FUSED"}, note="gate pull-up (off)"),
    P("R2", R_AX, "10k", 47, 80, 90, {"1": "GATE", "2": "GATE_SW"}, note="gate drive (on)"),

    # --- Pico 2 (left strip) + SWD header
    P("U3", "Module:RaspberryPi_Pico_Common_THT", "Raspberry Pi Pico 2", 37, 116, 0, {
        "1": "PICO_TX", "2": "PICO_RX", "3": "GND",
        "4": "ML_EN", "5": "ML_PH", "6": "MR_EN", "7": "MR_PH", "8": "GND",
        "9": "MOTOR_ALLOW", "10": "ESTOP_SENSE", "11": "DRV_FAULT", "13": "GND",
        "14": "ENC_LA", "15": "ENC_LB", "16": "ENC_RA", "17": "ENC_RB", "18": "GND",
        "19": "BUCK_EN", "20": "SHUTDOWN_REQ", "23": "GND", "28": "GND",
        "30": "PICO_RUN_R", "31": "ML_CS_R", "32": "MR_CS_R", "33": "GND",
        "34": "VBAT_SENSE", "36": "+3V3_PICO", "38": "GND", "39": "+5V_AON"},
      models=[f"{LIB3D}/Module.3dshapes/RaspberryPi_Pico_PinSockets_H8.50mm.step@8.89,-24.13,0",
              f"{LIB3D}/Module.3dshapes/RaspberryPi_Pico_H.step@8.89,-24.13,8.5"],
      note="Pico 2 on female headers"),
    P("J1", "Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical", "SWD (wires to the Pico's debug pins)",
      37, 61, 90, {"1": "PI_SWCLK", "2": "GND", "3": "PI_SWDIO"}),

    # --- motor drivers (left zone, beside the Pi)
    P("U4", f"{CUSTOM}:Pololu_DRV8874_Carrier", "DRV8874 carrier (left motor)", 32, 157, 0, {
        "1": "", "2": "GND", "3": "ML_EN", "4": "ML_PH", "5": "GND", "6": "NSLEEP", "7": "",
        "8": "VBUS", "9": "GND", "10": "ML_OUT1", "11": "ML_OUT2", "12": "", "13": "DRV_FAULT", "14": "ML_CS"}),
    P("U5", f"{CUSTOM}:Pololu_DRV8874_Carrier", "DRV8874 carrier (right motor)", 32, 178, 0, {
        "1": "", "2": "GND", "3": "MR_EN", "4": "MR_PH", "5": "GND", "6": "NSLEEP", "7": "",
        "8": "VBUS", "9": "GND", "10": "MR_OUT1", "11": "MR_OUT2", "12": "", "13": "DRV_FAULT", "14": "MR_CS"}),
    P("C1", "Capacitor_THT:CP_Radial_D8.0mm_P3.50mm", "100uF 35V", 29, 193.5, 0, {"1": "VBUS", "2": "GND"}),
    P("C2", "Capacitor_THT:CP_Radial_D8.0mm_P3.50mm", "100uF 35V", 39, 193.5, 0, {"1": "VBUS", "2": "GND"}),

    # --- 5 V for the Pi (switched by the Pico) and always-on 5 V for the Pico
    P("U6", f"{CUSTOM}:Pololu_D36V50F5", "D36V50F5 5V 5.5A", 143, 138, 0, {
        "1": "+5V_PI", "2": "GND", "3": "GND", "4": "VBUS", "5": "", "6": "BUCK_EN",
        "7": "+5V_PI", "8": "GND", "9": "GND", "10": "VBUS", "11": "", "12": ""}),
    P("U7", f"{CUSTOM}:Pololu_D36V6F5", "D36V6F5 5V 0.6A (always on)", 140, 158, 0,
      {"1": "", "2": "VBUS", "3": "GND", "4": "+5V_AON"}),
    P("J2", "TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal",
      "Pi 5 power (USB-C pigtail)", 146, 172, 0, {"1": "+5V_PI", "2": "GND"}),
    P("J3", "Connector_JST:JST_XH_B5B-XH-A_1x05_P2.50mm_Vertical", "LiDAR C1 (UART)", 145, 186, 0,
      {"1": "+5V_PI", "2": "GND", "3": "LIDAR_TX", "4": "LIDAR_RX", "5": "LIDAR_MOTOCTL"},
      note="pin order to check against Slamtec's datasheet"),

    # --- Raspberry Pi 5 on standoffs (ribbon to J4)
    P("U8", f"{CUSTOM}:RPi5_Standoffs", "Raspberry Pi 5", 87, 168, 0, {}),

    # --- centre gap between the motors: motor connectors + IMU near the turning centre
    P("J5", "Connector_JST:JST_PH_B6B-PH-K_1x06_P2.00mm_Vertical", "Motor L (M2 VCC A B GND M1)", 74, 214, 90,
      {"1": "ML_OUT2", "2": "+3V3_PICO", "3": "ENC_LA", "4": "ENC_LB", "5": "GND", "6": "ML_OUT1"}),
    P("J6", "Connector_JST:JST_PH_B6B-PH-K_1x06_P2.00mm_Vertical", "Motor R (M2 VCC A B GND M1)", 106, 214, 270,
      {"1": "MR_OUT2", "2": "+3V3_PICO", "3": "ENC_RA", "4": "ENC_RB", "5": "GND", "6": "MR_OUT1"}),
    P("U9", f"{CUSTOM}:GY-BMI160_Socketed", "GY-BMI160 IMU", 92, 238, 0,
      {"1": "+3V3_PI", "2": "", "3": "GND", "4": "I2C_SCL", "5": "I2C_SDA", "6": "", "7": "", "8": "", "9": ""},
      note="VIN 3V3 GND SCL SDA CS SAO INT1 INT2"),

    # --- rear strip: ribbon to the Pi, ribbon to the panel
    P("J4", "Connector_IDC:IDC-Header_2x20_P2.54mm_Vertical", "To Pi 5 GPIO (ribbon)", 70, 269, 90, {
        "1": "+3V3_PI", "3": "I2C_SDA", "5": "I2C_SCL", "6": "GND", "7": "PI_TX2", "8": "LIDAR_RX",
        "9": "GND", "10": "LIDAR_TX", "11": "SHUTDOWN_REQ", "12": "DISP_BL", "13": "PICO_RUN",
        "14": "GND", "15": "PI_SWCLK", "16": "PI_SWDIO", "17": "+3V3_PI", "18": "DISP_RST",
        "19": "SPI_MOSI", "20": "GND", "22": "DISP_DC", "23": "SPI_SCLK", "24": "DISP_CS",
        "25": "GND", "29": "PI_RX2", "30": "GND", "31": "BTN_GO", "32": "LIDAR_MOTOCTL",
        "33": "LED_GO", "34": "GND", "36": "BTN_UP", "37": "BTN_RIGHT", "38": "BTN_DOWN",
        "39": "GND", "40": "BTN_LEFT"},
      note="pins 2/4 (5 V) left open: the Pi is powered through J2, never back-fed"),
    P("J7", "Connector_IDC:IDC-Header_2x10_P2.54mm_Vertical", "To control panel (ribbon)", 122, 269, 90, {
        "1": "+5V_PI", "2": "GND", "3": "+3V3_PI", "4": "GND", "5": "SPI_MOSI", "6": "SPI_SCLK",
        "7": "DISP_CS", "8": "DISP_DC", "9": "DISP_RST", "10": "DISP_BL", "11": "BTN_UP",
        "12": "BTN_DOWN", "13": "BTN_LEFT", "14": "BTN_RIGHT", "15": "BTN_GO", "16": "LED_GO",
        "17": "MOTOR_ALLOW", "18": "NSLEEP", "19": "ESTOP_SENSE", "20": "GND"}),

    # --- small parts under the Pi (low, 2.5 mm)
    P("R3", R_AX, "1k", 60, 150, 0, {"1": "PICO_TX", "2": "PI_RX2"}, note="UART Pico->Pi"),
    P("R4", R_AX, "1k", 60, 155, 0, {"1": "PI_TX2", "2": "PICO_RX"}, note="UART Pi->Pico"),
    P("R5", R_AX, "1k", 60, 160, 0, {"1": "PICO_RUN", "2": "PICO_RUN_R"}, note="Pi resets the Pico"),
    P("R6", R_AX, "1k", 60, 165, 0, {"1": "ML_CS", "2": "ML_CS_R"}, note="current sense L (1.1 V/A)"),
    P("R7", R_AX, "1k", 60, 170, 0, {"1": "MR_CS", "2": "MR_CS_R"}, note="current sense R"),
    P("R8", R_AX, "10k", 60, 175, 0, {"1": "DRV_FAULT", "2": "+3V3_PICO"}, note="FAULT pull-up"),
    P("R9", R_AX, "100k", 60, 180, 0, {"1": "NSLEEP", "2": "GND"}, note="drivers asleep unless allowed"),
    P("R10", R_AX, "4.7k", 60, 185, 0, {"1": "BUCK_EN", "2": "GND"}, note="Pi off until the Pico says so"),
    P("R11", R_AX, "100k", 120, 150, 0, {"1": "VBUS", "2": "VBAT_SENSE"}, note="pack divider top"),
    P("R12", R_AX, "20k", 120, 155, 0, {"1": "VBAT_SENSE", "2": "GND"}, note="16.8 V -> 2.8 V"),
    P("C3", "Capacitor_THT:C_Disc_D5.0mm_W2.5mm_P5.00mm", "100nF", 120, 161, 0,
      {"1": "VBAT_SENSE", "2": "GND"}),

    # --- mounting holes (M3) to the printed chassis
    P("H1", "MountingHole:MountingHole_3.2mm_M3", "M3", 27, 62, 0, {}),
    P("H2", "MountingHole:MountingHole_3.2mm_M3", "M3", 152, 97.5, 0, {}),
    P("H3", "MountingHole:MountingHole_3.2mm_M3", "M3", 28, 268, 0, {}),
    P("H4", "MountingHole:MountingHole_3.2mm_M3", "M3", 152, 268, 0, {}),
    P("H6", "MountingHole:MountingHole_3.2mm_M3", "M3", 152, 195, 0, {}),
]

# --------------------------------------------------------------------------- panel board
# Panel coordinates: its own (0..100 x 0..62), robot back is at the bottom (+y).
PANEL = [
    P("U1", f"{CUSTOM}:Display_2in4_Socketed", "2.4in SPI display (ST7789, generic)", 37, 25, 0, {
        "1": "GND", "2": "+3V3_PI", "3": "SPI_SCLK", "4": "SPI_MOSI", "5": "DISP_RST",
        "6": "DISP_DC", "7": "DISP_CS", "8": "DISP_BL"},
      note="GND VCC SCL SDA RES DC CS BLK (check the module's order)"),
    P("SW1", "Button_Switch_THT:SW_PUSH_6mm_H13mm", "UP", 92, 15, 0, {"1": "BTN_UP", "2": "GND"}),
    P("SW2", "Button_Switch_THT:SW_PUSH_6mm_H13mm", "DOWN", 92, 41, 0, {"1": "BTN_DOWN", "2": "GND"}),
    P("SW3", "Button_Switch_THT:SW_PUSH_6mm_H13mm", "LEFT", 79, 28, 0, {"1": "BTN_LEFT", "2": "GND"}),
    P("SW4", "Button_Switch_THT:SW_PUSH_6mm_H13mm", "RIGHT", 105, 28, 0, {"1": "BTN_RIGHT", "2": "GND"}),
    P("SW5", "Button_Switch_THT:SW_PUSH_6mm_H13mm", "GO", 92, 28, 0, {"1": "BTN_GO", "2": "GND"}),
    P("D1", "LED_THT:LED_D5.0mm", "GO LED (green)", 106, 45, 0, {"1": "GND", "2": "LED_A"}),
    P("R1", R_AX, "330", 99, 53, 0, {"1": "LED_GO", "2": "LED_A"}),
    P("J1", "Connector_IDC:IDC-Header_2x10_P2.54mm_Vertical", "To main board (ribbon)", 32, 56, 90, {
        "1": "+5V_PI", "2": "GND", "3": "+3V3_PI", "4": "GND", "5": "SPI_MOSI", "6": "SPI_SCLK",
        "7": "DISP_CS", "8": "DISP_DC", "9": "DISP_RST", "10": "DISP_BL", "11": "BTN_UP",
        "12": "BTN_DOWN", "13": "BTN_LEFT", "14": "BTN_RIGHT", "15": "BTN_GO", "16": "LED_GO",
        "17": "MOTOR_ALLOW", "18": "NSLEEP", "19": "ESTOP_SENSE", "20": "GND"}),
    P("SW6", "Button_Switch_THT:SW_E-Switch_EG1224_SPDT_Angled", "E-STOP", 82.5, 58, 0,
      {"1": "NSLEEP", "2": "MOTOR_ALLOW", "3": "ESTOP_SENSE"},
      note="common = Pico's 'motors allowed'; normal -> drivers' nSLEEP, pressed -> sense"),
    P("H1", "MountingHole:MountingHole_3.2mm_M3", "M3", 80, 5, 0, {}),
    P("H2", "MountingHole:MountingHole_3.2mm_M3", "M3", 111, 5, 0, {}),
    P("H3", "MountingHole:MountingHole_3.2mm_M3", "M3", 5, 58, 0, {}),
    P("H4", "MountingHole:MountingHole_3.2mm_M3", "M3", 111, 58, 0, {}),
]
