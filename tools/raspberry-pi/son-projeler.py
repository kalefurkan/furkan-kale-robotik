"""Bütünleşik son altı uygulama."""

def add(output, led):
    output(95, "kamera-sehpasi", "İki eksenli kamera sehpası", "Joystick eksenlerini iki servonun sınırlı hareketine eşle.", [], """from time import sleep
from gpiozero import MCP3008, AngularServo

def speed(delta):
    return 2 * delta if abs(delta) > 0.07 else 0

with MCP3008(channel=0) as x, MCP3008(channel=1) as y, AngularServo(
    12, min_angle=-40, max_angle=40
) as pan, AngularServo(13, min_angle=-30, max_angle=30) as tilt:
    zero_x, zero_y = x.value, y.value
    a = b = 0.0
    while True:
        a = min(40, max(-40, a + speed(x.value - zero_x)))
        b = min(30, max(-30, b + speed(y.value - zero_y)))
        pan.angle, tilt.angle = a, b
        sleep(0.03)
""", "Joystick ortadayken başlat. Önce yüksüz dene. Servo sınırlarını sehpa hareketine göre küçült.",
        analog=("joystick", "1 × 3,3 V ile çalışan pasif analog joystick"), servo=True, servo2=True,
        setup=("Joysticki çizimdeki +5V etiketine rağmen 3,3 V ile besle.",
               "İki servo için kalkış akımını karşılayan harici 5 V kaynak kullan. Pi ile ortak GND kur."))
    output(96, "yem-dagitim-maketi", "Zamanlı yem dağıtım maketi", "RTC saatine göre servo kapağını aç ve dönüşünü anahtarla doğrula.", [], """from datetime import datetime
from pathlib import Path
from time import monotonic, sleep
from gpiozero import AngularServo, Button

paths = [p for p in Path('/sys/class/rtc').glob('rtc*')
         if 'ds3231' in (p / 'name').read_text().lower()]
if len(paths) != 1:
    raise SystemExit('DS3231 RTC bulunamadı.')
rtc = paths[0]
last = None
with AngularServo(12, min_angle=-30, max_angle=30) as flap, Button(23) as home:
    flap.angle = -30
    while True:
        stamp = datetime.fromisoformat((rtc / 'date').read_text().strip() + 'T' + (rtc / 'time').read_text().strip())
        if stamp.minute % 2 == 0 and stamp.replace(second=0) != last:
            last = stamp.replace(second=0)
            if not home.is_pressed:
                raise SystemExit('Kapalı konum doğrulanamadı.')
            flap.angle = 30
            sleep(0.8)
            flap.angle = -30
            deadline = monotonic() + 1.5
            while monotonic() < deadline and not home.is_pressed:
                sleep(0.02)
            if not home.is_pressed:
                raise SystemExit('Kapak başlangıç konumuna dönmedi.')
        sleep(0.25)
""", "Çift dakikada kapak bir kez açılır. Dönüşte anahtar kapanmazsa program durur. Maketi boş deneyerek başla.",
        servo=True, button=True, i2c=("ds3231", "1 × 3,3 V DS3231 RTC ve uygun yedek pil"),
        setup=("46. projedeki DS3231 Linux kurulumunu uygula.", "Butonu kapağın kapalı konumunda basılı kalacak biçimde yerleştir."))
    output(97, "istasyonlu-kacis", "İstasyonlu kaçış oyunu", "İki tuş ve ışık istasyonundan bir durum makinesi kur.", led, """from gpiozero import MCP3008, Button, LED
from time import monotonic, sleep

with MCP3008(channel=0) as light, Button(23, bounce_time=0.04) as a, Button(
    25, bounce_time=0.04
) as b, LED(17) as solved:
    print('İlk tuş → LDR’yi kapat → ikinci tuş')
    while True:
        a.wait_for_press()
        a.wait_for_release()
        deadline = monotonic() + 10
        while light.value > 0.30 and monotonic() < deadline:
            sleep(0.03)
        left = deadline - monotonic()
        if left > 0 and not b.is_pressed and b.wait_for_press(timeout=left):
            print('Çözüldü')
            solved.on()
            sleep(3)
            solved.off()
            b.wait_for_release()
        else:
            print('Tekrar dene')
""", "İlk tuşa bas, LDR’yi gölgele ve süre dolmadan ikinciye bas. Sıra doğruysa LED yanar.",
        analog=("ldr", "1 × LDR"), button=True, second=True)
    output(98, "sesli-mini-gosteri", "Sesli mini gösteri", "GPIO tuşlarıyla yerel ses kliplerini seç ve sırayla çal.", led, """from gpiozero import Button, LED
from pathlib import Path
from queue import Queue, Full
from subprocess import run

clips = ('merhaba.wav', 'final.wav')
if not all(Path(clip).is_file() for clip in clips):
    raise SystemExit('İki WAV dosyasını proje klasörüne ekle.')
events = Queue(maxsize=3)
with Button(23, bounce_time=0.05) as first, Button(25, bounce_time=0.05) as second, LED(17) as busy:
    def enqueue(index):
        try:
            events.put_nowait(index)
        except Full:
            pass
    first.when_pressed = lambda: enqueue(0)
    second.when_pressed = lambda: enqueue(1)
    while True:
        clip = clips[events.get()]
        busy.on()
        try:
            run(['aplay', '-q', clip], check=True)
        finally:
            busy.off()
""", "İki tuş farklı klipleri Pi’nin ses çıkışında oynatır. Çalma sırasında LED yanar.",
        button=True, second=True, setup=("sudo apt install alsa-utils ile aplay aracını kur.",
            "HDMI ekrana veya Pi OS’nin tanıdığı bir ses aygıtına hoparlör bağla. merhaba.wav ve final.wav dosyalarını proje.py yanına koy."))
    output(99, "sinif-cevre-gozlemevi", "Sınıf çevre gözlemevi", "Aynı yerel ağdaki iki istasyonun sıcaklıklarını karşılaştır.", led, """from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.request import build_opener, ProxyHandler
from urllib.parse import urlsplit
from ipaddress import IPv4Address
from gpiozero import LED
from pathlib import Path
from time import sleep
import json
import sys

def local_temperature():
    sensors = sorted(Path('/sys/bus/w1/devices').glob('28-*'))
    if len(sensors) != 1:
        raise ValueError('Tek bir DS18B20 bağla.')
    lines = (sensors[0] / 'w1_slave').read_text().splitlines()
    if len(lines) != 2 or not lines[0].endswith('YES') or 't=' not in lines[1]:
        raise ValueError('Hatalı sensör ölçümü.')
    return int(lines[1].split('t=', 1)[1]) / 1000

def lan_address(raw):
    addr = IPv4Address(raw)
    if not addr.is_private or addr.is_unspecified or addr.is_loopback or addr.is_link_local:
        raise ValueError('Pi’nin yerel IPv4 adresini gir.')
    return str(addr)

if len(sys.argv) != 3 or sys.argv[1] not in ('sun', 'karsilastir'):
    raise SystemExit('Kullanım: python3 proje.py sun|karsilastir YEREL_IP')
mode, ip = sys.argv[1], lan_address(sys.argv[2])
with LED(17) as lamp:
    if mode == 'sun':
        class Handler(BaseHTTPRequestHandler):
            def do_GET(self):
                if urlsplit(self.path).path != '/temperature':
                    self.send_error(404)
                    return
                try:
                    data = json.dumps({'celsius': local_temperature()}).encode()
                except (ValueError, OSError):
                    self.send_error(503)
                    return
                self.send_response(200)
                self.send_header('Content-Type', 'application/json')
                self.send_header('Content-Length', str(len(data)))
                self.end_headers()
                self.wfile.write(data)
                lamp.blink(on_time=0.1, off_time=0.1, n=1)
        with HTTPServer((ip, 8080), Handler) as server:
            server.serve_forever()
    else:
        opener = build_opener(ProxyHandler({}))
        while True:
            try:
                with opener.open(f'http://{ip}:8080/temperature', timeout=3) as stream:
                    remote = float(json.loads(stream.read(1024))['celsius'])
                local = local_temperature()
                if not -55 <= remote <= 125:
                    raise ValueError('Uzak ölçüm aralık dışında.')
                print(f'Yerel: {local:.2f} °C · diğer: {remote:.2f} °C · fark: {local-remote:+.2f} °C')
                lamp.value = abs(local - remote) >= 3
            except (OSError, ValueError, KeyError) as error:
                lamp.off()
                print('Ölçüm alınamadı:', error)
            sleep(5)
""", "Aynı devreyi iki Pi’de kur. Birinde sunucu, diğerinde karşılaştırma modunu çalıştır. İstemci iki değeri ve farkı gösterir.",
        onewire=1, setup=("Her istasyon için malzeme listesinden bir set hazırla. Her Pi’de 1-Wire arabirimini etkinleştir.",
            "Birinci Pi’de python3 proje.py sun YEREL_IP ile başlat. İkinci Pi’de python3 proje.py karsilastir YEREL_IP komutunda birincinin adresini kullan.",
            "Yalnızca izinli eğitim ağı kullan. 8080 için internet üzerinden port yönlendirme açma."))
    output(100, "kendi-olcum-istasyonun", "Kendi ölçüm istasyonunu tasarla", "Sensör, OLED, CSV ve eşik alarmını birleştir.", led, """from datetime import datetime, timezone
from pathlib import Path
from time import sleep
from gpiozero import LED
from PIL import Image, ImageDraw
import adafruit_ssd1306
import board
import csv

devices = list(Path('/sys/bus/w1/devices').glob('28-*'))
if len(devices) != 1:
    raise SystemExit('Tek bir DS18B20 bağla.')
threshold = float(input('Alarm sıcaklığı (°C): '))
if not -55 <= threshold <= 125:
    raise SystemExit('Eşik sensör aralığında olmalı.')
screen = adafruit_ssd1306.SSD1306_I2C(128, 64, board.I2C())
with LED(17) as alarm, open('istasyon.csv', 'a', newline='', encoding='utf-8') as file:
    writer = csv.writer(file)
    if file.tell() == 0:
        writer.writerow(('utc', 'celsius', 'durum'))

    while True:
        now = datetime.now(timezone.utc).isoformat()
        value = ''
        try:
            lines = (devices[0] / 'w1_slave').read_text().splitlines()
            if len(lines) != 2 or not lines[0].endswith('YES') or 't=' not in lines[1]:
                raise ValueError('Geçersiz sensör verisi.')
            value = int(lines[1].split('t=', 1)[1]) / 1000
            status = 'ALARM' if value >= threshold else 'NORMAL'
        except (ValueError, OSError):
            status = 'SENSOR HATASI'
        alarm.value = status == 'ALARM'
        writer.writerow((now, value, status))
        file.flush()
        image = Image.new('1', (128, 64))
        draw = ImageDraw.Draw(image)
        draw.text((4, 5), status, fill=255)
        if value != '':
            draw.text((4, 28), f'{value:.2f} C / esik {threshold:.1f}', fill=255)
        screen.image(image)
        screen.show()
        sleep(3)
""", "OLED ekranda ölçümü veya sensör durumunu gör. Eşik aşılınca LED yanar. Bütün örnekler istasyon.csv dosyasına yazılır.",
        onewire=1, i2c=("ssd1306", "1 × 3,3 V SSD1306 I²C OLED (128×64, 0x3C)"),
        setup=("1-Wire arabirimini etkinleştir ve yeniden başlat.",
            "sudo apt install python3-venv ile sanal ortam desteğini kur. python3 -m venv --system-site-packages .venv ile ortamı oluştur ve source .venv/bin/activate ile aç.",
            "python -m pip install adafruit-circuitpython-ssd1306 pillow komutuyla ekran paketlerini kur."))
