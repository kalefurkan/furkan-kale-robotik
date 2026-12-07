"""Renk, etiket ve hareket algılama uygulamaları."""

def add(output, led):
    output(50, "renk-siniflandirici", "Renk sınıflandırıcı", "Kırmızı, yeşil ve mavi kanallarını beyaz referansa göre karşılaştır.", led, """from time import sleep
from gpiozero import DigitalInputDevice, DigitalOutputDevice, LED
from threading import Lock

counts = 0
lock = Lock()
def pulse():
    global counts
    with lock:
        counts += 1

filters = {'kirmizi': (0, 0), 'yesil': (1, 1), 'mavi': (0, 1)}
with DigitalOutputDevice(23) as s2, DigitalOutputDevice(24) as s3, DigitalInputDevice(25, pull_up=False) as signal, LED(17) as lamp:
    signal.when_activated = pulse
    def sample():
        global counts
        result = {}
        for name, (a, b) in filters.items():
            s2.value, s3.value = a, b
            sleep(0.05)
            with lock:
                counts = 0
            sleep(0.25)
            with lock:
                result[name] = counts
        return result

    input('Beyaz referansı yerleştir ve Enter: ')
    white = sample()
    if min(white.values()) < 5:
        raise SystemExit('Referans sinyali yetersiz; bağlantıyı ve ışığı kontrol et.')
    while True:
        measured = sample()
        normalized = {key: measured[key] / white[key] for key in white}
        ranked = sorted(normalized, key=normalized.get, reverse=True)
        color = ranked[0] if normalized[ranked[0]] - normalized[ranked[1]] > 0.12 else 'belirsiz'
        lamp.value = color != 'belirsiz'
        print(color, normalized)
""", "Beyaz kalibrasyondan sonra kırmızı, yeşil ve mavi kartları aynı uzaklıkta dene. Parlaklığı sabit tut.", module=(
        "tcs3200", "1 × 3,3 V ile çalıştığı belirtilen TCS3200 modülü",
        [(1, "3,3 V", "VCC"), (20, "GND", "GND"), (20, "GND", "S0"), (17, "3,3 V", "S1"),
         (16, "BCM GPIO23", "S2"), (18, "BCM GPIO24", "S3"), (22, "BCM GPIO25", "OUT"), (25, "GND", "OE")],
    ), setup=("S0 düşük ve S1 yüksek olduğunda çıkış %2 frekans ölçeğindedir. Yalnızca 3,3 V OUT veren modül kullan.",))
    output(51, "kart-tanima", "Kart tanıma laboratuvarı", "Laboratuvar etiketlerini bir yerel örnek listesinde sınıflandır.", led, """import board
from adafruit_pn532.i2c import PN532_I2C
from gpiozero import LED

sensor = PN532_I2C(board.I2C(), debug=False)
sensor.SAM_configuration()
tags = {}
print('İki örnek etiket okut.')
while len(tags) < 2:
    uid = sensor.read_passive_target(timeout=0.5)
    if uid is not None and bytes(uid) not in tags:
        tags[bytes(uid)] = input('Bu etiketin adı: ').strip() or 'Etiket'
with LED(17) as lamp:
    previous = None
    while True:
        uid = sensor.read_passive_target(timeout=0.4)
        key = bytes(uid) if uid is not None else None
        lamp.value = key in tags
        if key is not None and key != previous:
            print(tags.get(key, 'Bilinmeyen etiket'))
        previous = key
""", "İki laboratuvar etiketi kaydet. Kayıtlı etiketlerde LED yanar. Etiket kimliği tek başına kimlik doğrulama için yeterli değildir.", i2c=(
        "pn532", "1 × 3,3 V uyumlu PN532 I²C modülü ve iki ISO14443A etiketi"),
        setup=("Modülü I²C moduna getir.", "Python sanal ortamında python -m pip install adafruit-circuitpython-pn532 komutunu çalıştır."))
    output(53, "servo-konumlayici", "Servo konumlayıcı", "İstenen servo konumunu güvenli bir açı aralığında sınırla.", [], """from gpiozero import AngularServo

with AngularServo(12, min_angle=-45, max_angle=45, min_pulse_width=0.001, max_pulse_width=0.002) as servo:
    while True:
        command = input('Açı (-45..45), çıkmak için q: ').strip()
        if command.lower() == 'q':
            break
        try:
            angle = int(command)
        except ValueError:
            print('Tam sayı yaz.')
            continue
        if -45 <= angle <= 45:
            servo.angle = angle
        else:
            print('Açı sınır dışında.')
""", "0, −30 ve 30 dereceyi sırayla dene. İlk denemeyi kola yük takmadan yap ve uç konumlarda servo zorlanırsa darbe aralığını küçült.",
        servo=True, setup=("Servoyu harici 5 V kaynaktan besle. Kaynağın eksi ucunu Pi GND ile birleştir.",))
    output(58, "bilye-sayici", "Bilye sayıcı", "Bir optik kapıdan geçen nesneleri say.", led, """from gpiozero import Button, LED
from time import sleep

with Button(23, pull_up=True, bounce_time=0.01) as gate, LED(17) as lamp:
    total = 0
    gate.wait_for_release()
    while True:
        gate.wait_for_press()
        total += 1
        print(f'Bilye: {total}')
        lamp.on()
        gate.wait_for_release()
        sleep(0.05)
        lamp.off()
""", "Bilye ışın yolunu kestiğinde bir olay sayılır. Bilyeleri, aralarında ışının yeniden alıcıya ulaşacağı boşluk bırakarak geçir.", module=(
        "irsensor", "1 × 3,3 V uyumlu aktif düşük çıkışlı optik kesme modülü",
        [(1, "3,3 V", "VCC"), (20, "GND", "GND"), (16, "BCM GPIO23", "OUT")],
    ))
    output(59, "devir-gostergesi", "Devir göstergesi", "Hall sensörünün darbeleri arasındaki süreden RPM hesapla.", led, """from gpiozero import Button, LED
from statistics import median
from collections import deque
from queue import Empty, SimpleQueue
from time import monotonic

edges = SimpleQueue()
with Button(23, pull_up=True, bounce_time=0.003) as hall, LED(17) as lamp:
    hall.when_pressed = lambda: edges.put(monotonic())
    periods = deque(maxlen=5)
    previous = None
    while True:
        try:
            now = edges.get(timeout=2)
        except Empty:
            periods.clear()
            previous = None
            lamp.off()
            print('0 RPM / darbe alınmadı')
            continue
        if previous is not None:
            periods.append(now - previous)
            rpm = 60 / median(periods)
            print(f'{rpm:.1f} RPM')
            lamp.value = rpm >= 60
        previous = now
""", "Maket diske tek mıknatıs tak. Her tam tur bir darbe üretir. LED 60 RPM ve üzerinde yanar.", module=(
        "hallsensor", "1 × 3,3 V uyumlu aktif düşük Hall anahtar modülü ve bir mıknatıs",
        [(1, "3,3 V", "VCC"), (20, "GND", "GND"), (16, "BCM GPIO23", "DO")],
    ))
    output(54, "isik-yonu", "Işık yönü bulucu", "İki LDR değerinin farkıyla servo açısını küçük adımlarla düzelt.", [], """from gpiozero import MCP3008, AngularServo
from time import sleep

with MCP3008(channel=0) as left, MCP3008(channel=1) as right, AngularServo(
    12, min_angle=-40, max_angle=40, min_pulse_width=0.0011, max_pulse_width=0.0019
) as servo:
    angle = 0
    offset = 0
    input('İki LDR eşit aydınlatılmışken Enter: ')
    offset = sum(left.value - right.value for _ in range(20)) / 20
    while True:
        difference = left.value - right.value - offset
        if abs(difference) > 0.06:
            angle = min(40, max(-40, angle + (2 if difference > 0 else -2)))
            servo.angle = angle
        sleep(0.12)
""", "LDR’leri aralarında opak bir ayırıcıyla servo koluna sabitle. Işık sola kaydığında düzenek ters yöne dönüyorsa kodda adımın işaretini değiştir.", analog=("ldr", "1 × LDR"), analog2=True, servo=True)
    output(52, "joystick-cizici", "Joystick çizici", "İki analog ekseni çizim kaleminin hızına dönüştür.", [], """from gpiozero import MCP3008
import tkinter as tk

root = tk.Tk()
root.title('Joystick çizici · R ile temizle')
canvas = tk.Canvas(root, width=640, height=400, background='white')
canvas.pack()
root.bind('<r>', lambda _event: canvas.delete('all'))
px, py = 320.0, 200.0

with MCP3008(channel=0) as horizontal, MCP3008(channel=1) as vertical:
    center_x, center_y = horizontal.value, vertical.value
    def velocity(value, center):
        delta = value - center
        return 12 * delta if abs(delta) > 0.07 else 0

    def advance():
        global px, py
        nx = min(639, max(0, px + velocity(horizontal.value, center_x)))
        ny = min(399, max(0, py - velocity(vertical.value, center_y)))
        if (nx, ny) != (px, py):
            canvas.create_line(px, py, nx, ny, width=2, fill='#246a83')
        px, py = nx, ny
        root.after(25, advance)

    root.after(25, advance)
    root.mainloop()
""", "Programı açarken joystick ortada olsun. Çubuk hareket ettikçe çizgi oluşur. R ile temizle.",
        analog=("joystick", "1 × 3,3 V ile beslenebilen, iki pasif potansiyometreli analog joystick"),
        setup=("Raspberry Pi masaüstünde çalıştır. Tkinter yoksa sudo apt install python3-tk ile kur.",
               "MakersHub’daki joystick VCC etiketi +5V görünse de bu devrede pasif potansiyometreli modülü yalnızca 3,3 V ile besle. SW boş kalır."))
