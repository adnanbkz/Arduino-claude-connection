// Aprobar peticiones de permiso de Claude Code con botones físicos.
//
// Protocolo por USB (115200 baudios, una orden por línea):
//   Mac -> Arduino   R<herramienta>|<detalle>   nueva petición
//                    C                          cancelar (nadie pulsó a tiempo)
//   Arduino -> Mac   READY                      arrancada y esperando
//                    A                          botón A: aceptar
// Sin botón de rechazo: si nadie pulsa, el Mac manda C y Claude Code
// muestra su aviso normal, donde se puede rechazar.
//
// Cableado: LCD en modo 4 bits (RS 12, E 11, D4-D7 5,4,3,2),
// botón A entre el pin 7 y GND.
#include <LiquidCrystal.h>

LiquidCrystal lcd(12, 11, 5, 4, 3, 2);
const int BOTON_A = 7;

// Bichito de 10x8 puntos repartido en dos caracteres personalizados.
byte izqAbierto[8] = {B00111, B00101, B11111, B00111, B00111, B00101, B00101, B00000};
byte derAbierto[8] = {B11100, B10100, B11111, B11100, B11100, B10100, B10100, B00000};
byte izqCerrado[8] = {B00111, B00111, B11111, B00111, B00111, B00101, B00101, B00000};
byte derCerrado[8] = {B11100, B11100, B11111, B11100, B11100, B10100, B10100, B00000};

enum Modo { REPOSO, PETICION, RESULTADO };
Modo modo = REPOSO;

String linea = "";            // lo que va llegando por USB
String herramienta = "";
String detalle = "";
int desplazamiento = 0;       // para que el detalle largo se deslice
unsigned long ultimoPaso = 0;
unsigned long inicioModo = 0;
bool esperandoSoltar = false; // no aceptar una pulsación que ya estaba hecha antes

void ojos(bool abiertos) {
  lcd.createChar(0, abiertos ? izqAbierto : izqCerrado);
  lcd.createChar(1, abiertos ? derAbierto : derCerrado);
}

void pantallaReposo() {
  modo = REPOSO;
  lcd.clear();
  ojos(true);
  lcd.setCursor(0, 0);
  lcd.write(byte(0));
  lcd.write(byte(1));
  lcd.setCursor(3, 0);
  lcd.print("CLAUDE CODE");
  lcd.setCursor(3, 1);
  lcd.print("> esperando");
  inicioModo = millis();
}

void escribirFila(int fila, const String &texto) {
  lcd.setCursor(0, fila);
  String t = texto.substring(0, 16);
  while (t.length() < 16) t += ' ';
  lcd.print(t);
}

void pintarPeticion() {
  // La fila de arriba alterna entre la herramienta y qué botón hace qué.
  bool mostrarBotones = ((millis() - inicioModo) / 2000) % 2 == 1;
  escribirFila(0, mostrarBotones ? "A = aceptar" : "? " + herramienta);
  if (detalle.length() <= 16) {
    escribirFila(1, detalle);
  } else {
    String bucle = detalle + "   ";
    String ventana = "";
    for (int i = 0; i < 16; i++) ventana += bucle[(desplazamiento + i) % bucle.length()];
    escribirFila(1, ventana);
  }
}

void nuevaPeticion(const String &cuerpo) {
  int barra = cuerpo.indexOf('|');
  herramienta = barra >= 0 ? cuerpo.substring(0, barra) : cuerpo;
  detalle = barra >= 0 ? cuerpo.substring(barra + 1) : "";
  desplazamiento = 0;
  modo = PETICION;
  inicioModo = millis();
  esperandoSoltar = digitalRead(BOTON_A) == LOW;
  lcd.clear();
  pintarPeticion();
}

void mostrarResultado(const char *texto) {
  modo = RESULTADO;
  inicioModo = millis();
  lcd.clear();
  escribirFila(0, texto);
  escribirFila(1, herramienta);
}

void leerUsb() {
  while (Serial.available()) {
    char c = Serial.read();
    if (c == '\r') continue;
    if (c != '\n') {
      if (linea.length() < 120) linea += c;
      continue;
    }
    if (linea.startsWith("R")) {
      nuevaPeticion(linea.substring(1));
    } else if (linea == "C" && modo == PETICION) {
      mostrarResultado("Sin respuesta");
    }
    linea = "";
  }
}

void setup() {
  pinMode(BOTON_A, INPUT_PULLUP);
  Serial.begin(115200);
  lcd.begin(16, 2);
  pantallaReposo();
  Serial.println("READY");
}

void loop() {
  leerUsb();
  unsigned long ahora = millis();

  if (modo == PETICION) {
    bool a = digitalRead(BOTON_A) == LOW;
    if (esperandoSoltar) {
      if (!a) esperandoSoltar = false;
    } else if (a) {
      Serial.println("A");
      mostrarResultado("Aceptado");
    }
    if (modo == PETICION && ahora - ultimoPaso > 350) {
      ultimoPaso = ahora;
      desplazamiento++;
      pintarPeticion();
    }
  } else if (modo == RESULTADO) {
    if (ahora - inicioModo > 1500) pantallaReposo();
  } else {
    // Reposo: el bichito parpadea cada 3 segundos.
    unsigned long t = (ahora - inicioModo) % 3000;
    static bool cerrado = false;
    bool tocaCerrar = t > 2850;
    if (tocaCerrar != cerrado) {
      cerrado = tocaCerrar;
      ojos(!cerrado);
    }
  }
}
