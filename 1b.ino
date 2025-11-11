#include "DHT.h"

#define DHTPIN 8
#define DHTTYPE DHT22

#define LED_HIJAU 5
#define LED_KUNING 10
#define LED_MERAH 12
#define RELAY_POMPA 7
#define BUZZER 9

DHT dht(DHTPIN, DHTTYPE);

void setup() {
  Serial.begin(9600);
  dht.begin();

  pinMode(LED_HIJAU, OUTPUT);
  pinMode(LED_KUNING, OUTPUT);
  pinMode(LED_MERAH, OUTPUT);
  pinMode(RELAY_POMPA, OUTPUT);
  pinMode(BUZZER, OUTPUT);

  Serial.println("Monitoring suhu dan kelembapan dimulai...");
}

void loop() {
  float suhu = dht.readTemperature();
  float lembab = dht.readHumidity();

  Serial.print("Suhu: ");
  Serial.print(suhu);
  Serial.print(" °C  |  Kelembapan: ");
  Serial.print(lembab);
  Serial.println(" %");

  // Reset semua LED dan buzzer
  digitalWrite(LED_HIJAU, LOW);
  digitalWrite(LED_KUNING, LOW);
  digitalWrite(LED_MERAH, LOW);
  digitalWrite(BUZZER, LOW);
  digitalWrite(RELAY_POMPA, LOW);

  // Logika suhu
  if (suhu < 30) {
    digitalWrite(LED_HIJAU, HIGH);
  } 
  else if (suhu >= 30 && suhu <= 35) {
    digitalWrite(LED_KUNING, HIGH);
  } 
  else if (suhu > 35) {
    digitalWrite(LED_MERAH, HIGH);
    digitalWrite(BUZZER, HIGH);
    digitalWrite(RELAY_POMPA, HIGH); // pompa menyala saat suhu tinggi
  }

  delay(2000);
}
