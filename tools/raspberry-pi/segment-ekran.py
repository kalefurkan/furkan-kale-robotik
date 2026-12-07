"""Segment ekran ve zamanlayıcı projeleri."""

def add(output):
    output(41, "tek-haneli-sayac", "Tek haneli sayaç", "Yedi çıkışı bir arada değiştirerek 0–9 rakamlarını göster.", [], """from contextlib import ExitStack
from time import sleep
from gpiozero import LED

digits = ('abcdef', 'bc', 'abdeg', 'abcdg', 'bcfg',
          'acdfg', 'acdefg', 'abc', 'abcdefg', 'abcdfg')
with ExitStack() as stack:
    segments = {name: stack.enter_context(LED(pin))
                for name, pin in zip('abcdefg', (17, 27, 22, 23, 24, 25, 5))}
    while True:
        for pattern in digits:
            for name, lamp in segments.items():
                lamp.value = name in pattern
            sleep(1)
""", "Ekran saniyede bir ilerleyerek 0–9 sayar. Ekran üreticisinin pin şemasından a–g ve COM uçlarını bul; DP boş kalır.", segments=True)
    output(42, "dort-haneli-kronometre", "Dört haneli kronometre", "Tekdüze saatle geçen süreyi dakika ve saniye olarak göster.", [], """from time import monotonic, sleep
from gpiozero import Button
import tm1637

display = tm1637.TM1637(clk=23, dio=24)
display.brightness(2)
try:
    with Button(25, bounce_time=0.05) as reset:
        started = monotonic()
        previous = -1
        while True:
            now = monotonic()
            if reset.is_pressed:
                started = now
            elapsed = int(now - started)
            if elapsed != previous:
                minutes, seconds = divmod(elapsed % 6000, 60)
                display.numbers(minutes, seconds, colon=True)
                previous = elapsed
            sleep(0.05)
finally:
    display.show('    ')
""", "Ekran 00:00’dan başlar. Düğmeye basınca sıfırlanır. 99:59’dan sonra tekrar 00:00 gösterir.", second=True, module=(
        "tm1637", "1 × 3,3 V beslemede çalışması belirtilmiş, iki noktalı TM1637 modülü",
        [(1, "3,3 V", "VCC"), (20, "GND", "GND"), (16, "BCM GPIO23", "CLK"), (18, "BCM GPIO24", "DIO")],
    ), setup=(
        "sudo apt install python3-venv python3-rpi.gpio komutuyla hazırlık yap. Pi 5’te GPIO uyumluluğu için python3-rpi-lgpio paketini kullan.",
        "python3 -m venv --system-site-packages .venv ile ortam oluştur, source .venv/bin/activate ile aç.",
        "python -m pip install raspberrypi-tm1637 komutuyla sürücüyü kur.",
        "TM1637 modülünü 5 V’a bağlama. CLK ve DIO çekme dirençleri besleme gerilimine bağlı olabilir.",
    ))
    output(43, "kaydirilan-yazi", "Kaydırılan yazı", "SPI LED matris üzerinde harfleri sütun sütun kaydır.", [], """from time import sleep
from luma.core.interface.serial import spi, noop
from luma.core.legacy import text
from luma.core.legacy.font import CP437_FONT
from luma.core.render import canvas
from luma.led_matrix.device import max7219

message = 'MERHABA PI'
device = max7219(spi(port=0, device=0, gpio=noop()), cascaded=1)
device.contrast(12)
try:
    while True:
        for x in range(device.width, -8 * len(message), -1):
            with canvas(device) as draw:
                text(draw, (x, 0), message, fill='white', font=CP437_FONT)
            sleep(0.09)
finally:
    device.clear()
""", "MERHABA PI yazısı sağdan sola kayar. Varsa modüldeki giriş (IN) tarafını kullan ve ters görüntüde cihaz yönünü yazılımdan değiştir.", matrix=True, setup=(
        "SPI arabirimini etkinleştir. SPI0 için pin 19 MOSI, pin 23 SCLK ve pin 24 CE0 kullanılır.",
        "74AHCT125 tamponunu 5 V ile besle. Pi çıkışları A tarafına gider; 5 V Y uçları yalnızca matrise gider.",
        "100 nF kondansatörü 74AHCT125 besleme uçlarının yakınına tak. Matris modülü kendi bypass kondansatörlerini içermelidir.",
        "Python sanal ortamında python -m pip install luma.led_matrix komutuyla sürücüyü kur.",
    ))
