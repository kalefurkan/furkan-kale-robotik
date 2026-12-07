"""I²C çevre ve hareket ölçümleri."""

def add(output, led):
    bme = ("bme280", "1 × 3,3 V uyumlu I²C BME280 (adres 0x76)")
    setup = (
        "sudo apt install python3-venv ile sanal ortam desteğini kur.",
        "python3 -m venv --system-site-packages .venv komutuyla bir ortam oluştur ve source .venv/bin/activate ile aç.",
        "python -m pip install adafruit-circuitpython-bme280 komutuyla sensör kütüphanesini kur.",
    )
    base = """import board
from adafruit_bme280.basic import Adafruit_BME280_I2C
from gpiozero import LED
from time import sleep

sensor = Adafruit_BME280_I2C(board.I2C(), address=0x76)
"""
    output(35, "hava-basinci", "Hava basıncı", "BME280 ölçümünü başlangıç değerine göre karşılaştır.", led, base + """
reference = sum(sensor.pressure for _ in range(16)) / 16
with LED(17) as lamp:
    while True:
        pressure = sensor.pressure
        change = pressure - reference
        lamp.value = abs(change) >= 1
        print(f'{pressure:.2f} hPa · başlangıca göre {change:+.2f} hPa')
        sleep(1)
""", "Terminal istasyon basıncını ve değişimi gösterir. Hava raporları deniz seviyesine indirgenmiş basınç verebilir.", i2c=bme, setup=setup)
    output(36, "ciy-noktasi", "Çiy noktası", "Sıcaklık ve bağıl nemden yoğuşma eşiğini hesapla.", led, base + """
from math import log

with LED(17) as lamp:
    while True:
        temperature = sensor.temperature
        humidity = sensor.relative_humidity
        if not 0 < humidity <= 100:
            print('Geçersiz nem ölçümü.')
            lamp.off()
        else:
            a, b = 17.62, 243.12
            gamma = log(humidity / 100) + a * temperature / (b + temperature)
            dew = b * gamma / (a - gamma)
            lamp.value = temperature - dew <= 3
            print(f'Ortam {temperature:.1f} °C · Nem %{humidity:.0f} · Çiy {dew:.1f} °C')
        sleep(2)
""", "LED çiy noktası hava sıcaklığına 3 °C veya daha yakınsa yanar. Bir yüzeyin yoğuşma riski için yüzey sıcaklığını ayrıca ölç.", i2c=bme, setup=setup)
    output(39, "dijital-pusula", "Dijital pusula", "Yatay daire çizerek eksen ofsetlerini ölç ve yönü hesapla.", led, """from math import atan2, degrees
from time import sleep
from gpiozero import LED
from smbus2 import SMBus

ADDRESS = 0x1e
def read_xy(bus):
    data = bus.read_i2c_block_data(ADDRESS, 0x03, 6)
    x = int.from_bytes(bytes(data[0:2]), 'big', signed=True)
    y = int.from_bytes(bytes(data[4:6]), 'big', signed=True)
    return x, y

with SMBus(1) as bus, LED(17) as north:
    bus.write_byte_data(ADDRESS, 0x00, 0x70)
    bus.write_byte_data(ADDRESS, 0x01, 0x20)
    bus.write_byte_data(ADDRESS, 0x02, 0x00)
    input('Enter sonrası kartı yatay tutarak 10 saniye tam tur çevir: ')
    samples = []
    for _ in range(100):
        samples.append(read_xy(bus))
        sleep(0.1)
    x_values, y_values = zip(*samples)
    offset_x = (min(x_values) + max(x_values)) / 2
    offset_y = (min(y_values) + max(y_values)) / 2
    while True:
        x, y = read_xy(bus)
        heading = degrees(atan2(y - offset_y, x - offset_x)) % 360
        north.value = heading < 15 or heading > 345
        print(f'Manyetik yön: {heading:.0f}°')
        sleep(0.3)
""", "Yatay döndürdüğünde açı değişir. LED, sensörün +X yönü manyetik kuzeye yakınken yanar. QMC5883L farklı yazmaçlar kullanır.", i2c=("hmc5883l", "1 × gerçek HMC5883L modülü (I²C 0x1E)"), setup=("sudo apt install python3-smbus2 komutuyla I²C Python paketini kur.",))
    output(40, "hareket-gunlugu", "Hareket günlüğü", "İvme büyüklüğündeki kısa değişimleri tarihle kaydet.", led, """from datetime import datetime
from math import sqrt
from time import monotonic, sleep
from gpiozero import LED
from smbus2 import SMBus

ADDRESS = 0x68
with SMBus(1) as bus, LED(17) as lamp, open('hareket.log', 'a', encoding='utf-8') as log:
    bus.write_byte_data(ADDRESS, 0x6b, 0)
    bus.write_byte_data(ADDRESS, 0x1c, 0)
    next_event = lit_until = 0
    while True:
        data = bus.read_i2c_block_data(ADDRESS, 0x3b, 6)
        axes = [int.from_bytes(bytes(data[i:i + 2]), 'big', signed=True) / 16384
                for i in (0, 2, 4)]
        magnitude = sqrt(sum(axis ** 2 for axis in axes))
        now = monotonic()
        if abs(magnitude - 1) >= 0.35 and now >= next_event:
            log.write(f'{datetime.now().isoformat(timespec="seconds")} {magnitude:.2f} g' + chr(10))
            log.flush()
            next_event, lit_until = now + 1, now + 0.3
        lamp.value = now < lit_until
        sleep(0.02)
""", "Kartı güvenli biçimde hafifçe sarsınca LED kısa süre yanar ve hareket.log dosyasına satır eklenir.", i2c=("mpu6050", "1 × MPU6050 modülü (AD0 düşük, I²C 0x68)"), setup=("sudo apt install python3-smbus2 komutuyla I²C Python paketini kur.",))
    tof = ("vl53l0x", "1 × VL53L0X I²C mesafe modülü (3,3 V besleme ve mantık)")
    tof_setup = (
        "sudo apt install python3-venv ile sanal ortam desteğini kur.",
        "python3 -m venv --system-site-packages .venv ile ortam oluştur ve source .venv/bin/activate ile aç.",
        "python -m pip install adafruit-circuitpython-vl53l0x komutuyla sürücüyü kur.",
    )
    distance = """import adafruit_vl53l0x
import board
from gpiozero import LED
from time import monotonic, sleep

sensor = adafruit_vl53l0x.VL53L0X(board.I2C())
"""
    output(33, "mesafe-olcer", "Mesafe ölçer", "ToF sensöründen milimetre oku ve medyanla sıçramaları azalt.", led, distance + """
from statistics import median

with LED(17) as lamp:
    while True:
        samples = []
        for _ in range(5):
            value = sensor.range
            if 40 <= value <= 1000:
                samples.append(value)
        if not samples:
            print('Hedef ölçüm aralığında değil.')
            lamp.off()
        else:
            mm = median(samples)
            print(f'{mm:.0f} mm')
            lamp.value = mm <= 200
        sleep(0.2)
""", "Düz bir hedefi sensörün karşısına tut. Terminal mesafeyi milimetreyle gösterir. 200 mm altında LED yanar.", i2c=tof, setup=tof_setup)
    output(34, "park-yardimcisi", "Park yardımcısı", "Hedef yaklaştıkça ışık uyarısının aralığını kısalt.", led, distance + """
with LED(17) as lamp:
    last_pulse = float('-inf')
    while True:
        mm = sensor.range
        now = monotonic()
        if 0 < mm <= 100:
            lamp.on()
        elif mm <= 0 or mm > 700:
            lamp.off()
            last_pulse = float('-inf')
        else:
            interval = 0.2 + (mm - 100) / 600 * 0.9
            if now - last_pulse >= interval:
                last_pulse = now
            lamp.value = now - last_pulse < 0.09
        sleep(0.01)
""", "Maket bir aracı sensöre yaklaştır. 700 mm içinde yanıp sönme başlar ve 100 mm içinde LED sabit yanar.", i2c=tof, setup=tof_setup)
