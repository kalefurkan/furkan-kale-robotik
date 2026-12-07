"""İlk GPIO projelerinin site içeriğini ve MakersHub belgelerini üretir."""
import json
from runpy import run_path
from pathlib import Path

root = Path(__file__).resolve().parents[2]
assets = root / "assets/raspberry-pi"
(assets / "p").mkdir(parents=True, exist_ok=True)
docs = Path(__file__).with_name("circuits")
docs.mkdir(exist_ok=True)
cards = []

def output(n, slug, title, summary, leds, program, result, button=False, second=False, piezo=False, sensor=None, analog=None, i2c=None, setup=(), onewire=0, module=None, segments=False, matrix=False, servo=False, analog2=False, motor=False, stepper=False, resistive_load=False, dual_motor=False, module2=None, servo2=False):
    slug = f"pi-{slug}"
    parts = ["Raspberry Pi 4 veya 5 ve USB-C güç kaynağı"]
    if leds:
        parts.extend([f"{len(leds)} × LED ({', '.join(color for _, color, _ in leds)})", f"{len(leds)} × 330 Ω direnç", f"{3 * len(leds)} × bağlantı kablosu"])
    wiring = []
    components = [dict(id="pi", type="raspberrypi", x=90, y=230, rotation=0, props={})]
    wires = []
    def wire(a, ap, b, bp, color):
        wires.append(dict(id=f"w{len(wires)+1}", color=color, **{"from": dict(componentId=a, pinId=ap), "to": dict(componentId=b, pinId=bp)}))
    for i, (pin, color, hex_color) in enumerate(leds, 1):
        number, bcm = pin
        ground = (6, 9, 14, 25)[i - 1]
        wiring.extend([[f"Fiziksel pin {number} · BCM GPIO{bcm}", f"LED {i} anot (+)"], [f"LED {i} katot (−)", f"330 Ω direnç {i}, uç A"], [f"Direnç {i}, uç B", f"Fiziksel pin {ground} · GND"]])
        x = 75 + (i - 1) * 120
        components += [dict(id=f"led{i}", type="led", x=x, y=115, rotation=0, props={"color": hex_color}), dict(id=f"r{i}", type="resistor", x=x+25, y=65, rotation=0, props={"ohms": 330})]
        wire("pi", f"P{number}", f"led{i}", "A", hex_color)
        wire(f"led{i}", "K", f"r{i}", "A", "#d4a545")
        wire(f"r{i}", "B", "pi", f"P{ground}", "#6c7480")
    if button:
        parts.extend(["1 × anlık basmalı buton", "2 × ek bağlantı kablosu"])
        wiring.extend([["Fiziksel pin 16 · BCM GPIO23", "Buton A"], ["Buton B", "Fiziksel pin 20 · GND"]])
        components.append(dict(id="button", type="button", x=450, y=110, rotation=0, props={}))
        wire("pi", "P16", "button", "A", "#5296e8")
        wire("button", "B", "pi", "P20", "#6c7480")
    if second:
        parts.extend(["1 × ikinci anlık basmalı buton", "2 × ek bağlantı kablosu"])
        wiring.extend([["Fiziksel pin 22 · BCM GPIO25", "İkinci buton A"], ["İkinci buton B", "Fiziksel pin 30 · GND"]])
        components.append(dict(id="button2", type="button", x=450, y=165, rotation=0, props={}))
        wire("pi", "P22", "button2", "A", "#b77ce7")
        wire("button2", "B", "pi", "P30", "#6c7480")
    if piezo:
        parts.extend(["1 × düşük akımlı pasif piezo eleman", "2 × ek bağlantı kablosu"])
        wiring.extend([["Fiziksel pin 32 · BCM GPIO12", "Piezo +"], ["Piezo −", "Fiziksel pin 34 · GND"]])
        components.append(dict(id="piezo", type="passivebuzzer", x=290, y=60, rotation=0, props={}))
        wire("pi", "P32", "piezo", "P", "#b77ce7")
        wire("piezo", "N", "pi", "P34", "#6c7480")
    if sensor:
        kind, name = sensor
        components.append(dict(id="sensor", type=kind, x=450, y=110, rotation=0, props={}))
        if kind == "pir":
            connections = [(2, "5 V", "VCC", "#e84545"), (16, "BCM GPIO23", "OUT", "#5296e8"), (20, "GND", "GND", "#6c7480")]
        else:
            connections = [(16, "BCM GPIO23", "A", "#5296e8"), (20, "GND", "B", "#6c7480")]
        parts.extend([name, f"{len(connections)} × ek bağlantı kablosu"])
        for pin, signal, terminal, color in connections:
            wiring.append([f"Fiziksel pin {pin} · {signal}", f"Sensör {terminal}"])
            wire("pi", f"P{pin}", "sensor", terminal, color)
    if analog:
        kind, name = analog
        parts.extend(["1 × MCP3008 DIP-16", name])
        components.extend([
            dict(id="adc", type="mcp3008", x=205, y=70, rotation=0, props={}),
            dict(id="analog", type=kind, x=460, y=80, rotation=0, props={}),
        ])
        rails = [(1, "3,3 V", "VDD (16)", "VDD"), (17, "3,3 V", "VREF (15)", "VREF"),
                 (20, "GND", "AGND (14)", "AGND"), (25, "GND", "DGND (9)", "DGND"),
                 (23, "BCM GPIO11 · SCLK", "CLK (13)", "CLK"),
                 (21, "BCM GPIO9 · MISO", "DOUT (12)", "DOUT"),
                 (19, "BCM GPIO10 · MOSI", "DIN (11)", "DIN"),
                 (24, "BCM GPIO8 · CE0", "CS (10)", "CS")]
        for pin, signal, target, terminal in rails:
            wiring.append([f"Fiziksel pin {pin} · {signal}", f"MCP3008 {target}"])
            wire("pi", f"P{pin}", "adc", terminal, "#5296e8")
        if kind == "joystick":
            for a, ap, b, bp, src, dst, color in [
                ("pi", "P1", "analog", "VCC", "Fiziksel pin 1 · 3,3 V", "Joystick VCC", "#e84545"),
                ("pi", "P30", "analog", "GND", "Fiziksel pin 30 · GND", "Joystick GND", "#6c7480"),
                ("analog", "VRX", "adc", "CH0", "Joystick VRX", "MCP3008 CH0 (1)", "#d4a545"),
                ("analog", "VRY", "adc", "CH1", "Joystick VRY", "MCP3008 CH1 (2)", "#d4a545"),
            ]:
                wiring.append([src, dst])
                wire(a, ap, b, bp, color)
        elif kind in {"soil", "rainsensor"}:
            power, out = ("VCC", "OUT") if kind == "soil" else ("VCC", "AO")
            wiring.extend([["Fiziksel pin 1 · 3,3 V", f"Sensör {power}"], [f"Sensör {out}", "MCP3008 CH0 (1)"], ["Sensör GND", "Fiziksel pin 30 · GND"]])
            wire("pi", "P1", "analog", power, "#e84545")
            wire("analog", out, "adc", "CH0", "#d4a545")
            wire("analog", "GND", "pi", "P30", "#6c7480")
        elif kind == "pot":
            wiring.extend([["Fiziksel pin 1 · 3,3 V", "Potansiyometre A"], ["Potansiyometre W", "MCP3008 CH0 (1)"], ["Potansiyometre B", "Fiziksel pin 30 · GND"]])
            wire("pi", "P1", "analog", "A", "#e84545")
            wire("analog", "W", "adc", "CH0", "#d4a545")
            wire("analog", "B", "pi", "P30", "#6c7480")
        else:
            wiring.append(["Fiziksel pin 1 · 3,3 V", "Sensör uç A"])
            wire("pi", "P1", "analog", "A", "#e84545")
            parts.append("1 × 10 kΩ direnç (gerilim bölücü)")
            components.append(dict(id="divider", type="resistor", x=460, y=145, rotation=0, props={"ohms": 10000}))
            wiring.extend([["Sensör uç B", "MCP3008 CH0 (1) ve 10 kΩ direnç uç A"], ["10 kΩ direnç uç B", "Fiziksel pin 30 · GND"]])
            wire("analog", "B", "adc", "CH0", "#d4a545")
            wire("analog", "B", "divider", "A", "#d4a545")
            wire("divider", "B", "pi", "P30", "#6c7480")
        if resistive_load:
            parts.extend(["1 × 1 kΩ (en az ¼ W) ölçüm yükü", "2 × ek bağlantı kablosu"])
            components.append(dict(id="load", type="resistor", x=500, y=155, rotation=0, props={"ohms": 1000}))
            wiring.extend([["MCP3008 CH0 (1) / potansiyometre W", "1 kΩ yük A"],
                           ["1 kΩ yük B", "Fiziksel pin 39 · GND"]])
            wire("adc", "CH0", "load", "A", "#d4a545")
            wire("load", "B", "pi", "P39", "#6c7480")
        if analog2:
            parts.extend(["1 × ikinci LDR", "1 × ikinci 10 kΩ direnç"])
            components.extend([
                dict(id="analog2", type="ldr", x=535, y=72, rotation=0, props={}),
                dict(id="divider2", type="resistor", x=535, y=145, rotation=0, props={"ohms": 10000}),
            ])
            wiring.extend([["Fiziksel pin 17 · 3,3 V", "İkinci LDR A"],
                           ["İkinci LDR B", "MCP3008 CH1 (2) ve ikinci 10 kΩ direnç A"],
                           ["İkinci 10 kΩ direnç B", "Fiziksel pin 39 · GND"]])
            wire("pi", "P17", "analog2", "A", "#e84545")
            wire("analog2", "B", "adc", "CH1", "#d4a545")
            wire("analog2", "B", "divider2", "A", "#d4a545")
            wire("divider2", "B", "pi", "P39", "#6c7480")
    if i2c:
        kind, name = i2c
        parts.extend([name, "4 × ek bağlantı kablosu"])
        components.append(dict(id="i2c", type=kind, x=360, y=20, rotation=0, props={}))
        for pin, label, port, color in [
            (1, "3,3 V", "VCC", "#e84545"), (9, "GND", "GND", "#6c7480"),
            (3, "BCM GPIO2 · SDA", "SDA", "#5296e8"), (5, "BCM GPIO3 · SCL", "SCL", "#d4a545"),
        ]:
            wiring.append([f"Fiziksel pin {pin} · {label}", f"Modül {port}"])
            wire("pi", f"P{pin}", "i2c", port, color)
    if onewire:
        parts.extend([f"{onewire} × DS18B20", "1 × 4,7 kΩ çekme direnci", f"{3 * onewire + 2} × ek bağlantı kablosu"])
        components.append(dict(id="pullup", type="resistor", x=450, y=190, rotation=0, props={"ohms": 4700}))
        wiring.extend([["Fiziksel pin 1 · 3,3 V", "4,7 kΩ uç A"], ["4,7 kΩ uç B", "Fiziksel pin 7 · BCM GPIO4"]])
        wire("pi", "P1", "pullup", "A", "#e84545")
        wire("pullup", "B", "pi", "P7", "#5296e8")
        for j in range(1, onewire + 1):
            sid = f"temperature{j}"
            components.append(dict(id=sid, type="ds18b20", x=420 + j * 80, y=90, rotation=0, props={}))
            for pin, label, terminal, color in [(1, "3,3 V", "VDD", "#e84545"), (7, "BCM GPIO4", "DQ", "#5296e8"), (20, "GND", "GND", "#6c7480")]:
                wiring.append([f"Fiziksel pin {pin} · {label}", f"DS18B20 {j} {terminal}"])
                wire("pi", f"P{pin}", sid, terminal, color)
    for index, device in enumerate((module, module2), 1):
        if not device:
            continue
        kind, name, terminals = device
        ident = f"module{index}"
        parts.extend([name, f"{len(terminals)} × ek bağlantı kablosu"])
        components.append(dict(id=ident, type=kind, x=575 + (index - 1) * 110, y=35, rotation=0, props={}))
        for pin, signal, terminal in terminals:
            src = f"Pi {signal}" if pin == "USB" else f"Fiziksel pin {pin} · {signal}"
            wiring.append([src, f"Modül {index} {terminal}"])
            wire("pi", "USB" if pin == "USB" else f"P{pin}", ident, terminal, "#6c7480" if signal == "GND" else "#5296e8")
    if segments:
        parts.extend(["1 × ortak katot 7 segment ekran", "7 × 470 Ω direnç", "16 × bağlantı kablosu"])
        components.append(dict(id="display", type="sevenseg", x=250, y=45, rotation=0, props={}))
        pins = [(11, 17), (13, 27), (15, 22), (16, 23), (18, 24), (22, 25), (29, 5)]
        for i, (segment, (pin, bcm)) in enumerate(zip("abcdefg", pins)):
            rid = f"seg{i}"
            components.append(dict(id=rid, type="resistor", x=85 + i * 58, y=120, rotation=0, props={"ohms": 470}))
            wiring.extend([[f"Fiziksel pin {pin} · BCM GPIO{bcm}", f"Direnç {segment} uç A"], [f"Direnç {segment} uç B", f"Ekran segment {segment}"]])
            wire("pi", f"P{pin}", rid, "A", "#5296e8")
            wire(rid, "B", "display", segment, "#d4a545")
        for terminal, name, pin in [("K", "COM 1", 6), ("K2", "COM 2", 9)]:
            wiring.append([f"Ekran {name}", f"Fiziksel pin {pin} · GND"])
            wire("display", terminal, "pi", f"P{pin}", "#6c7480")
    if matrix:
        parts.extend(["1 × MAX7219 8×8 LED matris modülü", "1 × 74AHCT125 DIP-14", "1 × 100 nF bypass kondansatörü", "17 × bağlantı kablosu"])
        components.extend([
            dict(id="shift", type="ahct125", x=220, y=95, rotation=0, props={}),
            dict(id="matrix", type="max7219matrix", x=462, y=110, rotation=0, props={}),
            dict(id="bypass", type="capacitor", x=390, y=185, rotation=0, props={}),
        ])
        labels = {"pi": "Pi fiziksel pin", "shift": "74AHCT125", "matrix": "MAX7219", "bypass": "100 nF kondansatör"}
        def connect(a, ap, b, bp, color):
            wiring.append([f"{labels[a]} {ap.removeprefix('P') if a == 'pi' else ap}", f"{labels[b]} {bp}"])
            wire(a, ap, b, bp, color)
        for channel, pin, destination in [(1, "P19", "DIN"), (2, "P24", "CS"), (3, "P23", "CLK")]:
            connect("pi", pin, "shift", f"A{channel}", "#5296e8")
            connect("shift", f"Y{channel}", "matrix", destination, "#d4a545")
            connect("pi", "P9", "shift", f"OE{channel}", "#6c7480")
        for a, ap, b, bp, color in [
            ("pi", "P2", "shift", "VCC", "#e84545"), ("pi", "P4", "matrix", "VCC", "#e84545"),
            ("pi", "P14", "shift", "GND", "#6c7480"), ("pi", "P20", "matrix", "GND", "#6c7480"),
            ("shift", "VCC", "shift", "OE4", "#e84545"), ("shift", "GND", "shift", "A4", "#6c7480"),
            ("shift", "VCC", "bypass", "A", "#e84545"), ("shift", "GND", "bypass", "B", "#6c7480"),
        ]:
            connect(a, ap, b, bp, color)
    if servo:
        parts.extend(["1 × 3,3 V sinyalle uyumlu mikro servo", "1 × regüle 5 V servo beslemesi", "4 × bağlantı kablosu"])
        components.extend([
            dict(id="servo", type="servo", x=490, y=105, rotation=0, props={}),
            dict(id="supply", type="psu", x=490, y=190, rotation=0, props={"volts": 5}),
        ])
        wiring.extend([["Fiziksel pin 32 · BCM GPIO12", "Servo SIG"], ["Harici 5 V +", "Servo VCC"],
                       ["Harici besleme −", "Servo GND"], ["Harici besleme −", "Fiziksel pin 34 · GND"]])
        wire("pi", "P32", "servo", "SIG", "#5296e8")
        wire("supply", "P", "servo", "VCC", "#e84545")
        wire("supply", "N", "servo", "GND", "#6c7480")
        wire("supply", "N", "pi", "P34", "#6c7480")
    if servo2:
        parts.extend(["1 × ikinci 3,3 V sinyalle uyumlu mikro servo", "3 × bağlantı kablosu"])
        components.append(dict(id="servo2", type="servo", x=590, y=105, rotation=0, props={}))
        wiring.extend([["Fiziksel pin 33 · BCM GPIO13", "İkinci servo SIG"],
                       ["Harici 5 V +", "İkinci servo VCC"], ["Harici besleme −", "İkinci servo GND"]])
        wire("pi", "P33", "servo2", "SIG", "#5296e8")
        wire("supply", "P", "servo2", "VCC", "#e84545")
        wire("supply", "N", "servo2", "GND", "#6c7480")
    if motor:
        parts.extend(["1 × L298N sürücü modülü (koruma diyotlu, 5 V regülatörlü)", "1 × 6–12 V DC motor ve mekanik sabitleme", "1 × akım sınırlamalı 9 V motor beslemesi", "8 × bağlantı kablosu"])
        components.extend([
            dict(id="driver", type="l298n", x=460, y=100, rotation=0, props={}),
            dict(id="motor", type="dcmotor", x=620, y=55, rotation=0, props={}),
            dict(id="motorpower", type="psu", x=620, y=175, rotation=0, props={"volts": 9}),
        ])
        for a, ap, b, bp, src, dst, color in [
            ("pi", "P32", "driver", "ENA", "Fiziksel pin 32 · BCM GPIO12", "L298N ENA", "#5296e8"),
            ("pi", "P35", "driver", "IN1", "Fiziksel pin 35 · BCM GPIO19", "L298N IN1", "#5296e8"),
            ("pi", "P36", "driver", "IN2", "Fiziksel pin 36 · BCM GPIO16", "L298N IN2", "#5296e8"),
            ("pi", "P34", "driver", "GND", "Fiziksel pin 34 · GND", "L298N GND", "#6c7480"),
            ("motorpower", "P", "driver", "V12", "Harici 9 V +", "L298N motor beslemesi (12V)", "#e84545"),
            ("motorpower", "N", "driver", "GND", "Harici 9 V −", "L298N GND", "#6c7480"),
            ("driver", "OUT1", "motor", "A", "L298N OUT1", "Motor A", "#d4a545"),
            ("driver", "OUT2", "motor", "B", "L298N OUT2", "Motor B", "#d4a545"),
        ]:
            wiring.append([src, dst])
            wire(a, ap, b, bp, color)
    if stepper:
        parts.extend(["1 × A4988 sürücü", "1 × 4 telli bipolar adım motoru", "1 × akım sınırlamalı 12 V DC kaynak", "1 × 100 µF / 25 V kondansatör", "15 × bağlantı kablosu"])
        components.extend([
            dict(id="stepdriver", type="a4988", x=440, y=105, rotation=0, props={}),
            dict(id="stepmotor", type="stepper", x=620, y=60, rotation=0, props={}),
            dict(id="stepsupply", type="psu", x=620, y=205, rotation=0, props={"volts": 12}),
            dict(id="stepcap", type="capacitor", x=520, y=185, rotation=0, props={}),
        ])
        labels = {"pi": "Pi fiziksel pin", "stepdriver": "A4988", "stepmotor": "Motor", "stepsupply": "12 V kaynak", "stepcap": "100 µF kondansatör"}
        for a, ap, b, bp, color in [
            ("pi", "P1", "stepdriver", "VDD", "#e84545"), ("pi", "P34", "stepdriver", "GND2", "#6c7480"),
            ("pi", "P32", "stepdriver", "STEP", "#5296e8"), ("pi", "P35", "stepdriver", "DIR", "#5296e8"),
            ("pi", "P36", "stepdriver", "EN", "#5296e8"),
            ("stepdriver", "VDD", "stepdriver", "RST", "#e84545"), ("stepdriver", "RST", "stepdriver", "SLP", "#e84545"),
            ("stepsupply", "P", "stepdriver", "VMOT", "#e84545"), ("stepsupply", "N", "stepdriver", "GND", "#6c7480"),
            ("stepdriver", "VMOT", "stepcap", "A", "#e84545"), ("stepdriver", "GND", "stepcap", "B", "#6c7480"),
            ("stepdriver", "1A", "stepmotor", "A1", "#d4a545"), ("stepdriver", "1B", "stepmotor", "A2", "#d4a545"),
            ("stepdriver", "2A", "stepmotor", "B1", "#829adb"), ("stepdriver", "2B", "stepmotor", "B2", "#829adb"),
        ]:
            wiring.append([f"{labels[a]} {ap[1:] if a == 'pi' else ap}", f"{labels[b]} {bp}"])
            wire(a, ap, b, bp, color)
    if dual_motor:
        parts.extend(["1 × ikinci DC motor", "5 × ek bağlantı kablosu"])
        components.append(dict(id="motor2", type="dcmotor", x=620, y=-30, rotation=0, props={}))
        for pin, bcm, terminal in [(33, 13, "ENB"), (38, 20, "IN3"), (40, 21, "IN4")]:
            wiring.append([f"Fiziksel pin {pin} · BCM GPIO{bcm}", f"L298N {terminal}"])
            wire("pi", f"P{pin}", "driver", terminal, "#5296e8")
        for terminal, end in [("OUT3", "A"), ("OUT4", "B")]:
            wiring.append([f"L298N {terminal}", f"İkinci motor {end}"])
            wire("driver", terminal, "motor2", end, "#d4a545")
    detail = dict(parts=parts, wiring=wiring, img=f"assets/raspberry-pi/{slug}.png", steps=[
        "Enerjiyi kes. Bağlantıları tablodaki fiziksel pin numaralarına göre kur.",
        "Raspberry Pi OS'de gpiozero yoksa sudo apt install python3-gpiozero komutuyla kur.",
        *(["Raspberry Pi yapılandırmasından I²C arabirimini etkinleştir."] if i2c else []),
        *setup,
        "Kodu proje.py olarak kaydet, python3 proje.py ile çalıştır. Durdurmak için Ctrl+C kullan.",
        result,
    ], code=program, notes=[["BCM numaralandırma", "LED() çağrısındaki sayılar BCM numaralarıdır. Kabloları fiziksel pin numarasına göre tak."], ["Akım sınırı", "Her LED'in seri direnci kendi hattında kalmalıdır."], ["Beklenen sonuç", result]])
    if not leds:
        detail["notes"] = [note for note in detail["notes"] if note[0] != "Akım sınırı"]
    if analog:
        detail["steps"].insert(2, "Raspberry Pi yapılandırmasından SPI arabirimini etkinleştir. MCP3008'i 3,3 V ile besle.")
        detail["notes"].append(["SPI", "Varsayılan SPI0 CE0 kullanılır. MCP3008 pin numaraları DIP-16 kılıfı esas alır."])
    (assets / "p" / f"{slug}.json").write_text(json.dumps(detail, ensure_ascii=False, indent=2)+"\n")
    (docs / f"{slug}.json").write_text(json.dumps(dict(schemaVersion=1, circuit=dict(schemaVersion=1, components=components, wires=wires)), indent=2)+"\n")
    cards.append(dict(id=slug, t=title, d=summary, lv=(n - 1) // 20 + 1, n=n))

one_led = [((11, 17), "kırmızı", "#e84545")]
output(1, "ilk-led", "İlk LED", "GPIO17 üzerinden bir LED'i düzenli aralıklarla yakıp söndür.", one_led, """from gpiozero import LED
from signal import pause

with LED(17) as led:
    led.blink(on_time=1, off_time=1)
    pause()
""", "LED bir saniye yanar ve bir saniye söner.")
output(2, "sos", "SOS işareti", "Kısa ve uzun ışık darbelerini zamanlayarak SOS deseni oluştur.", one_led, """from gpiozero import LED
from time import sleep

UNIT = 0.2
with LED(17) as led:
    while True:
        for letter in ('...', '---', '...'):
            for i, symbol in enumerate(letter):
                led.on()
                sleep(UNIT * (3 if symbol == '-' else 1))
                led.off()
                if i < len(letter) - 1:
                    sleep(UNIT)
            sleep(3 * UNIT)
        sleep(4 * UNIT)
""", "Üç kısa, üç uzun ve üç kısa darbe görürsün. Sözcükler arasında daha uzun bir ara vardır.")
output(3, "trafik-isigi", "Trafik ışığı", "Üç LED ile bir trafik lambasının fazlarını sırayla çalıştır.", [
    ((11,17), "kırmızı", "#e84545"), ((13,27), "sarı", "#ffd030"), ((15,22), "yeşil", "#3fca72"),
], """from gpiozero import LED
from time import sleep

with LED(17) as red, LED(27) as yellow, LED(22) as green:
    while True:
        for light, seconds in ((red, 4), (green, 4), (yellow, 2)):
            light.on()
            sleep(seconds)
            light.off()
""", "Kırmızı ve yeşil dörder saniye, sarı iki saniye yanar.")
output(4, "yaya-gecidi", "Yaya geçidi", "Düğmeyle geçiş isteği ver ve trafik fazlarını sırayla değiştir.", [
    ((11, 17), "kırmızı", "#e84545"), ((13, 27), "sarı", "#ffd030"), ((15, 22), "yeşil", "#3fca72"),
], """from gpiozero import Button, LED
from time import sleep

with Button(23, bounce_time=0.03) as request, LED(17) as red, LED(27) as yellow, LED(22) as green:
    while True:
        green.on()
        request.wait_for_press()
        green.off()
        yellow.on()
        sleep(2)
        yellow.off()
        red.on()
        sleep(5)
        red.off()
        request.wait_for_release()
""", "Yeşilde düğmeye basınca sarı, sonra kırmızı yanar. Ardından yeşile dönülür.", button=True)
output(5, "dugmeyle-led", "Düğmeyle LED", "Dahili pull-up direnciyle bir düğmenin durumunu oku.", one_led, """from gpiozero import Button, LED
from signal import pause

with Button(23, pull_up=True, bounce_time=0.03) as button, LED(17) as led:
    button.when_pressed = led.on
    button.when_released = led.off
    if button.is_pressed:
        led.on()
    pause()
""", "Düğme basılıyken LED yanar, bırakınca söner.", button=True)
output(6, "ac-kapa", "Aç/kapa düğmesi", "Her yeni basışta LED'in önceki durumunu tersine çevir.", one_led, """from gpiozero import Button, LED
from signal import pause

with Button(23, pull_up=True, bounce_time=0.05) as button, LED(17) as led:
    button.when_pressed = led.toggle
    pause()
""", "İlk basış LED'i yakar. İkinci basış söndürür. Tuş bırakıldığında ışık değişmez.", button=True)
output(7, "temas-sicramasi", "Temas sıçraması", "Bir düğmenin ham ve filtrelenmiş kenarlarını karşılaştır.", one_led, """from collections import deque
from time import monotonic, sleep
from gpiozero import Button, LED

edges = deque()
with Button(23, pull_up=True) as button, LED(17) as led:
    button.when_pressed = lambda: edges.append(monotonic())
    last_accepted = float('-inf')
    raw = accepted = 0
    while True:
        while edges:
            timestamp = edges.popleft()
            raw += 1
            if timestamp - last_accepted >= 0.05:
                last_accepted = timestamp
                accepted += 1
                led.toggle()
            print(f'Ham: {raw}, kabul: {accepted}')
        sleep(0.01)
""", "Terminalde ham ve kabul edilen basışları görürsün. Düğme sıçrama üretirse ham sayaç daha hızlı artar.", button=True)
output(8, "uzun-basis", "Uzun basış menüsü", "Basış süresine göre kısa ve uzun eylemleri ayır.", one_led, """from gpiozero import Button, LED
from time import monotonic, sleep

with Button(23, bounce_time=0.03) as button, LED(17) as led:
    while True:
        button.wait_for_press()
        start = monotonic()
        button.wait_for_release()
        if monotonic() - start >= 0.7:
            print('Uzun basış: onay')
            led.on()
            sleep(1)
            led.off()
        else:
            print('Kısa basış: sonraki seçenek')
            led.on()
            sleep(0.15)
            led.off()
""", "Kısa dokunuş kısa bir ışık verir. 0,7 saniye veya daha uzun basış bir saniyelik ışık verir.", button=True)
output(9, "ikili-sayac", "İkili sayaç", "Sayıları dört LED üzerinde ikili olarak göster.", [
    ((11,17), "kırmızı", "#e84545"), ((13,27), "sarı", "#ffd030"),
    ((15,22), "yeşil", "#3fca72"), ((18,24), "mavi", "#5296e8"),
], """from contextlib import ExitStack
from time import sleep
from gpiozero import LED

with ExitStack() as stack:
    lights = [stack.enter_context(LED(pin)) for pin in (17, 27, 22, 24)]
    while True:
        for value in range(16):
            for bit, light in enumerate(lights):
                light.value = bool(value & (1 << bit))
            print(f'{value:02d}: {value:04b}')
            sleep(1)
""", "Dört LED 0 ile 15 arasındaki sayıları gösterir. GPIO17 en düşük değerli bittir.")
output(10, "renk-karistirici", "RGB renk karıştırıcı", "Üç ayrı renk kanalını PWM ile kontrol et. LED’leri aynı beyaz difüzör altında topla.", [
    ((11,17), "kırmızı", "#e84545"), ((13,27), "yeşil", "#3fca72"), ((15,22), "mavi", "#5296e8"),
], """from gpiozero import PWMLED
from time import sleep

with PWMLED(17) as red, PWMLED(27) as green, PWMLED(22) as blue:
    while True:
        for rgb in ((1, 0, 0), (1, 0.6, 0), (0, 1, 1), (0.6, 0, 1)):
            for channel, strength in zip((red, green, blue), rgb):
                channel.value = strength
            print(rgb)
            sleep(2)
""", "Üç LED’in göreli parlaklıkları değişir. Difüzörün üzerinde kırmızı, sarı, camgöbeği ve mor geçişleri görürsün.")
output(11, "nefes-alan-led", "Nefes alan LED", "PWM ve parlaklık eğrisi ile yumuşak bir geçiş oluştur.", one_led, """from gpiozero import PWMLED
from math import cos, tau
from time import monotonic, sleep

with PWMLED(17) as led:
    start = monotonic()
    while True:
        phase = (monotonic() - start) / 4
        brightness = (1 - cos(tau * phase)) / 2
        led.value = brightness ** 2.2
        sleep(0.02)
""", "LED dört saniyede bir yumuşakça aydınlanır ve tekrar söner.")
run_path(str(Path(__file__).with_name("gpio-ek.py")))["add"](output, one_led)
run_path(str(Path(__file__).with_name("dijital-sensor.py")))["add"](output, one_led)
run_path(str(Path(__file__).with_name("analog-sensor.py")))["add"](output, one_led)
run_path(str(Path(__file__).with_name("i2c-sensor.py")))["add"](output, one_led)
run_path(str(Path(__file__).with_name("tek-kablo.py")))["add"](output, one_led)
run_path(str(Path(__file__).with_name("giris-arabirim.py")))["add"](output, one_led)
run_path(str(Path(__file__).with_name("segment-ekran.py")))["add"](output)
run_path(str(Path(__file__).with_name("hareket-arabirim.py")))["add"](output, one_led)
run_path(str(Path(__file__).with_name("dc-motor.py")))["add"](output, one_led)
run_path(str(Path(__file__).with_name("veri-kaydi.py")))["add"](output)

run_path(str(Path(__file__).with_name("butunlesik.py")))["add"](output, one_led)

run_path(str(Path(__file__).with_name("robotik.py")))["add"](output)
run_path(str(Path(__file__).with_name("son-projeler.py")))["add"](output, one_led)
cards.sort(key=lambda card: card["n"])
(assets / "index.json").write_text(json.dumps(dict(projects=cards), ensure_ascii=False, indent=2)+"\n")
