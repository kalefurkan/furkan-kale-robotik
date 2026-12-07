"""Çevre izleme ve otomasyon projeleri."""

def add(output, led):
    setup = (
        "sudo apt install python3-venv ile sanal ortam desteğini kur.",
        "python3 -m venv --system-site-packages .venv ile ortam oluştur ve source .venv/bin/activate ile aç.",
        "python -m pip install adafruit-circuitpython-bme280 komutuyla sürücüyü kur.",
    )
    bme = ("bme280", "1 × 3,3 V uyumlu BME280 (I²C 0x76)")
    base = """import board
from adafruit_bme280.basic import Adafruit_BME280_I2C
from gpiozero import LED
from time import sleep

sensor = Adafruit_BME280_I2C(board.I2C(), address=0x76)
"""
    output(81, "fide-kabini", "Akıllı fide kabini", "Günlük ışık çizelgesini sıcaklık histerezisiyle birleştir.", [
        ((11, 17), "sarı ışık göstergesi", "#ffd030"),
        ((13, 27), "kırmızı sıcaklık göstergesi", "#e84545"),
    ], base + """
from datetime import datetime

with LED(17) as light, LED(27) as hot:
    warm = False
    while True:
        hour = datetime.now().hour
        try:
            temperature = sensor.temperature
            if not -10 <= temperature <= 65:
                raise ValueError('Aralık dışı ölçüm')
            if temperature >= 29:
                warm = True
            elif temperature <= 27:
                warm = False
            light.value = 8 <= hour < 20 and not warm
            hot.value = warm
            print(f'{temperature:.1f} °C · ışık isteği: {light.value}')
        except (OSError, ValueError) as error:
            light.off()
            hot.on()
            print(error)
        sleep(2)
""", "Sarı LED aydınlatma isteğini, kırmızı LED fazla sıcaklığı veya sensör hatasını gösterir. Bu makette GPIO yalnızca gösterge LED’lerini sürer.", i2c=bme, setup=setup)
    output(83, "mini-hava-istasyonu", "Mini hava istasyonu", "Sıcaklık, nem ve basıncı terminal panosunda ve SQLite’ta eşle.", led, base + """
import sqlite3
from datetime import datetime, timezone
from contextlib import closing

with LED(17) as logged, closing(sqlite3.connect('hava.db')) as db:
    db.execute('CREATE TABLE IF NOT EXISTS weather (utc TEXT, c REAL, rh REAL, hpa REAL)')
    while True:
        logged.off()
        try:
            c, rh, hpa = sensor.temperature, sensor.relative_humidity, sensor.pressure
            if not (-40 <= c <= 85 and 0 <= rh <= 100 and 300 <= hpa <= 1100):
                raise ValueError('Aralık dışı ölçüm')
            stamp = datetime.now(timezone.utc).isoformat(timespec='seconds')
            with db:
                db.execute('INSERT INTO weather VALUES (?, ?, ?, ?)', (stamp, c, rh, hpa))
            print(f'{stamp} | {c:6.2f} °C | {rh:6.2f} % | {hpa:7.2f} hPa')
            logged.blink(on_time=0.15, off_time=0.15, n=1)
        except (OSError, ValueError, sqlite3.Error) as error:
            print(error)
        sleep(10)
""", "Terminalde üç ölçüm tek satırda görünür. LED başarılı kayıtta kısa yanar. Önceki kayıtlar hava.db içinde korunur.", i2c=bme, setup=setup)
    output(82, "sulama-teshis", "Sulama teşhis masası", "Analog nem ölçümü geçersizse motor sürücüsünü kapat.", led, """from collections import deque
from statistics import median
from time import monotonic, sleep
from gpiozero import MCP3008, Motor, LED

with MCP3008(channel=0) as adc, LED(17) as warning, Motor(
    forward=19, backward=16, enable=12, pwm=True
) as pump:
    def reference(prompt):
        input(prompt)
        values = []
        for _ in range(12):
            values.append(adc.value)
            sleep(0.05)
        return median(values)

    dry = reference('Prob kuru topraktayken Enter: ')
    wet = reference('Prob nemli topraktayken Enter: ')
    if not (0.02 < dry < 0.98 and 0.02 < wet < 0.98 and abs(wet - dry) >= 0.08):
        raise SystemExit('Kalibrasyon geçersiz; motor kapalı.')
    next_cycle = monotonic()
    stop_at = 0
    history = deque(maxlen=5)
    try:
        while True:
            raw = adc.value
            now = monotonic()
            if not 0.02 < raw < 0.98:
                pump.stop()
                history.clear()
                stop_at = 0
                next_cycle = now + 10
                warning.on()
            else:
                history.append(raw)
                warning.off()
                if stop_at and now >= stop_at:
                    pump.stop()
                    stop_at = 0
                if len(history) == 5 and now >= next_cycle:
                    moisture = (median(history) - dry) / (wet - dry)
                    print(f'Bağıl nem: {moisture:.0%}')
                    if moisture < 0.25:
                        pump.forward(1)
                        stop_at = now + 1
                    next_cycle = now + 10
            sleep(0.1)
    finally:
        pump.stop()
""", "Kuru örnekte motor en fazla bir saniye döner. Sinyal 0 V veya 3,3 V’a yaklaşırsa motor durur ve LED yanar.", 
        analog=("soil", "1 × 3,3 V kapasitif toprak nem sensörü"), motor=True,
        setup=("İlk denemede pompa yerine devre görselindeki DC motoru kullan. Bu proje motorlu bir sulama maketidir.",
               "ENA köprüsünü çıkar. L298N 5 V mantık beslemesini modül talimatına göre yapılandır. Pi ile sürücünün GND’si ortak olmalı."))
    output(84, "havalandirma-onerisi", "Pencere havalandırma önerisi", "İki sıcaklık ve nem sensöründen mutlak nemi karşılaştır.", led, base + """
from math import exp

outside = Adafruit_BME280_I2C(board.I2C(), address=0x77)
def absolute_humidity(device):
    temperature = device.temperature
    humidity = device.relative_humidity
    if not -40 <= temperature <= 85 or not 0 < humidity <= 100:
        raise ValueError('Geçersiz sıcaklık veya nem')
    saturated = 6.112 * exp(17.67 * temperature / (temperature + 243.5))
    return 216.7 * (humidity / 100 * saturated) / (273.15 + temperature)

with LED(17) as suggestion:
    while True:
        try:
            indoor = absolute_humidity(sensor)
            outdoor = absolute_humidity(outside)
            suggestion.value = indoor - outdoor > 1.5
            print(f'İç {indoor:.1f} · dış {outdoor:.1f} g/m³')
        except (OSError, ValueError) as error:
            suggestion.off()
            print(error)
        sleep(5)
""", "Dış hava iç havadan en az 1,5 g/m³ daha kuruysa LED yanar. Bu, yalnızca nemi düşürmeye yönelik bir göstergedir.",
        i2c=bme, module=("bme280", "1 × ikinci BME280 modülü (I²C 0x77)",
                         [(17, "3,3 V", "VCC"), (20, "GND", "GND"), (3, "BCM GPIO2 · SDA", "SDA"), (5, "BCM GPIO3 · SCL", "SCL")]),
        setup=setup + ("Modüllerin adreslerini 0x76 ve 0x77 olarak ayarla. İki modülü aynı I²C hattına paralel bağla.",))
    camera = ("usbwebcam", "1 × USB UVC kamera", [("USB", "USB-A", "USB")])
    camera_setup = ("USB kamerayı bağla. sudo apt install python3-opencv v4l-utils komutuyla araçları kur.",
                    "v4l2-ctl --list-devices ile aygıtı bul. Başka kameralar bağlıysa VideoCapture(0) sayısını değiştir.")
    output(85, "bitki-buyume-kamerasi", "Bitki büyüme kamerası", "Sabit aralıklarla fotoğraf kaydederek bitki gelişimini izle.", led, """import cv2
from datetime import datetime
from pathlib import Path
from time import monotonic, sleep
from gpiozero import LED

folder = Path('bitki-kareleri')
folder.mkdir(exist_ok=True)
camera = cv2.VideoCapture(0, cv2.CAP_V4L2)
try:
    if not camera.isOpened():
        raise SystemExit('USB kamera açılamadı.')
    interval = 300
    due = monotonic()
    with LED(17) as lamp:
        while True:
            ok, image = camera.read()
            now = monotonic()
            if now >= due:
                due = now + interval
                if not ok:
                    print('Kare okunamadı.')
                    sleep(1)
                    continue
                path = folder / f'{datetime.now():%Y%m%d-%H%M%S-%f}.jpg'
                if cv2.imwrite(str(path), image):
                    lamp.blink(on_time=0.2, off_time=0.1, n=1)
                    print(path)
            sleep(0.08 if ok else 0.5)
finally:
    camera.release()
""", "Kamerayı sabitle ve aynı ışıkta bırak. Her beş dakikada bir JPEG oluşur. İlk deneme için interval değerini 10 yap.", module=camera, setup=camera_setup)
    output(86, "belge-kamerasi", "Masaüstü belge kamerası", "Fiziksel tuşa basıldığında yerel klasöre belge fotoğrafı kaydet.", led, """import cv2
from datetime import datetime
from pathlib import Path
from threading import Event
from gpiozero import Button, LED

folder = Path('belgeler')
folder.mkdir(exist_ok=True)
request = Event()
camera = cv2.VideoCapture(0, cv2.CAP_V4L2)
try:
    if not camera.isOpened():
        raise SystemExit('USB kamera açılamadı.')
    with Button(23, bounce_time=0.05) as key, LED(17) as lamp:
        key.when_pressed = request.set
        while True:
            ok, frame = camera.read()
            if not ok:
                raise RuntimeError('Kamera bağlantısı kesildi.')
            if request.is_set():
                request.clear()
                file = folder / f'belge-{datetime.now():%Y%m%d-%H%M%S-%f}.jpg'
                if cv2.imwrite(str(file), frame):
                    print(file)
                    lamp.blink(on_time=0.2, off_time=0.1, n=1)
finally:
    camera.release()
""", "Kamerayı bir kâğıda doğrult. Her basışta yerel belgeler klasörüne bir JPEG kaydedilir.", button=True, module=camera, setup=camera_setup)
    output(87, "renk-ayirma", "Renk ayırma istasyonu", "Kalibre edilmiş renk kanallarını okuyup maket yönlendiriciyi üç konuma getir.", [], """from gpiozero import AngularServo, DigitalInputDevice, DigitalOutputDevice
from threading import Lock
from time import sleep

edge_count = 0
lock = Lock()

def count():
    global edge_count
    with lock:
        edge_count += 1

filters = ((0, 0), (1, 1), (0, 1))
with DigitalOutputDevice(23) as s2, DigitalOutputDevice(24) as s3, DigitalInputDevice(
    25, pull_up=False
) as source, AngularServo(12, min_angle=-35, max_angle=35) as sorter:
    source.when_activated = count
    def reading():
        global edge_count
        values = []
        for a, b in filters:
            s2.value, s3.value = a, b
            sleep(0.04)
            with lock:
                edge_count = 0
            sleep(0.25)
            with lock:
                values.append(edge_count)
        return values

    input('Beyaz referans yerinde: Enter ')
    white = reading()
    if min(white) < 5:
        raise SystemExit('Referans sinyali yetersiz.')
    while True:
        if input('Kartı yerleştir; Enter veya q: ').strip().lower() == 'q':
            break
        scores = [value / baseline for value, baseline in zip(reading(), white)]
        best, second, _ = sorted(range(3), key=scores.__getitem__, reverse=True)
        if scores[best] - scores[second] < 0.12:
            sorter.angle = 0
            print('Belirsiz; ayırma yapılmadı.')
        else:
            sorter.angle = (-35, 0, 35)[best]
            print(('Kırmızı', 'Yeşil', 'Mavi')[best])
            sleep(1)
""", "Beyaz referanstan sonra tek renkli örnekleri aynı uzaklıkta okut. Kol −35°, 0° veya 35° konumuna gelir.",
        servo=True, module=("tcs3200", "1 × 3,3 V çıkışlı TCS3200 renk modülü",
         [(1, "3,3 V", "VCC"), (20, "GND", "GND"), (20, "GND", "S0"), (17, "3,3 V", "S1"),
          (16, "BCM GPIO23", "S2"), (18, "BCM GPIO24", "S3"), (22, "BCM GPIO25", "OUT"), (25, "GND", "OE")]),
        setup=("Servo kolunu yüksüz dene. S0 düşük ve S1 yüksek olduğunda sensör %2 frekans ölçeğindedir.",))
    output(88, "laboratuvar-dolabi", "Laboratuvar dolabı", "Maket dolapta bir etiket okumasını kapı açılma olayıyla eşle.", led, """import csv
import board
from adafruit_pn532.i2c import PN532_I2C
from datetime import datetime, timezone
from time import monotonic
from gpiozero import Button, LED

reader = PN532_I2C(board.I2C(), debug=False)
reader.SAM_configuration()
pending = None
with Button(23, pull_up=True, bounce_time=0.08) as closed, LED(17) as lamp, open(
    'dolap-olaylari.csv', 'a', newline='', encoding='utf-8'
) as file:
    writer = csv.writer(file)
    previous = closed.is_pressed
    while True:
        uid = reader.read_passive_target(timeout=0.1)
        now = monotonic()
        if uid is not None:
            pending = (bytes(uid).hex(), now + 10)
        current = closed.is_pressed
        if previous and not current:
            label = pending[0] if pending and now < pending[1] else 'etiket-yok'
            writer.writerow((datetime.now(timezone.utc).isoformat(), label))
            file.flush()
            print('Teslim olayı:', label)
            pending = None
        lamp.value = not current
        previous = current
""", "Örnek etiketi okut ve 10 saniye içinde maket kapıyı aç. Olay yerel dosyaya yazılır. Kapı kilidi veya yetkilendirme yoktur.",
        sensor=("switch", "1 × normalde açık reed anahtarı ve mıknatıs"),
        i2c=("pn532", "1 × 3,3 V uyumlu PN532 I²C modülü ve örnek NFC etiketi"),
        setup=("Mıknatısı kapı kapalıyken reed anahtarı kapanacak şekilde yerleştir.",
               "PN532’yi I²C moduna al. Python sanal ortamında python -m pip install adafruit-circuitpython-pn532 çalıştır."))
