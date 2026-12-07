"""GPIO zamanlama ve oyun projeleri."""

def add(output, one_led):
    output(12, "tuslu-metronom", "Tuşlu metronom", "İki tuşla tempoyu değiştir ve LED'den vuruşu takip et.", one_led, """from gpiozero import Button, LED
from time import monotonic, sleep

with Button(23, bounce_time=0.03) as faster, Button(25, bounce_time=0.03) as slower, LED(17) as beat:
    bpm = 80
    due = monotonic()
    while True:
        now = monotonic()
        if now >= due:
            bpm = min(200, max(30, bpm + 5 * (faster.is_pressed - slower.is_pressed)))
            print(bpm, 'BPM')
            due = now + 60 / bpm
        beat.value = now < due - 60 / bpm + 0.08
        sleep(0.005)
""", "İlk tuşu tutunca tempo hızlanır, ikinciyi tutunca yavaşlar.", button=True, second=True)
    output(13, "sessiz-sayac", "Sessiz çalışma sayacı", "Kalan süreyi ışık ritmiyle takip et.", one_led, """from gpiozero import Button, LED
from time import monotonic, sleep

with Button(23, bounce_time=0.03) as start, LED(17) as lamp:
    while True:
        start.wait_for_press()
        end = monotonic() + 60
        while (left := end - monotonic()) > 0:
            period = 2 if left > 15 else 0.4
            lamp.value = int(left / period) % 2
            sleep(0.02)
        lamp.on()
        start.wait_for_release()
        start.wait_for_press()
        lamp.off()
        start.wait_for_release()
""", "Bir dakika boyunca LED yanıp söner. Son 15 saniyede hızlanır. Süre bitince sabit yanar.", button=True)
    output(14, "led-zar", "LED zar", "Bir düğme basışını rastgele zar değerine dönüştür.", one_led, """from random import randint
from gpiozero import Button, LED
from time import sleep

with Button(23, bounce_time=0.04) as roll, LED(17) as lamp:
    while True:
        roll.wait_for_press()
        value = randint(1, 6)
        print('Zar:', value)
        for _ in range(value):
            lamp.on()
            sleep(0.2)
            lamp.off()
            sleep(0.2)
        roll.wait_for_release()
""", "LED zarın değerine eşit sayıda yanıp söner.", button=True)
    output(15, "hizli-parmak", "Hızlı parmak oyunu", "Erken basışı ayır ve tepki süresini ölç.", one_led, """from gpiozero import Button, LED
from random import uniform
from time import monotonic

with Button(23, bounce_time=0.02) as key, LED(17) as lamp:
    while True:
        key.wait_for_release()
        key.wait_for_press()
        key.wait_for_release()
        if key.wait_for_press(timeout=uniform(1.5, 4)):
            print('Erken basış')
            continue
        lamp.on()
        start = monotonic()
        key.wait_for_press()
        lamp.off()
        print(round((monotonic() - start) * 1000), 'ms')
""", "İlk basış turu başlatır. İkinci basışı LED yandıktan sonra yap.", button=True)
    output(16, "iki-kisilik-yaris", "İki kişilik yarış", "İki giriş arasından ilk geçerli basışı zaman damgasıyla seç.", one_led, """from gpiozero import Button, LED
from queue import Empty, Queue
from random import uniform
from time import monotonic, sleep

events = Queue()
with Button(23, bounce_time=0.03) as a, Button(25, bounce_time=0.03) as b, LED(17) as lamp:
    a.when_pressed = lambda: events.put((monotonic(), 'A'))
    b.when_pressed = lambda: events.put((monotonic(), 'B'))
    while True:
        input('İki oyuncu hazırsa Enter: ')
        while not events.empty():
            events.get_nowait()
        sleep(uniform(1, 3))
        lamp.on()
        start = monotonic()
        try:
            when, player = events.get(timeout=5)
            print('Kazanan:' if when >= start else 'Erken bastı:', player)
        except Empty:
            print('Süre doldu')
        finally:
            lamp.off()
""", "LED yandıktan sonra ilk basan oyuncu kazanır. Erken basış terminalde belirtilir.", button=True, second=True)
    output(19, "mors-cozucu", "Mors çözücü", "Buton basış süresinden nokta ve çizgiyi ayır.", one_led, """from gpiozero import Button, LED
from time import monotonic

letters = {'.-': 'A', '-...': 'B', '...': 'S', '---': 'O', '.': 'E', '-': 'T'}
with Button(23, bounce_time=0.02) as key, LED(17) as lamp:
    sequence = ''
    while True:
        if key.wait_for_press(timeout=0.9):
            start = monotonic()
            lamp.on()
            key.wait_for_release()
            lamp.off()
            sequence += '-' if monotonic() - start >= 0.3 else '.'
        elif sequence:
            print(sequence, letters.get(sequence, '?'), flush=True)
            sequence = ''
""", "0,3 saniyeden kısa basış nokta, uzun basış çizgidir. Harfi görmek için en az 0,9 saniye bekle.", button=True)
    output(20, "durdurma-panosu", "Durdurma panosu maketi", "Bir tuşla çıkışı kapat, diğer tuşla elle yeniden başlat.", one_led, """from gpiozero import Button, LED
from time import sleep

with Button(23, bounce_time=0.02) as stop, Button(25, bounce_time=0.02) as restart, LED(17) as lamp:
    running = False
    previous = False
    while True:
        pressed = restart.is_pressed
        if stop.is_pressed:
            running = False
        elif pressed and not previous:
            running = True
        lamp.value = running
        previous = pressed
        sleep(0.01)
""", "Durdurma tuşu LED’i söndürür. Yeniden başlatmak için diğer tuşa yeniden bas. Bu bir LED eğitim maketidir.", button=True, second=True)
    output(17, "hafiza-dizisi", "Hafıza dizisi", "Her turda uzayan kısa ve uzun ışık dizisini iki tuşla tekrarla.", one_led, """from gpiozero import Button, LED
from queue import Empty, Queue
from random import choice
from time import sleep

inputs = Queue()
with Button(23, bounce_time=0.05) as short, Button(25, bounce_time=0.05) as long, LED(17) as lamp:
    short.when_pressed = lambda: inputs.put(0)
    long.when_pressed = lambda: inputs.put(1)
    pattern = []
    while True:
        pattern.append(choice((0, 1)))
        sleep(1)
        for symbol in pattern:
            lamp.on()
            sleep(0.6 if symbol else 0.2)
            lamp.off()
            sleep(0.35)
        while not inputs.empty():
            inputs.get_nowait()
        try:
            answer = [inputs.get(timeout=5) for _ in pattern]
        except Empty:
            answer = []
        if answer != pattern:
            print('Tur bitti. Skor:', len(pattern) - 1)
            pattern.clear()
        else:
            print('Doğru. Yeni tur:', len(pattern) + 1)
""", "Kısa ışık için birinci, uzun ışık için ikinci tuşa bas. Doğru yanıt diziyi uzatır.", button=True, second=True)
    output(18, "tuslu-piyano", "Tuşlu piyano", "Pasif piezo üzerinde iki nota çal.", one_led, """from gpiozero import Button, LED, TonalBuzzer
from time import sleep

with Button(23, bounce_time=0.03) as a, Button(25, bounce_time=0.03) as b, LED(17) as lamp, TonalBuzzer(12) as piezo:
    previous = None
    while True:
        note = 'C4' if a.is_pressed else 'E4' if b.is_pressed else None
        if note != previous:
            if note is None:
                piezo.stop()
            else:
                piezo.play(note)
            lamp.value = note is not None
            previous = note
        sleep(0.01)
""", "İlk tuş Do, ikinci tuş Mi çalar. Tuş bırakıldığında ses kesilir. Aktif buzzer yerine pasif piezo kullan.", button=True, second=True, piezo=True)
