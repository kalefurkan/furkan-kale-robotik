"""Saat ve kullanıcı girişleri."""

def add(output, led):
    output(46, "saatli-gorev", "Saatli görev", "RTC üzerinden saati okuyup bir zaman aralığında göstergeyi yak.", led, """from datetime import datetime, time
from pathlib import Path
from time import sleep
from gpiozero import LED

def rtc_time():
    for rtc in Path('/sys/class/rtc').glob('rtc*'):
        if 'ds3231' in (rtc / 'name').read_text().lower():
            return datetime.fromisoformat((rtc / 'date').read_text().strip() + 'T' + (rtc / 'time').read_text().strip())
    raise RuntimeError('DS3231 bulunamadı.')

with LED(17) as lamp:
    while True:
        try:
            now = rtc_time()
            lamp.value = time(8) <= now.time() < time(17)
            print(now.isoformat())
        except (OSError, RuntimeError, ValueError) as err:
            lamp.off()
            print(err)
        sleep(5)
""", "RTC 08.00 ile 17.00 arasında LED’i yakar. Denemek için saat aralığını mevcut RTC saatine göre değiştir.", i2c=("ds3231", "1 × 3,3 V DS3231 RTC ve modüle uygun yedek pil"), setup=(
        "/boot/firmware/config.txt dosyasına dtoverlay=i2c-rtc,ds3231 satırını ekle ve yeniden başlat.",
        "Önce sistem saatini ayarla, sonra /sys/class/rtc/rtc*/name ile DS3231 aygıtını belirle. Örneğin /dev/rtc1 ise sudo hwclock --rtc=/dev/rtc1 --systohc --utc ile RTC'ye UTC yaz.",
    ))
    output(47, "doner-menu", "Döner menü", "Enkoderi döndürerek menüde gezin, düğmeyle seç.", led, """from gpiozero import Button, LED, RotaryEncoder
from time import sleep

items = ['Ölçüm', 'Kayıt', 'LED']
with RotaryEncoder(23, 25, max_steps=0) as dial, Button(24, bounce_time=0.05) as select, LED(17) as lamp:
    previous = None
    while True:
        item = items[dial.steps % len(items)]
        if item != previous:
            print('Seçenek:', item)
            previous = item
        if select.is_pressed:
            print('Onay:', item)
            if item == 'LED':
                lamp.toggle()
            select.wait_for_release()
        sleep(0.01)
""", "Enkoderi döndürünce üç seçenek döngü halinde görünür. LED seçeneğinde basınca ışık değişir.", module=(
        "rotaryencoder", "1 × 3,3 V uyumlu KY-040 enkoder",
        [(1, "3,3 V", "VCC"), (20, "GND", "GND"), (16, "BCM GPIO23", "CLK"), (22, "BCM GPIO25", "DT"), (18, "BCM GPIO24", "SW")],
    ))
    rows = [(11, 17), (13, 27), (15, 22), (16, 23)]
    cols = [(18, 24), (22, 25), (29, 5), (31, 6)]
    output(48, "tus-matrisi", "Tuş matrisi", "Bir satırı etkinleştirip sütunları okuyarak 16 tuşu tara.", [], """from contextlib import ExitStack
from time import sleep
from gpiozero import DigitalInputDevice, DigitalOutputDevice

labels = ('123A', '456B', '789C', '*0#D')
with ExitStack() as stack:
    rows = [stack.enter_context(DigitalOutputDevice(pin)) for pin in (17, 27, 22, 23)]
    cols = [stack.enter_context(DigitalInputDevice(pin, pull_up=False)) for pin in (24, 25, 5, 6)]
    previous = None
    while True:
        keys = []
        for i, row in enumerate(rows):
            # Pasif satırları girişe bırak; çoklu basışta çıkışlar birbirini sürmesin.
            row.pin.function = 'output'
            row.on()
            sleep(0.001)
            keys.extend(labels[i][j] for j, col in enumerate(cols) if col.is_active)
            row.off()
            row.pin.function = 'input'
        key = keys[0] if len(keys) == 1 else None
        if key is not None and key != previous:
            print(key)
        previous = key
        sleep(0.03)
""", "Her tekli tuş basışı terminalde bir karakter yazar. Aynı anda birden fazla tuşa basma.", module=(
        "keypad4x4", "1 × pasif 4×4 tuş matrisi",
        [(pin, f"BCM GPIO{bcm}", f"{prefix}{i}") for prefix, line in (("R", rows), ("C", cols)) for i, (pin, bcm) in enumerate(line, 1)],
    ))
    output(49, "kumanda-cozumleyici", "Kumanda çözümleyici", "Kızılötesi kumandanın Linux giriş olaylarını kaydet.", led, """from pathlib import Path
from evdev import InputDevice, categorize, ecodes
from gpiozero import LED

path = input('IR giriş aygıtı (ör. /dev/input/event2): ').strip()
if not Path(path).exists():
    raise SystemExit('Giriş aygıtı bulunamadı.')
with LED(17) as lamp:
    device = InputDevice(path)
    try:
        for event in device.read_loop():
            if event.type == ecodes.EV_KEY:
                key = categorize(event)
                if key.keystate == key.key_down:
                    lamp.toggle()
                    print(key.keycode)
    finally:
        device.close()
""", "Desteklenen bir kumanda tuşuna basınca tuş adı terminale yazılır ve LED durum değiştirir.", module=(
        "irreceiver", "1 × 3,3 V uyumlu 38 kHz kızılötesi alıcı",
        [(1, "3,3 V", "VCC"), (20, "GND", "GND"), (16, "BCM GPIO23", "OUT")],
    ), setup=(
        "sudo apt install ir-keytable python3-evdev ile araçları kur.",
        "/boot/firmware/config.txt dosyasına dtoverlay=gpio-ir,gpio_pin=23 ekle ve yeniden başlat.",
        "sudo ir-keytable ile IR aygıtını belirle. Örneğin NEC için sudo ir-keytable -p nec -t ile protokolü ve tuş kodlarını kontrol et. Gerekirse kumandanla eşleşen bir tuş haritası yükle.",
        "Aygıt dosyasını belirledikten sonra erişim iznin yoksa bu örneği yerel Pi üzerinde sudo python3 proje.py ile çalıştır.",
    ))
    screen = ("ssd1306", "1 × 3,3 V SSD1306 I²C OLED, 128×64 (0x3C)")
    screen_setup = (
        "sudo apt install python3-venv ile sanal ortam desteğini kur.",
        "python3 -m venv --system-site-packages .venv ile ortam oluştur ve source .venv/bin/activate ile aç.",
        "python -m pip install adafruit-circuitpython-ssd1306 pillow komutuyla paketleri kur.",
    )
    display = """import board
import adafruit_ssd1306
from PIL import Image, ImageDraw
from gpiozero import Button, LED
from time import monotonic, sleep

screen = adafruit_ssd1306.SSD1306_I2C(128, 64, board.I2C())
"""
    output(44, "oled-sensor-panosu", "OLED sensör panosu", "Bir girişin durumunu ve toplam basışları iki ekran sayfasına ayır.", led, display + """
from queue import Empty, SimpleQueue

events = SimpleQueue()
with Button(23, bounce_time=0.04) as measure, Button(25, bounce_time=0.04) as change, LED(17) as lamp:
    measure.when_pressed = lambda: events.put('measure')
    change.when_pressed = lambda: events.put('page')
    count = page = 0
    while True:
        try:
            while True:
                if events.get_nowait() == 'measure':
                    count += 1
                else:
                    page = 1 - page
        except Empty:
            pass
        active = measure.is_pressed
        lamp.value = active
        image = Image.new('1', (128, 64))
        draw = ImageDraw.Draw(image)
        if page == 0:
            draw.text((4, 5), 'GIRIS DURUMU', fill=255)
            draw.text((4, 26), 'BASILI' if active else 'SERBEST', fill=255)
        else:
            draw.text((4, 5), 'OLCUM SAYACI', fill=255)
            draw.text((4, 26), str(count), fill=255)
        screen.image(image)
        screen.show()
        sleep(0.1)
""", "İlk buton ölçülen dijital giriştir. İkinci buton anlık durum ve basış sayacı arasında geçiş yapar.", i2c=screen, button=True, second=True, setup=screen_setup)
    output(45, "mini-histogram", "Mini histogram", "Potansiyometreden alınan son 16 ölçümü çubuklar halinde göster.", led, display + """
from collections import deque
from gpiozero import MCP3008

history = deque(maxlen=16)
with MCP3008(channel=0) as adc, LED(17) as lamp:
    while True:
        value = adc.value
        history.append(value)
        lamp.value = value > 0.75
        image = Image.new('1', (128, 64))
        draw = ImageDraw.Draw(image)
        draw.text((4, 1), f'Son: {value:.0%}', fill=255)
        for i, sample in enumerate(history, 16 - len(history)):
            height = round(48 * sample)
            if height:
                draw.rectangle((i * 8 + 1, 63 - height, i * 8 + 6, 62), fill=255)
        screen.image(image)
        screen.show()
        sleep(0.25)
""", "Potu çevirince sağdaki yeni çubuklar değişir. Ekran yaklaşık son dört saniyeyi gösterir.",
        i2c=screen, analog=("pot", "1 × 10 kΩ potansiyometre"), setup=screen_setup)
