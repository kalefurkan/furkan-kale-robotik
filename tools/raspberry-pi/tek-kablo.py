"""Linux 1-Wire sıcaklık projeleri."""

def add(output, led):
    setup = (
        "sudo raspi-config ile 1-Wire arabirimini etkinleştir ve Pi’yi yeniden başlat.",
        "ls /sys/bus/w1/devices/ komutuyla 28- ile başlayan sensör kimliklerini kontrol et.",
    )
    read = """from pathlib import Path
from time import sleep
from gpiozero import LED

def temperature(sensor):
    lines = (sensor / 'w1_slave').read_text().splitlines()
    if len(lines) != 2 or not lines[0].endswith('YES') or 't=' not in lines[1]:
        raise ValueError('Sensör doğrulama veya veri hatası')
    return int(lines[1].split('t=', 1)[1]) / 1000

sensors = sorted(Path('/sys/bus/w1/devices').glob('28-*'))
"""
    output(37, "tek-kablolu-termometre", "Tek kablolu termometre", "DS18B20 verisini doğrulayıp dereceye çevir.", led, read + """
if len(sensors) != 1:
    raise SystemExit('Tek bir DS18B20 bağla.')
with LED(17) as lamp:
    while True:
        try:
            value = temperature(sensors[0])
            print(f'{value:.2f} °C')
            lamp.value = value > 30
        except (OSError, ValueError) as error:
            print(error)
            lamp.off()
        sleep(1)
""", "Terminal sıcaklığı gösterir. Veri doğrulanamazsa uyarı verir ve LED söner.", onewire=1, setup=setup)
    output(38, "iki-bolgeli-sicaklik", "İki bölgeli sıcaklık", "Aynı hat üzerindeki iki sensörü kalıcı kimlikleriyle ayır.", led, read + """
if len(sensors) != 2:
    raise SystemExit('İki DS18B20 bağla.')
by_id = {sensor.name: sensor for sensor in sensors}
print('Sensör kimlikleri:', ', '.join(by_id))
inside = input('İç sensör kimliği: ').strip()
if inside not in by_id:
    raise SystemExit('Kimlik bulunamadı.')
outside = next(key for key in by_id if key != inside)
with LED(17) as lamp:
    while True:
        try:
            a = temperature(by_id[inside])
            b = temperature(by_id[outside])
            print(f'İç: {a:.2f} °C · Dış: {b:.2f} °C · Fark: {a-b:+.2f} °C')
            lamp.value = abs(a - b) >= 3
        except (OSError, ValueError) as error:
            print(error)
            lamp.off()
        sleep(1)
""", "İç sensörü önce tek başına bağlayıp kimliğini not al. İkisini bağlayınca terminal her iki sıcaklığı gösterir; fark 3 °C’ye ulaşırsa LED yanar.", onewire=2, setup=setup)
