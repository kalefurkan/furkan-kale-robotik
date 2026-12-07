"""Mıknatıs, eğim ve hareket algılama projeleri."""

def add(output, leds):
    reed = ("switch", "1 × normalde açık reed anahtarı ve mıknatıs (görselde anahtar simgesi)")
    output(29, "kapi-acik", "Kapı açık kaldı", "Kapının açık kalma süresini ölç ve gecikmeli uyarı ver.", leds, """from time import monotonic, sleep
from gpiozero import Button, LED

with Button(23, pull_up=True, bounce_time=0.05) as closed, LED(17) as alarm:
    started = None
    while True:
        now = monotonic()
        if closed.is_pressed:
            if started is not None:
                print(f'Kapı {now - started:.1f} saniye açık kaldı.')
            started = None
        elif started is None:
            started = now
        alarm.value = started is not None and now - started >= 10
        sleep(0.05)
""", "Kapı kapalıyken mıknatıs reed anahtarını kapatmalı. Kapı 10 saniye açık kalınca LED yanar.", sensor=reed)
    output(30, "cekmece-sayaci", "Çekmece sayacı", "Reed anahtarının açılma kenarını say.", leds, """from time import sleep
from gpiozero import Button, LED

with Button(23, pull_up=True, bounce_time=0.08) as closed, LED(17) as lamp:
    count = 0
    while True:
        closed.wait_for_press()
        closed.wait_for_release()
        count += 1
        print('Açılma sayısı:', count)
        lamp.on()
        sleep(0.15)
        lamp.off()
""", "Mıknatısı çekmece kapalıyken anahtarı kapatacak biçimde yerleştir. Her açılmada terminal sayacı artar.", sensor=reed)
    output(31, "egik-kutu", "Eğik kutu uyarısı", "Eğim anahtarında kısa darbeleri kararlılık filtresiyle ele.", leds, """from time import monotonic, sleep
from gpiozero import Button, LED

with Button(23, pull_up=True) as tilt, LED(17) as lamp:
    candidate = tilt.is_pressed
    since = monotonic()
    while True:
        sample = tilt.is_pressed
        now = monotonic()
        if sample != candidate:
            candidate = sample
            since = now
        if now - since >= 0.35:
            lamp.value = candidate
        sleep(0.02)
""", "Anahtarı eğik durumda kapanacak şekilde yerleştir. Bu durum 350 ms sürerse LED yanar.", sensor=("tilt", "1 × mekanik bilyeli eğim anahtarı"))
    output(32, "hareket-sayaci", "Hareket sayacı", "Birbirine yakın PIR tetiklemelerini tek etkinlik olarak grupla.", leds, """from time import monotonic, sleep
from gpiozero import MotionSensor, LED

with MotionSensor(23) as pir, LED(17) as lamp:
    print('Sensörün dengelenmesi bekleniyor.')
    sleep(60)
    active_until = 0
    sessions = 0
    while True:
        now = monotonic()
        if pir.motion_detected:
            if now >= active_until:
                sessions += 1
                print('Etkinlik:', sessions)
            active_until = now + 15
        lamp.value = now < active_until
        sleep(0.1)
""", "5 V beslemeli ve 3,3 V OUT sinyali veren HC-SR501 kullan. Son hareketten sonraki 15 saniye aynı etkinliğe dahil edilir.", sensor=("pir", "1 × HC-SR501 PIR modülü (3,3 V OUT)"))
