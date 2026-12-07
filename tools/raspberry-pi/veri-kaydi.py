"""DS18B20 ile yerel ölçüm kayıtları."""

def add(output):
    setup = ("sudo raspi-config ile 1-Wire arabirimini etkinleştir ve yeniden başlat.",)
    base = """from pathlib import Path
from datetime import datetime, timezone
from time import sleep

sensors = sorted(Path('/sys/bus/w1/devices').glob('28-*'))
if len(sensors) != 1:
    raise SystemExit('Bir DS18B20 bağla.')

def read_temperature():
    lines = (sensors[0] / 'w1_slave').read_text().splitlines()
    if len(lines) != 2 or not lines[0].endswith('YES') or 't=' not in lines[1]:
        raise ValueError('Sensör verisi doğrulanamadı.')
    return int(lines[1].split('t=', 1)[1]) / 1000

"""
    def project(n, slug, title, summary, code, result):
        output(n, slug, title, summary, [], base + code, result, onewire=1, setup=setup)

    project(61, "csv-sicaklik", "CSV sıcaklık kaydı", "Zaman damgalı sıcaklık ölçümlerini tek dosyada biriktir.", """import csv

path = Path('sicaklik.csv')
with path.open('a', newline='', encoding='utf-8') as output:
    writer = csv.writer(output)
    if output.tell() == 0:
        writer.writerow(('zaman_utc', 'sicaklik_c'))
    while True:
        try:
            value = read_temperature()
            writer.writerow((datetime.now(timezone.utc).isoformat(), f'{value:.3f}'))
            output.flush()
        except (ValueError, OSError) as error:
            print(error)
        sleep(10)
""", "Her 10 saniyede CSV’ye satır eklenir. Programı yeniden başlatınca eski satırlar korunur.")
    project(62, "gunluk-dosya", "Günlük dosya döndürme", "Yerel tarihe göre ölçüm dosyasını değiştir.", """import csv

archive = Path('gunluk')
archive.mkdir(exist_ok=True)
while True:
    now = datetime.now().astimezone()
    path = archive / f'{now.date()}.csv'
    try:
        value = read_temperature()
        with path.open('a', newline='', encoding='utf-8') as output:
            writer = csv.writer(output)
            if output.tell() == 0:
                writer.writerow(('zaman_yerel', 'sicaklik_c'))
            writer.writerow((now.isoformat(), f'{value:.3f}'))
        print(path)
    except (ValueError, OSError) as error:
        print(error)
    sleep(15)
""", "Ölçümler günün tarihini taşıyan CSV’ye yazılır. Tarih değiştiğinde yeni dosya açılır.")
    project(63, "sqlite-hava-istasyonu", "SQLite hava istasyonu", "Yerel veri tabanında son saat içindeki sıcaklığı sorgula.", """from contextlib import closing
import sqlite3
from time import time

with closing(sqlite3.connect('istasyon.db')) as db:
    db.execute('CREATE TABLE IF NOT EXISTS readings (epoch REAL NOT NULL, celsius REAL NOT NULL)')
    db.execute('CREATE INDEX IF NOT EXISTS readings_epoch ON readings(epoch)')
    while True:
        try:
            value = read_temperature()
        except (OSError, ValueError) as error:
            print(error)
            sleep(30)
            continue
        now = time()
        with db:
            db.execute('INSERT INTO readings VALUES (?, ?)', (now, value))
        count, mean = db.execute(
            'SELECT COUNT(*), AVG(celsius) FROM readings WHERE epoch BETWEEN ? AND ?',
            (now - 3600, now),
        ).fetchone()
        print(f'Son bir saat: {count} ölçüm · ortalama {mean:.2f} °C')
        sleep(30)
""", "Program yeniden başlatıldığında aynı SQLite dosyasındaki önceki ölçümleri de kullanır.")
    project(64, "olcum-hatasi", "Ölçüm hatası günlüğü", "Aykırı değerleri ve okuma hatalarını JSON satırlarına kaydet.", """import json

with Path('olcum.jsonl').open('a', encoding='utf-8', buffering=1) as log:
    while True:
        record = {'utc': datetime.now(timezone.utc).isoformat()}
        try:
            value = read_temperature()
            record.update(celsius=value, status='ok' if -10 <= value <= 55 else 'aykiri')
        except (OSError, ValueError) as error:
            record.update(status='hata', neden=str(error))
        print(json.dumps(record, ensure_ascii=False), file=log)
        sleep(5)
""", "Günlükte her satır bir JSON nesnesidir. Ortam aralığı dışındaki ölçümler silinmeden işaretlenir.")
    project(65, "saatlik-istatistik", "Saatlik istatistik", "Son bir saatin en düşük, en yüksek ve ortanca sıcaklığını hesapla.", """from collections import deque
from statistics import median
from time import monotonic

samples = deque()
while True:
    now = monotonic()
    while samples and samples[0][0] < now - 3600:
        samples.popleft()
    try:
        samples.append((now, read_temperature()))
    except (OSError, ValueError) as error:
        print(error)
    values = [value for _, value in samples]
    if values:
        print(f'{len(values)} ölçüm · alt {min(values):.2f} · üst {max(values):.2f} · ortanca {median(values):.2f} °C')
    sleep(15)
""", "İstatistikler yalnızca son saatin geçerli verilerini içerir. Yeniden başlatmada pencere boşalır.")
    output(66, "ofis-isigi-grafigi", "Ofis ışığı grafiği", "LDR ölçümlerini saatlik gruplara ayırıp SVG grafik oluştur.", [], """import csv
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from statistics import mean
from time import sleep
from gpiozero import MCP3008

path = Path('isik.csv')
with MCP3008(channel=0) as adc:
    while True:
        now = datetime.now().astimezone().isoformat(timespec='seconds')
        with path.open('a', newline='', encoding='utf-8') as file:
            csv.writer(file).writerow((now, adc.value))
        hours = defaultdict(list)
        with path.open(newline='', encoding='utf-8') as file:
            for stamp, sample in csv.reader(file):
                hours[stamp[:13]].append(float(sample))
        values = [mean(hours[key]) for key in sorted(hours)[-24:]]
        points = ' '.join(f'{20 + i * 20},{130 - val * 100:.1f}' for i, val in enumerate(values))
        Path('isik.svg').write_text(
            '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 520 150">'
            '<rect width="520" height="150" fill="white"/>'
            '<text x="20" y="20" font-size="13">Son 24 kayitli saat · bagil isik</text>'
            '<path d="M20 30V130H500" fill="none" stroke="#aaa"/>'
            f'<polyline points="{points}" fill="none" stroke="#17644f" stroke-width="3"/></svg>',
            encoding='utf-8',
        )
        sleep(60)
""", "isik.svg dosyasını tarayıcıda aç. Eğri kaydedilen saatlerin ortalamasını gösterir. Deneme için beklemeyi kısaltabilirsin.",
        analog=("ldr", "1 × LDR"))
    output(67, "sensor-karsilastirma", "Sensör karşılaştırma", "İki DS18B20 ölçümü arasındaki ortalama farkı hesapla.", [], """from pathlib import Path
from statistics import mean
from time import sleep

devices = sorted(Path('/sys/bus/w1/devices').glob('28-*'))
if len(devices) != 2:
    raise SystemExit('İki DS18B20 bağla.')

def read(sensor):
    lines = (sensor / 'w1_slave').read_text().splitlines()
    if len(lines) != 2 or not lines[0].endswith('YES') or 't=' not in lines[1]:
        raise ValueError('Geçersiz 1-Wire verisi')
    return int(lines[1].split('t=', 1)[1]) / 1000

samples = []
for _ in range(30):
    try:
        a, b = [read(path) for path in devices]
        samples.append(a - b)
        print(f'A: {a:.3f}; B: {b:.3f}; fark: {a-b:+.3f}')
    except (OSError, ValueError) as error:
        print(error)
    sleep(1)
if samples:
    print(f'Ortalama A-B sapması: {mean(samples):+.3f} °C ({len(samples)} çift)')
""", "İki probu aynı ortamda tut. İşaretli ortalama fark, yalnızca o ortam ve ölçüm aralığı için bir karşılaştırmadır.",
        onewire=2, setup=setup)
    project(68, "yerel-json-api", "Yerel JSON API", "Son sıcaklık okumasını yalnızca Pi üzerinden erişilen bir JSON yolunda sun.", """import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Event, Lock, Thread

lock = Lock()
stop = Event()
latest = {'status': 'bekleniyor'}

def sample():
    global latest
    while not stop.is_set():
        reading = {'utc': datetime.now(timezone.utc).isoformat()}
        try:
            reading.update(status='ok', celsius=read_temperature())
        except (ValueError, OSError):
            reading.update(status='hata')
        with lock:
            latest = reading
        stop.wait(3)

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path != '/readings/latest':
            self.send_error(404)
            return
        with lock:
            body = json.dumps(latest).encode()
        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Cache-Control', 'no-store')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

with ThreadingHTTPServer(('127.0.0.1', 8080), Handler) as server:
    worker = Thread(target=sample)
    worker.start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        stop.set()
        worker.join()
""", "Pi’nin terminalinde curl http://127.0.0.1:8080/readings/latest çalıştır. JSON son sıcaklığı veya sensör durumunu döndürür.")
    project(69, "ortam-paneli", "Tarayıcıda ortam paneli", "Son 60 sıcaklık ölçümünü tarayıcıda tablo halinde göster.", """from collections import deque
from http.server import BaseHTTPRequestHandler, HTTPServer
from threading import Event, Lock, Thread

history = deque(maxlen=60)
lock = Lock()
stop = Event()

def collect():
    while not stop.is_set():
        try:
            item = (datetime.now().astimezone().strftime('%H:%M:%S'), f'{read_temperature():.2f}')
        except (ValueError, OSError):
            item = (datetime.now().astimezone().strftime('%H:%M:%S'), 'Okunamadı')
        with lock:
            history.appendleft(item)
        stop.wait(5)

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path != '/':
            self.send_error(404)
            return
        with lock:
            rows = ''.join(f'<tr><td>{stamp}</td><td>{value}</td></tr>' for stamp, value in history)
        page = ('<!doctype html><html lang="tr"><meta charset="utf-8">'
                '<meta http-equiv="refresh" content="5"><title>Ortam paneli</title>'
                '<h1>Sıcaklık geçmişi</h1><table><thead><tr><th>Saat</th>'
                f'<th>°C</th></tr></thead><tbody>{rows}</tbody></table></html>').encode()
        self.send_response(200)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.end_headers()
        self.wfile.write(page)

with HTTPServer(('127.0.0.1', 8080), Handler) as server:
    worker = Thread(target=collect)
    worker.start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        stop.set()
        worker.join()
""", "Pi tarayıcısında http://127.0.0.1:8080/ adresini aç. Tablo beş saniyede bir yenilenir.")
    output(70, "yerel-web-dugmesi", "Yerel web düğmesi", "Pi tarayıcısından LED’i üç saniyeliğine yak.", [((11, 17), "kırmızı", "#e84545")], """from http.server import BaseHTTPRequestHandler, HTTPServer
from secrets import token_urlsafe
from gpiozero import LED

key = token_urlsafe(24)
with LED(17) as lamp:
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path != '/':
                self.send_error(404)
                return
            page = ('<!doctype html><meta charset="utf-8"><title>LED</title>'
                    f'<form method="post" action="/pulse/{key}"><button>LED yak</button></form>').encode()
            self.send_response(200)
            self.send_header('Content-Type', 'text/html; charset=utf-8')
            self.end_headers()
            self.wfile.write(page)

        def do_POST(self):
            if self.path != f'/pulse/{key}':
                self.send_error(403)
                return
            lamp.blink(on_time=3, off_time=0, n=1)
            self.send_response(303)
            self.send_header('Location', '/')
            self.end_headers()

    with HTTPServer(('127.0.0.1', 8080), Handler) as server:
        server.serve_forever()
""", "Pi üzerinde http://127.0.0.1:8080/ adresini aç. Düğmeye basınca LED üç saniye sonra söner.")
    mqtt_setup = setup + (
        "sudo apt install mosquitto mosquitto-clients python3-paho-mqtt ile yerel araçları kur.",
        "Broker’ı yalnızca 127.0.0.1 üzerinde çalıştır. Ayrı terminalde mosquitto_sub -h 127.0.0.1 -t sinif/sicaklik -v ile dinle.",
    )
    output(71, "mqtt-ortam-kaydi", "MQTT ortam kaydı", "Sıcaklık örneklerini yerel broker’da bir konuya yayınla.", [], base + """import json
from paho.mqtt import publish

while True:
    try:
        value = read_temperature()
        data = {'utc': datetime.now(timezone.utc).isoformat(), 'celsius': value}
        publish.single('sinif/sicaklik', json.dumps(data), qos=1, hostname='127.0.0.1')
    except (ValueError, OSError) as error:
        print(error)
    sleep(10)
""", "Abone terminalinde her ölçüm zamanı ve sıcaklığıyla görünür.", onewire=1, setup=mqtt_setup)
    output(72, "mqtt-baglanti-kesintisi", "MQTT bağlantı kesintisi", "Broker yokken ölçümleri diskte sıraya al ve dönünce gönder.", [], base + """import json
import sqlite3
from contextlib import closing
from paho.mqtt import publish

with closing(sqlite3.connect('mqtt-kuyruk.db')) as db:
    db.execute('CREATE TABLE IF NOT EXISTS queue (id INTEGER PRIMARY KEY AUTOINCREMENT, body TEXT NOT NULL)')
    while True:
        try:
            value = read_temperature()
            with db:
                row = db.execute('INSERT INTO queue(body) VALUES (?)', ('',))
                key = row.lastrowid
                body = json.dumps({'id': key, 'utc': datetime.now(timezone.utc).isoformat(), 'celsius': value})
                db.execute('UPDATE queue SET body = ? WHERE id = ?', (body, key))
        except (ValueError, OSError) as error:
            print(error)
        for key, body in db.execute('SELECT id, body FROM queue ORDER BY id LIMIT 10').fetchall():
            try:
                publish.single('sinif/sicaklik', body, qos=1, hostname='127.0.0.1')
            except OSError as error:
                print('Kuyruk bekliyor:', error)
                break
            with db:
                db.execute('DELETE FROM queue WHERE id = ?', (key,))
        sleep(10)
""", "Yerel Mosquitto’yu durdurup yeniden başlat. Biriken ölçümler kimlik sırasıyla gönderilir. QoS 1 tekrar teslim edebilir; alıcı id ile ayıklayabilir.", onewire=1, setup=mqtt_setup)
    output(73, "otomatik-kayit", "Açılışta otomatik kayıt", "Sensör verisini kullanıcıya ait systemd servisiyle kaydet.", [], base + """import csv

path = Path.home() / 'sicaklik-servis.csv'
while True:
    try:
        current = read_temperature()
        with path.open('a', newline='', encoding='utf-8') as log:
            writer = csv.writer(log)
            if log.tell() == 0:
                writer.writerow(('utc', 'celsius'))
            writer.writerow((datetime.now(timezone.utc).isoformat(), f'{current:.3f}'))
    except (OSError, ValueError) as error:
        print(error, flush=True)
    sleep(15)
""", "Servis çalışırken ev klasöründeki sicaklik-servis.csv dosyası büyür. Durdurmak için systemctl --user disable --now sicaklik.service komutunu kullan.",
        onewire=1, setup=setup + (
            "Kodu ev klasöründe proje.py olarak kaydet ve mkdir -p ~/.config/systemd/user komutunu çalıştır.",
            "~/.config/systemd/user/sicaklik.service içine şu satırları yaz:\n[Unit]\nDescription=DS18B20 kayit\n[Service]\nExecStart=/usr/bin/python3 %h/proje.py\nRestart=on-failure\nRestartSec=5\n[Install]\nWantedBy=default.target",
            "systemctl --user daemon-reload ve systemctl --user enable --now sicaklik.service komutlarını çalıştır.",
            "Oturum açılmadan da başlaması gerekiyorsa kendi Pi’inde sudo loginctl enable-linger \"$USER\" çalıştır.",
        ))
    output(74, "ayar-dosyali-alarm", "Ayar dosyalı alarm", "Sıcaklık eşiğini JSON ayarından yükle ve değişiklikleri canlı uygula.",
        [((11, 17), "kırmızı", "#e84545")], base + """import json
from gpiozero import LED

settings = Path('ayar.json')
if not settings.exists():
    settings.write_text('{"alarm_c": 30}', encoding='utf-8')
threshold = 30.0
with LED(17) as lamp:
    while True:
        try:
            candidate = float(json.loads(settings.read_text())['alarm_c'])
            if not -20 <= candidate <= 70:
                raise ValueError('Eşik aralık dışında.')
            threshold = candidate
        except (ValueError, OSError, KeyError, TypeError) as error:
            print('Önceki eşik kullanılıyor:', error)
        try:
            value = read_temperature()
            lamp.value = value >= threshold
            print(f'{value:.2f} °C / eşik {threshold:.1f} °C')
        except (OSError, ValueError) as error:
            lamp.off()
            print(error)
        sleep(2)
""", "ayar.json içindeki alarm_c değerini değiştir. Program yeniden başlatılmadan yeni eşik uygulanır.", onewire=1, setup=setup)
    project(75, "olay-ozeti", "Çevrimdışı olay özeti", "Ölçümleri zaman dilimini koruyarak kaydet ve günlük özet çıkar.", """import csv
from collections import defaultdict
from contextlib import suppress
from statistics import mean

samples = Path('olay-olcumleri.csv')
with suppress(KeyboardInterrupt):
    while True:
        try:
            value = read_temperature()
            with samples.open('a', newline='', encoding='utf-8') as log:
                csv.writer(log).writerow((datetime.now().astimezone().isoformat(), value))
        except (ValueError, OSError) as error:
            print(error)
        sleep(5)
if samples.exists():
    days = defaultdict(list)
    with samples.open(newline='', encoding='utf-8') as log:
        for stamp, value in csv.reader(log):
            days[datetime.fromisoformat(stamp).date()].append(float(value))
    lines = [f'{day}: {len(values)} ölçüm · ortalama {mean(values):.2f} °C'
             for day, values in sorted(days.items())]
    Path('gunluk-ozet.txt').write_text(chr(10).join(lines), encoding='utf-8')
""", "Ölçüm alındıktan sonra Ctrl+C ile durdur. gunluk-ozet.txt yerel takvim gününe göre örnek sayısını ve ortalamayı gösterir.")
    output(76, "simultane-olcum", "Simültane sensör okuma", "Işık ve sıcaklık ölçümlerini birbirini bekletmeden örnekle.", [], base + """from concurrent.futures import ThreadPoolExecutor
from threading import Event
from gpiozero import MCP3008

stop = Event()
def collect(name, period, read):
    while not stop.is_set():
        try:
            print(datetime.now(timezone.utc).isoformat(), name, round(read(), 3), flush=True)
        except (OSError, ValueError) as error:
            print(name, error, flush=True)
        stop.wait(period)

with MCP3008(channel=0) as light, ThreadPoolExecutor(max_workers=2) as workers:
    tasks = [workers.submit(collect, 'isik', 0.5, lambda: light.value),
             workers.submit(collect, 'sicaklik', 4, read_temperature)]
    try:
        while not stop.wait(0.5):
            for task in tasks:
                if task.done():
                    task.result()
    except KeyboardInterrupt:
        pass
    finally:
        stop.set()
""", "Bağıl ışık yaklaşık yarım saniyede, sıcaklık yaklaşık dört saniyede bir terminale düşer.",
        analog=("ldr", "1 × LDR"), onewire=1, setup=setup)
    output(77, "dugme-olay-defteri", "Düğme olay defteri", "İki tuşu iki kategoriye eşle ve basış anını kaydet.", [], """from datetime import datetime, timezone
from queue import SimpleQueue
from gpiozero import Button
import csv

events = SimpleQueue()
with Button(23, bounce_time=0.05) as begin, Button(25, bounce_time=0.05) as finish:
    def event(kind):
        events.put((datetime.now(timezone.utc).isoformat(), kind))
    begin.when_pressed = lambda: event('basla')
    finish.when_pressed = lambda: event('bitir')
    with open('tus-olaylari.csv', 'a', newline='', encoding='utf-8') as file:
        writer = csv.writer(file)
        if file.tell() == 0:
            writer.writerow(('zaman_utc', 'kategori'))
        while True:
            row = events.get()
            writer.writerow(row)
            file.flush()
            print(*row)
""", "İlk düğmenin olayları basla, ikinci düğmenin olayları bitir olarak kaydedilir.", button=True, second=True)
    output(78, "kus-gozlem-sayaci", "Karanlıkta kuş gözlem sayacı", "Maket geçitten geçen nesneleri yalnızca düşük ışıkta kaydet.", [], """from gpiozero import MCP3008, Button
from datetime import datetime
import csv

with MCP3008(channel=0) as light, Button(23, bounce_time=0.025) as gate:
    input('LDR karanlık eşiğindeyken Enter: ')
    threshold = sum(light.value for _ in range(16)) / 16
    with open('gozlem.csv', 'a', newline='', encoding='utf-8') as file:
        writer = csv.writer(file)
        if file.tell() == 0:
            writer.writerow(('yerel_zaman', 'bagil_isik'))
        gate.wait_for_release()
        while True:
            gate.wait_for_press()
            value = light.value
            if value < threshold:
                writer.writerow((datetime.now().astimezone().isoformat(), round(value, 3)))
                file.flush()
                print('Gece geçişi kaydedildi')
            gate.wait_for_release()
""", "Maket kapısından bir nesne geçir. Ortam ayarladığın sınırdan karanlıksa bir satır eklenir. Sayaç kuş türünü tanımaz.",
        analog=("ldr", "1 × LDR"), module=("irsensor", "1 × 3,3 V aktif düşük optik kesme modülü",
            [(17, "3,3 V", "VCC"), (39, "GND", "GND"), (16, "BCM GPIO23", "OUT")]))
    output(80, "arsiv-disa-aktarma", "Arşiv dışa aktarma", "OLED ve iki tuşla ölçüm aralığını seçip CSV kopyası çıkar.", [], """from pathlib import Path
from datetime import datetime, timedelta, timezone
from time import sleep
import csv
import board
import adafruit_ssd1306
from PIL import Image, ImageDraw
from gpiozero import Button

path = Path('sicaklik.csv')
if not path.is_file():
    raise SystemExit('Önce 61. projeyle sicaklik.csv oluştur.')
screen = adafruit_ssd1306.SSD1306_I2C(128, 64, board.I2C())
days = [1, 3, 7, 30]
choice = 0

def draw(message):
    image = Image.new('1', (128, 64))
    paint = ImageDraw.Draw(image)
    paint.text((3, 5), f'Son {days[choice]} gun', fill=255)
    paint.text((3, 28), message, fill=255)
    screen.image(image)
    screen.show()

with Button(23, bounce_time=0.05) as select, Button(25, bounce_time=0.05) as export:
    draw('BIr: sec  Iki: kaydet')
    while True:
        if select.is_pressed:
            choice = (choice + 1) % len(days)
            draw('Bir: sec  Iki: kaydet')
            select.wait_for_release()
        if export.is_pressed:
            after = datetime.now(timezone.utc) - timedelta(days=days[choice])
            with path.open(newline='', encoding='utf-8') as data, open(
                'sicaklik-aktarim.csv', 'w', newline='', encoding='utf-8'
            ) as target:
                reader = csv.DictReader(data)
                writer = csv.DictWriter(target, fieldnames=['zaman_utc', 'sicaklik_c'])
                writer.writeheader()
                for row in reader:
                    if datetime.fromisoformat(row['zaman_utc']) >= after:
                        writer.writerow(row)
            draw('CSV kaydedildi')
            export.wait_for_release()
        sleep(0.025)
""", "İlk tuşla 1, 3, 7 veya 30 günü seç. İkinci tuş sicaklik-aktarim.csv dosyasını oluşturur.",
        i2c=("ssd1306", "1 × 3,3 V SSD1306 OLED (128×64, 0x3C)"), button=True, second=True,
        setup=("61. projenin sicaklik.csv dosyasını proje.py ile aynı klasöre koy.",
               "sudo apt install python3-venv ile sanal ortam desteğini kur. python3 -m venv --system-site-packages .venv ile ortamı oluştur ve source .venv/bin/activate ile aç.",
               "python -m pip install adafruit-circuitpython-ssd1306 pillow komutuyla ekran paketlerini kur."))
    output(79, "enerji-kestirimi", "Enerji kestirimi", "Düşük gerilimli sabit direnç yükünün enerjisini örneklerden hesapla.", [], """from time import monotonic, sleep
from gpiozero import MCP3008

RESISTANCE = 1000.0
REFERENCE = 3.3
with MCP3008(channel=0) as adc:
    last_time = monotonic()
    last_power = (adc.value * REFERENCE) ** 2 / RESISTANCE
    joules = 0
    while True:
        sleep(0.25)
        now = monotonic()
        volts = adc.value * REFERENCE
        amps = volts / RESISTANCE
        watts = volts * amps
        joules += (last_power + watts) * (now - last_time) / 2
        last_time, last_power = now, watts
        print(f'{volts:.2f} V · {amps*1000:.2f} mA · {watts*1000:.2f} mW · {joules:.5f} J')
""", "Potansiyometreyi çevirince 1 kΩ yük üzerindeki gerilim ve enerji birikim hızı değişir. Bu hesap direnç yükü içindir. Devreye harici gerilim bağlama.",
        analog=("pot", "1 × 10 kΩ potansiyometre"), resistive_load=True)
