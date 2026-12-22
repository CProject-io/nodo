/*
  C-Project - Experimento 1 del validador de generacion
  Trazador de curva I-V por carga capacitiva: ESP32 + INA226 (R100) + rele.

  Conexion (ver DISENO.md, seccion 5):
    INA226  SDA -> GPIO21, SCL -> GPIO22, VCC -> 3V3, GND -> GND
    Rele    IN  -> GPIO26
  No usa librerias externas.

  Comandos por puerto serie (460800 baudios):
    i  lectura en vivo, para comparar con el multimetro
    b  un barrido
    a  barridos automaticos cada 10 s (otra vez "a" para detener)
    s  detener

  Formato de salida de un barrido:
    B,<id>,<ms>,<voc_mV>,<offset_uA>
    P,<t_us>,<bus_crudo>,<shunt_crudo>      (una linea por punto)
    F,<id>,<puntos>,<motivo>
  bus_crudo * 1,25 mV = voltaje; shunt_crudo * 25 uA = corriente (con 0,1 ohm)
*/
#include <Arduino.h>
#include <Wire.h>

// ---------- Configuracion ----------
const int PIN_SDA = 21;
const int PIN_SCL = 22;
const int PIN_RELE = 26;
// Muchos modulos se activan con nivel BAJO. Si el rele hace clic al reves, cambiar a HIGH.
const int RELE_ACTIVO = LOW;
const uint8_t INA_DIR = 0x40;

const uint32_t DESCARGA_MS = 3000;      // 6 constantes de tiempo de 100 ohm y 4700 uF
const uint32_t INTERVALO_MS = 10000;
const uint32_t BARRIDO_MAX_US = 3000000;
const uint32_t ESPERA_CONTACTO_US = 200000;
const uint16_t VOC_MIN = 4000;          // 5 V en unidades de 1,25 mV
const uint16_t VOC_MAX = 24000;         // 30 V: margen bajo el limite de 36 V del INA226
const int16_t I_MINIMA = 800;           // 20 mA en unidades de 25 uA
const int16_t SHUNT_LLENO = 32767;      // el INA226 llego a su maximo de 0,82 A

// ---------- INA226 ----------
const uint8_t REG_CONFIG = 0x00, REG_SHUNT = 0x01, REG_BUS = 0x02;
const uint8_t REG_MASCARA = 0x06, REG_FABRICANTE = 0xFE;
const uint16_t CONFIG_RAPIDA = 0x4007;  // sin promedio, 140 us por canal, continuo
const uint16_t CONVERSION_LISTA = 0x0008;

struct Punto {
  uint32_t t;
  uint16_t v;
  int16_t i;
};

const int MAX_PUNTOS = 4096;
static Punto puntos[MAX_PUNTOS];

static bool automatico = false;
static uint32_t ultimoBarrido = 0;
static uint32_t releAbiertoDesde = 0;
static uint32_t numero = 0;

bool escribir(uint8_t reg, uint16_t valor) {
  Wire.beginTransmission(INA_DIR);
  Wire.write(reg);
  Wire.write((uint8_t)(valor >> 8));
  Wire.write((uint8_t)(valor & 0xFF));
  return Wire.endTransmission() == 0;
}

bool leer(uint8_t reg, uint16_t &valor) {
  Wire.beginTransmission(INA_DIR);
  Wire.write(reg);
  if (Wire.endTransmission(false) != 0) return false;
  if (Wire.requestFrom((uint8_t)INA_DIR, (uint8_t)2) != 2) return false;
  uint16_t alto = Wire.read();
  uint16_t bajo = Wire.read();
  valor = (alto << 8) | bajo;
  return true;
}

// Espera una conversion nueva y lee voltaje y corriente.
bool medir(uint16_t &v, int16_t &i) {
  uint32_t inicio = micros();
  uint16_t estado = 0;
  do {
    if (!leer(REG_MASCARA, estado)) return false;
    if (micros() - inicio > 5000) return false;
  } while (!(estado & CONVERSION_LISTA));
  uint16_t crudo;
  if (!leer(REG_SHUNT, crudo) || !leer(REG_BUS, v)) return false;
  i = (int16_t)crudo;
  return true;
}

bool medirPromedio(int n, uint16_t &v, int16_t &i) {
  int32_t sv = 0, si = 0;
  for (int k = 0; k < n; k++) {
    uint16_t a;
    int16_t b;
    if (!medir(a, b)) return false;
    sv += a;
    si += b;
  }
  v = sv / n;
  i = si / n;
  return true;
}

void rele(bool cargar) {
  digitalWrite(PIN_RELE, cargar ? RELE_ACTIVO : !RELE_ACTIVO);
  if (!cargar) releAbiertoDesde = millis();
}

bool iniciarSensor() {
  uint16_t id = 0;
  if (!leer(REG_FABRICANTE, id) || id != 0x5449) {
    Serial.println("E,sensor,No responde el INA226. Revisar SDA, SCL, 3V3 y GND");
    return false;
  }
  return escribir(REG_CONFIG, CONFIG_RAPIDA);
}

void lecturaEnVivo() {
  uint16_t v;
  int16_t i;
  if (!iniciarSensor()) return;
  if (!medirPromedio(64, v, i)) {
    Serial.println("E,lectura,Fallo la lectura del INA226");
    return;
  }
  Serial.printf("I,%.3f V,%.4f A\n", v * 0.00125, i * 0.000025);
}

void barrido() {
  if (!iniciarSensor()) return;
  while (millis() - releAbiertoDesde < DESCARGA_MS) delay(10);

  // Con el rele en reposo el panel esta abierto: Voc y cero de corriente.
  uint16_t voc;
  int16_t cero;
  if (!medirPromedio(32, voc, cero)) {
    Serial.println("E,lectura,Fallo la lectura del INA226");
    return;
  }
  if (voc < VOC_MIN) {
    Serial.printf("E,voc_bajo,%.2f V: sin panel o con muy poca luz\n", voc * 0.00125);
    return;
  }
  if (voc > VOC_MAX) {
    Serial.printf("E,voc_alto,%.2f V: DESCONECTAR, supera los 30 V\n", voc * 0.00125);
    return;
  }

  int n = 0;
  uint32_t paso = 1, cuenta = 0;
  int16_t maximo = 0;
  int bajos = 0;
  bool conduce = false, saturado = false;
  const char *motivo = "tiempo";

  rele(true);
  uint32_t inicio = micros();
  while (true) {
    uint32_t t = micros() - inicio;
    if (t > BARRIDO_MAX_US) break;
    uint16_t v;
    int16_t i;
    if (!medir(v, i)) {
      motivo = "error_lectura";
      break;
    }
    int16_t neta = i - cero;
    if (!conduce) {
      if (neta >= I_MINIMA) {
        conduce = true;
      } else {
        if (t > ESPERA_CONTACTO_US) {
          motivo = "sin_corriente";
          break;
        }
        continue;
      }
    }
    if (i == SHUNT_LLENO && t > 50000) saturado = true;
    if (t > 20000 && neta > maximo) maximo = neta;  // ignora el golpe inicial

    if (cuenta++ % paso == 0) {
      if (n == MAX_PUNTOS) {  // lleno: conserva uno de cada dos y sigue mas espaciado
        for (int k = 0; k < MAX_PUNTOS / 2; k++) puntos[k] = puntos[2 * k];
        n = MAX_PUNTOS / 2;
        paso *= 2;
      }
      puntos[n++] = {t, v, neta};
    }
    // Termina cuando la corriente cae al 2 % del maximo en 5 lecturas seguidas.
    if (t > 20000 && (int32_t)neta * 50 < maximo) {
      if (++bajos >= 5) {
        motivo = "completo";
        break;
      }
    } else {
      bajos = 0;
    }
  }
  rele(false);
  if (saturado) motivo = "corriente_excedida";

  numero++;
  Serial.printf("B,%lu,%lu,%lu,%ld\n", (unsigned long)numero, (unsigned long)millis(),
                (unsigned long)(voc * 5UL / 4), (long)cero * 25);
  for (int k = 0; k < n; k++) {
    Serial.printf("P,%lu,%u,%d\n", (unsigned long)puntos[k].t, puntos[k].v, puntos[k].i);
  }
  Serial.printf("F,%lu,%d,%s\n", (unsigned long)numero, n, motivo);
}

void setup() {
  // Fijar el nivel antes de activar la salida evita un clic al encender.
  digitalWrite(PIN_RELE, !RELE_ACTIVO);
  pinMode(PIN_RELE, OUTPUT);
  rele(false);
  Serial.begin(460800);
  delay(300);
  Wire.begin(PIN_SDA, PIN_SCL);
  Wire.setClock(400000);
  Serial.println("# Trazador I-V de C-Project. Comandos: i, b, a, s");
  iniciarSensor();
}

void loop() {
  if (Serial.available()) {
    int c = Serial.read();
    if (c == 'i') lecturaEnVivo();
    if (c == 'b') barrido();
    if (c == 's') automatico = false;
    if (c == 'a') {
      automatico = !automatico;
      ultimoBarrido = millis() - INTERVALO_MS;
    }
    if (c == 'a' || c == 's') Serial.println(automatico ? "# Automatico: si" : "# Automatico: no");
  }
  if (automatico && millis() - ultimoBarrido >= INTERVALO_MS) {
    ultimoBarrido = millis();
    barrido();
  }
  delay(5);
}
