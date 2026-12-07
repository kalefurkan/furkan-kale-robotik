"""İki motorlu robot maketi uygulamaları."""

def add(output):
    setup = (
        "ENA ve ENB köprülerini çıkar; PWM uçlarını tabloya göre bağla.",
        "L298N’in 5 V mantık regülatörünü 9 V motor kaynağıyla kullanım için modül kılavuzuna göre ayarla. 5 V çıkışını Pi’ye bağlama.",
        "İlk denemeyi tekerlekler havadayken yap. İleri komutunda bir tekerlek ters dönüyorsa o motorun iki ucunu enerji kapalıyken yer değiştir.",
    )
    base = """from gpiozero import Motor

with Motor(19, 16, enable=12) as left, Motor(20, 21, enable=13) as right:
"""
    output(89, "kumandali-mini-arac", "Kumandalı mini araç", "Yerel terminalden kısa hareket darbeleriyle iki motoru yönet.", [], base + """
    from time import sleep

    directions = {'i': (1, 1), 'g': (-1, -1), 's': (-1, 1), 'd': (1, -1)}
    while True:
        command = input('i ileri, g geri, s sol, d sağ, q çıkış: ').strip().lower()
        if command == 'q':
            break
        if command in directions:
            a, b = directions[command]
            try:
                for motor, direction in ((left, a), (right, b)):
                    (motor.forward if direction == 1 else motor.backward)(0.5)
                sleep(0.35)
            finally:
                left.stop()
                right.stop()
""", "Her komut yalnızca 350 ms hareket üretir. Yeni komut gelmezse araç durur.", motor=True, dual_motor=True, setup=setup)
    output(91, "engel-algilayan-arac", "Engel algılayan araç", "Ön mesafe azalınca dur, kısa bir dönüş yap ve yeniden ölç.", [], """import board
import adafruit_vl53l0x
from time import sleep
""" + base + """
    sensor = adafruit_vl53l0x.VL53L0X(board.I2C())
    try:
        while True:
            # Her ölçümden önce motorları durdur; geçersiz okuyuşta yürütme.
            left.stop()
            right.stop()
            mm = sensor.range
            if not 40 <= mm <= 1000:
                sleep(0.10)
            elif mm <= 220:
                left.backward(0.4)
                right.forward(0.4)
                sleep(0.2)
            else:
                left.forward(0.45)
                right.forward(0.45)
                sleep(0.1)
    finally:
        left.stop()
        right.stop()
""", "Engel 220 mm veya daha yakındaysa araç ileri gitmek yerine kısa bir yerinde dönüş yapar. Ölçüm aralık dışındaysa durur.",
        i2c=("vl53l0x", "1 × 3,3 V uyumlu VL53L0X modülü"), motor=True, dual_motor=True, setup=setup + (
            "Python sanal ortamına python -m pip install adafruit-circuitpython-vl53l0x ile sürücüyü kur.",
            "Devreyi yalnızca yerde, kısa bir deney parkurunda kullan. Bir güvenlik sistemi olarak kullanma.",
        ))
    def sensors(kind, terminal, title):
        return (
            (kind, f"1 × sol {title}", [(1, "3,3 V", "VCC"), (20, "GND", "GND"), (16, "BCM GPIO23", terminal)]),
            (kind, f"1 × sağ {title}", [(17, "3,3 V", "VCC"), (25, "GND", "GND"), (22, "BCM GPIO25", terminal)]),
        )
    ir_left, ir_right = sensors("irsensor", "OUT", "3,3 V uyumlu aktif düşük yansıma modülü")
    output(90, "cizgi-izleyen-arac", "Çizgi izleyen araç", "İki zemin sensöründen motor hızı düzeltmesi çıkar.", [], """from gpiozero import Button, Motor
from time import sleep

with Button(23, bounce_time=0.008) as l, Button(25, bounce_time=0.008) as r, Motor(
    19, 16, enable=12
) as left, Motor(20, 21, enable=13) as right:
    try:
        while True:
            pattern = (l.is_pressed, r.is_pressed)
            if pattern == (True, True):
                left.forward(0.45)
                right.forward(0.45)
            elif pattern == (True, False):
                left.forward(0.28)
                right.forward(0.52)
            elif pattern == (False, True):
                left.forward(0.52)
                right.forward(0.28)
            else:
                left.stop()
                right.stop()
            sleep(0.02)
    finally:
        left.stop()
        right.stop()
""", "Geniş çizgide her iki sensör aktifken araç düz gider. Bir sensör çizgiden çıkınca hızlar ayrılır. İkisi birden çizgiyi kaybederse durur.",
        motor=True, dual_motor=True, module=ir_left, module2=ir_right,
        setup=setup + ("Sensörleri aktif düşük çıkış çizgiyi gösterecek şekilde kalibre et. İki sensörün aralığı çizgiden biraz dar olmalı.",))
    hall_left, hall_right = sensors("hallsensor", "DO", "3,3 V uyumlu aktif düşük Hall modülü")
    output(92, "tekerlekli-odometre", "Tekerlekli odometre", "İki tekerlek darbesinden yaklaşık konum ve yön hesapla.", [], """from gpiozero import Button
from math import cos, sin, pi, degrees
from queue import SimpleQueue

PULSES = 4
WHEEL_RADIUS = 0.032
TRACK_WIDTH = 0.12
STEP = 2 * pi * WHEEL_RADIUS / PULSES
events = SimpleQueue()
x = y = angle = 0.0

with Button(23, bounce_time=0.003) as left, Button(25, bounce_time=0.003) as right:
    left.when_pressed = lambda: events.put((STEP, 0))
    right.when_pressed = lambda: events.put((0, STEP))
    while True:
        dl, dr = events.get()
        travel = (dl + dr) / 2
        turn = (dr - dl) / TRACK_WIDTH
        x += travel * cos(angle + turn / 2)
        y += travel * sin(angle + turn / 2)
        angle += turn
        print(f'x: {x:.3f} m y: {y:.3f} m yön: {degrees(angle):.1f}°')
""", "Tekerlekleri elle ileri çevir. Eşit darbelerde açı yaklaşık sabit kalır. Bu tek kanallı devre geri dönüşü algılamaz.",
        module=hall_left, module2=hall_right,
        setup=("Her tekerleğe eşit aralıklı dört mıknatıs yerleştir. Sabitlemeleri kontrol et.",
               "Yarıçapı, iki tekerlek merkezi arasındaki mesafeyi ve darbe sayısını kodda ölçtüğün değerlere göre ayarla.",))
    output(93, "hiz-kontrollu-motor", "Hız kontrollü motor", "Hall darbeleriyle ölçülen RPM’ye göre PWM değerini düzelt.", [], """from gpiozero import Button, Motor
from queue import Empty, SimpleQueue
from time import monotonic, sleep

edges = SimpleQueue()
target = 120
with Button(23, bounce_time=0.003) as hall, Motor(19, 16, enable=12) as actuator:
    hall.when_pressed = lambda: edges.put(monotonic())
    previous = None
    rpm = 0.0
    duty = 0.4
    started = monotonic()
    try:
        actuator.forward(duty)
        while monotonic() - started < 20:
            try:
                edge = edges.get(timeout=0.2)
            except Empty:
                if monotonic() - (previous if previous is not None else started) > 1.5:
                    print('Darbe yok: motor durdu.')
                    break
                continue
            if previous is not None:
                measured = 60 / max(0.05, edge - previous)
                rpm = measured if rpm == 0 else 0.7 * rpm + 0.3 * measured
                duty = min(0.75, max(0.25, duty + 0.001 * (target - rpm)))
                actuator.forward(duty)
                print(f'Hedef {target} · ölçülen {rpm:.0f} RPM · PWM {duty:.0%}')
            previous = edge
    finally:
        actuator.stop()
""", "Maket diskte tek mıknatıs kullan. PWM hedefe göre değişir. Darbe kesilirse veya 20 saniye dolarsa motor durur.",
        motor=True, module=hall_left, setup=setup + ("Mıknatısı sabit ve korumalı bir kola tak; önce elle çevirerek darbe aldığını kontrol et.",))
    output(94, "mini-tasima-bandi", "Mini taşıma bandı", "Maket bandını tuşla başlat, optik kapı veya zaman aşımıyla durdur.", [], """from gpiozero import Button, Motor
from time import monotonic, sleep

with Button(25, bounce_time=0.04) as start, Button(23, bounce_time=0.02) as gate, Motor(
    19, 16, enable=12
) as belt:
    while True:
        start.wait_for_press()
        if gate.is_pressed:
            print('Kapı dolu; bant başlamadı.')
        else:
            try:
                timeout = monotonic() + 3
                belt.forward(0.45)
                while monotonic() < timeout and not gate.is_pressed:
                    sleep(0.01)
            finally:
                belt.stop()
            print('Nesne bulundu.' if gate.is_pressed else 'Süre doldu.')
        start.wait_for_release()
""", "İkinci buton bandı başlatır. Nesne optik modülü tetiklerse bant durur. Üç saniyede nesne yoksa da durur.",
        motor=True, second=True, module=ir_left, setup=setup + ("Küçük, düşük kuvvetli eğitim maketi kullan. Optik çıkış nesne görüldüğünde düşük olmalı.",))
