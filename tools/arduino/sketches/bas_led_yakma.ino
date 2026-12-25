// LED yakma: D13'teki LED her saniye yanar ve söner
const int LED = 13;

void setup() {
  pinMode(LED, OUTPUT);
}

void loop() {
  digitalWrite(LED, HIGH);   // LED yansın
  delay(1000);               // 1 saniye bekle
  digitalWrite(LED, LOW);    // LED sönsün
  delay(1000);
}
