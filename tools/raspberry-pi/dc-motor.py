"""Tek kanallı DC motor sürücüsüyle hareket deneyleri."""

def add(output, led):
    setup = (
        "Kablolama sırasında her iki besleme kapalı olsun. ENA kısa devre köprüsünü çıkar; PWM sinyali ENA’ya gider.",
        "Kullandığın modülün kılavuzuna göre 9 V girişte kart üzerindeki 5 V mantık regülatörünü etkinleştir. L298N 5 V ucunu Pi’ye bağlama.",
        "Motoru sabitle ve dönen parçanın çevresini boş bırak. İlk denemeyi yüksüz yap.",
    )
    output(55, "motor-hiz-ayari", "Motor hız ayarı", "PWM görev oranıyla motoru kademeli çalıştır.", [], """from gpiozero import Motor
from time import sleep

with Motor(forward=19, backward=16, enable=12, pwm=True) as motor:
    try:
        for percent in range(35, 81, 5):
            motor.forward(percent / 100)
            print(f'PWM: {percent}%')
            sleep(0.5)
        sleep(2)
        for percent in range(80, 29, -5):
            motor.forward(percent / 100)
            sleep(0.25)
    finally:
        motor.stop()
""", "Motorun PWM oranı yükselir, sonra düşer. PWM yüzdesi doğrudan RPM ölçümü değildir.", motor=True, setup=setup)
    output(56, "motor-ileri-geri", "İleri/geri motor", "Dönüş yönünü değiştirmeden önce motoru durdur.", [], """from gpiozero import Motor
from time import sleep

with Motor(forward=19, backward=16, enable=12, pwm=True) as motor:
    try:
        while True:
            cmd = input('i: ileri, g: geri, q: çıkış: ').strip().lower()
            if cmd == 'q':
                break
            if cmd not in {'i', 'g'}:
                continue
            motor.stop()
            sleep(1)
            action = motor.forward if cmd == 'i' else motor.backward
            action(0.55)
            sleep(2)
            motor.stop()
    finally:
        motor.stop()
""", "i ve g farklı yönleri sürer. Motor her komuttan sonra otomatik durur.", motor=True, setup=setup)
    output(60, "iki-konumlu-mekanizma", "İki konumlu mekanizma", "Her yöndeki uç anahtarını ve süre sınırını kontrol et.", led, """from gpiozero import Motor, Button, LED
from time import monotonic, sleep

with Motor(forward=19, backward=16, enable=12, pwm=True) as motor, Button(
    23, bounce_time=0.02
) as left, Button(25, bounce_time=0.02) as right, LED(17) as moving:
    while True:
        cmd = input('s: sol, d: sağ, q: çıkış: ').lower().strip()
        if cmd == 'q':
            break
        if cmd not in {'s', 'd'}:
            continue
        limit = left if cmd == 's' else right
        if limit.is_pressed:
            print('Bu uç zaten etkin.')
            continue
        deadline = monotonic() + 2
        try:
            (motor.backward if cmd == 's' else motor.forward)(0.45)
            moving.on()
            while not limit.is_pressed and monotonic() < deadline:
                sleep(0.01)
        finally:
            motor.stop()
            moving.off()
        print('Uç algılandı.' if limit.is_pressed else 'Zaman aşımı; motor durdu.')
""", "İlk buton sol uç, ikinci buton sağ uç maketidir. İlgili tuşa basınca veya iki saniye dolunca motor durur.", motor=True, button=True, second=True, setup=setup)
    output(57, "adim-motoru-gosterge", "Adım motorlu gösterge", "Uç anahtarıyla başlangıcı bul ve belirli sayıda adım ilerle.", [], """from gpiozero import Button, DigitalOutputDevice
from time import sleep

with DigitalOutputDevice(12) as step, DigitalOutputDevice(19) as direction, DigitalOutputDevice(
    16, active_high=False
) as enable, Button(23, bounce_time=0.02) as home:
    def pulse():
        step.on()
        sleep(0.003)
        step.off()
        sleep(0.003)

    try:
        enable.on()
        direction.off()
        for _ in range(250):
            if home.is_pressed:
                break
            pulse()
        else:
            if not home.is_pressed:
                raise SystemExit('Başlangıç anahtarı bulunamadı.')
        print('Sıfır konumu bulundu.')
        direction.on()
        for _ in range(50):
            pulse()
        print('50 tam adım ileri.')
    finally:
        enable.off()
""", "Başlangıç anahtarı bulunursa düzenek durup ters yönde 50 adım ilerler. Anahtar görülmezse homing en fazla 250 adım sürer.",
        stepper=True, button=True, setup=(
            "Motor bobin çiftlerini üretici bilgisi veya multimetreyle tanı. Motor kablolarını enerjiliyken takıp çıkarma.",
            "100 µF kondansatörü VMOT ile güç GND arasına sürücüye yakın tak; polariteyi kontrol et.",
            "Tam adım için MS1, MS2 ve MS3’ü boş bırak. Açmadan önce kartının akım sınırını motorun anma akımına göre ayarla.",
            "Başlangıç anahtarını yakın yerleştir ve ilk denemeyi yüksüz yap; dönüş yönünü kontrol et.",
        ))
