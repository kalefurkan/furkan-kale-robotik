# Raspberry Pi 4/5 proje müfredatı

Her proje Arduino kataloğundaki biçimi izler: hedef, malzeme listesi, fiziksel pin ve BCM numarası içeren bağlantı tablosu, MakersHub devre ekran görüntüsü, kurulum, Python kaynak kodu ve beklenen sonuç. GPIO kodları Raspberry Pi OS üzerinde çalıştırılır. MakersHub görselleri devre düzenini gösterir.

Bağlantı tablolarında fiziksel ve BCM numaraları ayrı yazılır. GPIO girişleri 3,3 V ile sınırlıdır. Analog sensörler için harici ADC, motorlar için uygun sürücü ve ayrı besleme kullanılır. Her görsel ilgili projenin devresinden alınır.

## 1. GPIO temelleri

1. İlk LED: çıkışı saniyede bir değiştir.
2. SOS işareti: kısa ve uzun darbeleri sıraya koy.
3. Trafik ışığı: üç çıkışla güvenli durum geçişleri kur.
4. Yaya geçidi: düğme talebini bir sonraki uygun faza al.
5. Düğmeyle LED: iç çekme direnciyle giriş oku.
6. Aç/kapa düğmesi: her basışta durumu değiştir.
7. Temas sıçraması: ham ve filtrelenmiş basışları karşılaştır.
8. Uzun basış menüsü: iki farklı basış süresini ayır.
9. İkili sayaç: dört LED ile bir sayının bitlerini göster.
10. RGB renk karıştırıcı: üç PWM kanalını ayrı ayarla.
11. Nefes alan LED: algısal parlaklık eğrisi uygula.
12. Tuşlu metronom: tempoyu çalışırken değiştir.
13. Sessiz çalışma sayacı: kalan zamanı LED desenine dönüştür.
14. LED zar: düğmeyle rastgele sayı üret ve yüzü göster.
15. Hızlı parmak oyunu: erken basışları tespit et.
16. İki kişilik yarış: ilk geçerli basışı seç.
17. Hafıza dizisi: her turda bir ışık ekle.
18. Tuşlu piyano: pasif buzzer ile nota çal.
19. Mors çözücü: tuş sürelerinden karakterleri ayır.
20. Acil durdurma panosu: çıkışları sıfırla ve elle yeniden başlat.

## 2. Sensörler ve ölçüm

21. Potansiyometre voltmetresi: MCP3008 ile 3,3 V aralığını ölç.
22. Işık ölçer: LDR gerilim bölücüsünü kalibre et.
23. Gece lambası: çift eşikle gereksiz aç/kapa hareketini önle.
24. NTC termometre: ADC değerini sıcaklığa çevir.
25. Basınç pedi: FSR sensöründen göreli kuvvet ölç.
26. Esneme ölçer: bükülme sensörüne iki noktalı kalibrasyon yap.
27. Nemli toprak göstergesi: kapasitif sensörün kuru ve ıslak sınırlarını kaydet.
28. Yağmur algılama: kısa sıçramaları filtrele.
29. Kapı açık kaldı: reed anahtarından açık kalma süresini çıkar.
30. Çekmece sayacı: mıknatıslı sensörle açılmaları say.
31. Eğik kutu uyarısı: eğim anahtarında kararlı durum bekle.
32. Hareket sayacı: PIR darbelerinden etkinlik pencereleri oluştur.
33. Mesafe ölçer: 3,3 V uyumlu ToF sensörünü I²C üzerinden oku.
34. Park yardımcısı: mesafeye göre uyarı aralığını değiştir.
35. Hava basıncı: BME280 ölçümlerini yerel basınca göre yorumla.
36. Çiy noktası: sıcaklık ve nemden yoğuşma olasılığı çıkar.
37. Tek kablolu termometre: DS18B20 ölçümlerini doğrula.
38. İki bölgeli sıcaklık: 1-Wire sensör kimliklerini eşle.
39. Dijital pusula: manyetometrede eksen ofsetlerini düzelt.
40. Hareket günlüğü: ivmeölçerden sarsıntı olaylarını ayır.

## 3. Ekranlar, arabirimler ve aktüatörler

41. Tek haneli sayaç: segment desenlerini çıkışlara eşle.
42. Dört haneli kronometre: ekran sürücüsüyle süreyi göster.
43. Kaydırılan yazı: SPI LED matriste sütunları kaydır.
44. OLED sensör panosu: sayfalar arasında düğmeyle gezin.
45. Mini histogram: son 16 ölçümü ekrana çiz.
46. Saatli görev: RTC ile yeniden başlatma sonrası zamanı koru.
47. Döner menü: enkoder yönünü ve basışını ayrı işle.
48. Tuş matrisi: satır ve sütun taramasıyla 16 tuşu oku.
49. Kumanda çözümleyici: kızılötesi tuş kodlarını eşle.
50. Renk sınıflandırıcı: renk sensörünü beyaz referansla normalize et.
51. Kart tanıma laboratuvarı: örnek NFC etiketlerini yerel listede sınıflandır.
52. Joystick çizici: iki ADC kanalından ekranda iz oluştur.
53. Servo konumlayıcı: güvenli darbe ve açı sınırlarını belirle.
54. Işık yönü bulucu: iki LDR farkıyla servo açısını düzelt.
55. Motor hız ayarı: PWM ve sürücü ile kalkış rampası uygula.
56. İleri/geri motor: yön değişiminden önce duraklat.
57. Adım motorlu gösterge: başlangıç anahtarıyla sıfır konumunu bul.
58. Bilye sayıcı: optik kapıdan geçen nesneleri say.
59. Devir göstergesi: Hall darbelerinden RPM hesapla.
60. İki konumlu mekanizma: sınır anahtarlarıyla hareketi kes.

## 4. Veri kaydı ve yerel arayüzler

61. CSV sıcaklık kaydı: zaman damgalı satırlar oluştur.
62. Günlük dosya döndürme: ölçümleri güne göre arşivle.
63. SQLite hava istasyonu: zaman aralığına göre sorgula.
64. Ölçüm hatası günlüğü: eksik ve aykırı değerleri işaretle.
65. Saatlik istatistik: örneklerden min, max ve medyan çıkar.
66. Ofis ışığı grafiği: ölçümlerin saatlik çizgisini üret.
67. Sensör karşılaştırma: iki sensör arasındaki sapmayı hesapla.
68. Yerel JSON API: son sensör okumasını yayınla.
69. Tarayıcıda ortam paneli: geçmiş ve canlı ölçümü göster.
70. Yerel web düğmesi: süre sınırıyla bir göstergeyi kontrol et.
71. MQTT ortam kaydı: yerel broker’a sensör değeri gönder.
72. MQTT bağlantı kesintisi: gönderilemeyen örnekleri sıraya al.
73. Açılışta otomatik kayıt: ölçüm servisini systemd ile başlat.
74. Ayar dosyalı alarm: eşiği koddan ayrı yönet.
75. Çevrimdışı olay özeti: saat dilimini koruyarak günlük rapor üret.
76. Simültane sensör okuma: iki örnekleme sıklığını birlikte zamanla.
77. Düğme olay defteri: fiziksel tuşları kategorilere eşle.
78. Karanlıkta kuş gözlem sayacı: ışık ve optik kapı olaylarını ilişkilendir.
79. Enerji kestirimi: güvenli düşük gerilimde yükün tüketimini topla.
80. Arşiv dışa aktarma: tarih aralığını düğme ve OLED ile seçip CSV yaz.

## 5. Bütünleşik projeler

81. Akıllı fide kabini: ışık süresi ve sıcaklık durumlarını yönet.
82. Sulama teşhis masası: sensör hatasında pompayı devre dışı bırak.
83. Mini hava istasyonu: üç ölçümü ekranda ve veritabanında eşle.
84. Pencere havalandırma önerisi: iç ve dış nem verilerini karşılaştır.
85. Bitki büyüme kamerası: kontrollü aydınlatmayla zaman atlamalı çekim yap.
86. Masaüstü belge kamerası: düğmeyle çek ve yerel klasöre kaydet.
87. Renk ayırma istasyonu: sensör kararıyla servoyu doğru bölmeye yönlendir.
88. Laboratuvar dolabı: etiket ve kapı sensöründen teslim olayını üret.
89. Kumandalı mini araç: yön komutu kesilirse sürücüyü durdur.
90. Çizgi izleyen araç: sensör dizisinden düzeltme üret.
91. Engel algılayan araç: mesafe düşerse durup yeni yön seç.
92. Tekerlekli odometre: iki tekerleğin darbelerinden konum kestir.
93. Hız kontrollü motor: ölçülen RPM ile hedefi karşılaştır.
94. Mini taşıma bandı: optik algılamayı zaman aşımıyla eşle.
95. İki eksenli kamera sehpası: joystick kontrollerini servo sınırlarına eşle.
96. Zamanlı yem dağıtım maketi: RTC ve konum geri bildirimiyle çalış.
97. İstasyonlu kaçış oyunu: bağımsız fiziksel ipuçlarını durum makinesinde birleştir.
98. Sesli mini gösteri: GPIO olaylarına yerel ses klipleri bağla.
99. Sınıf çevre gözlemevi: yerel ağdaki iki istasyonun verilerini karşılaştır.
100. Kendi ölçüm istasyonunu tasarla: sensör, ekran, kayıt ve alarmı birleştir.
