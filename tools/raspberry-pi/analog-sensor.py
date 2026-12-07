"""MCP3008 üzerinden analog sensör deneyleri."""

def add(output, led):
    common = "from gpiozero import MCP3008, LED\nfrom time import sleep\n"
    def project(n, slug, title, summary, kind, part, logic, result):
        output(n, slug, title, summary, led, common + logic, result, analog=(kind, part))

    project(21, "voltmetre", "Potansiyometre voltmetresi", "10 bit ADC değerini yaklaşık gerilime dönüştür.", "pot", "1 × 10 kΩ potansiyometre", """
with MCP3008(channel=0) as adc, LED(17) as lamp:
    while True:
        print(f'{adc.raw_value:4d}/1023 · {adc.value * 3.3:.2f} V')
        lamp.value = adc.value >= 0.5
        sleep(0.25)
""", "Potu çevirince değer yaklaşık 0–3,3 V arasında değişir. LED orta noktanın üzerinde yanar. Harici gerilim bağlama.")
    project(22, "isik-olcer", "Işık ölçer", "İki referans ölçümüyle bağıl ışık düzeyi hesapla.", "ldr", "1 × LDR", """
with MCP3008(channel=0) as adc, LED(17) as lamp:
    input('Sensörü kapat ve Enter tuşuna bas: ')
    dark = sum(adc.value for _ in range(16)) / 16
    input('Sensörü aydınlat ve Enter tuşuna bas: ')
    bright = sum(adc.value for _ in range(16)) / 16
    if bright - dark < 0.05:
        raise SystemExit('Referans ölçümleri birbirine çok yakın.')
    while True:
        relative = min(1, max(0, (adc.value - dark) / (bright - dark)))
        print(f'Bağıl ışık: {relative:.0%}')
        lamp.value = relative >= 0.5
        sleep(0.3)
""", "Aydınlık arttıkça bağıl ışık yüzdesi artar. Bu ölçüm lux cinsinden değildir.")
    project(23, "gece-lambasi", "Gece lambası", "Ayrı açma ve kapama eşikleriyle kararsızlığı azalt.", "ldr", "1 × LDR", """
with MCP3008(channel=0) as adc, LED(17) as lamp:
    while True:
        value = adc.value
        if value < 0.30:
            lamp.on()
        elif value > 0.45:
            lamp.off()
        sleep(0.05)
""", "Sensörü karartınca LED yanar. Kapatmak için daha güçlü ışık gerekir. Gerekirse eşikleri kendi ölçümlerine göre ayarla.")
    project(24, "ntc-termometre", "NTC termometre", "ADC seviyesinden termistör direncini ve sıcaklığını hesapla.", "thermistor", "1 × 10 kΩ NTC termistör (B3950)", """
from math import log

with MCP3008(channel=0) as adc, LED(17) as lamp:
    while True:
        fraction = adc.value
        if 0.001 < fraction < 0.999:
            resistance = 10000 * (1 / fraction - 1)
            celsius = 1 / (1 / 298.15 + log(resistance / 10000) / 3950) - 273.15
            print(f'{resistance:.0f} ohm · {celsius:.1f} °C')
            lamp.value = celsius > 30
        else:
            print('Ölçüm sınır dışında; kabloları kontrol et.')
            lamp.off()
        sleep(0.5)
""", "NTC’yi elinle hafifçe ısıttığında sıcaklık değeri yükselir. B sabiti farklıysa 3950 yerine üreticinin değerini kullan.")
    project(25, "basinc-pedi", "Basınç pedi", "FSR sinyalinden kararlı bir basış olayı çıkar.", "fsr", "1 × FSR basınç sensörü", """
with MCP3008(channel=0) as adc, LED(17) as lamp:
    smooth = 0.0
    pressed = False
    count = 0
    while True:
        smooth += 0.15 * (adc.value - smooth)
        if not pressed and smooth >= 0.45:
            pressed = True
            count += 1
            print('Basış:', count)
        elif pressed and smooth <= 0.25:
            pressed = False
        lamp.value = pressed
        sleep(0.02)
""", "Ped basılıyken LED yanar ve her yeni basışta sayaç artar. Eşikleri sensörüne göre ayarla.")
    project(26, "esneme-olcer", "Esneme ölçer", "Düz ve bükülü ölçümler arasındaki göreli konumu hesapla.", "flex", "1 × analog esneme sensörü", """
with MCP3008(channel=0) as adc, LED(17) as lamp:
    input('Sensör düzken Enter: ')
    straight = sum(adc.value for _ in range(16)) / 16
    input('Sensörü güvenli aralığında bük ve Enter: ')
    bent = sum(adc.value for _ in range(16)) / 16
    if abs(bent - straight) < 0.02:
        raise SystemExit('Kalibrasyon farkı yetersiz.')
    while True:
        percent = min(1, max(0, (adc.value - straight) / (bent - straight)))
        print(f'Bükülme: {percent:.0%}')
        lamp.value = percent > 0.75
        sleep(0.25)
""", "Kalibrasyon konumları yaklaşık %0 ve %100 gösterir. Sensörü üreticinin bükme sınırının dışına zorlama.")
    project(27, "toprak-nemi", "Nemli toprak göstergesi", "Kuru ve nemli toprak örneklerinden bir referans ölçeği oluştur.", "soil", "1 × 3,3 V uyumlu kapasitif analog toprak nem sensörü", """
with MCP3008(channel=0) as adc, LED(17) as lamp:
    def reference(prompt):
        input(prompt)
        values = []
        for _ in range(20):
            values.append(adc.value)
            sleep(0.04)
        return sum(values) / len(values)

    dry = reference('Prob kuru topraktayken Enter: ')
    wet = reference('Prob nemli topraktayken Enter: ')
    if abs(wet - dry) < 0.05:
        raise SystemExit('Referanslar birbirine çok yakın.')
    while True:
        moisture = min(1, max(0, (adc.value - dry) / (wet - dry)))
        lamp.value = moisture < 0.30
        print(f'Bağıl nem: {moisture:.0%}')
        sleep(1)
""", "LED kuru tarafta yanar. Sensörün elektronik bölümünü toprağa veya suya sokma.")
    project(28, "yagmur-algilama", "Yağmur algılama", "Bir yağmur plakasıyla kısa sıçramaları kalıcı ıslanmadan ayır.", "rainsensor", "1 × 3,3 V uyumlu, analog çıkışlı yağmur plakası modülü", """
from time import monotonic

with MCP3008(channel=0) as adc, LED(17) as lamp:
    input('Plaka kuru iken Enter: ')
    dry = sum(adc.value for _ in range(20)) / 20
    started = None
    while True:
        now = monotonic()
        if abs(adc.value - dry) >= 0.20:
            if started is None:
                started = now
        else:
            started = None
        lamp.value = started is not None and now - started >= 2
        sleep(0.05)
""", "Kuru plakada LED sönük kalır. Ölçüm kuru referanstan en az iki saniye uzaklaşırsa LED yanar.")
