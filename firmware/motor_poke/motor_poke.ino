// motor_poke — run the blower from the Serial Monitor, no trigger needed.
//
// Isolates the motor path (D2 -> 74AHCT125 gate 2 -> 100R -> MOSFET) from the
// trigger: if the blower runs here but not in motor_test, the fault is on the
// trigger side. Motor is off at boot and switches itself off after each run.
//
// Also reads VBATT from VSENSE (GPIO2, silk D0), same as vsense_probe, and
// reports the lowest reading during each run:
//   ~0 V             no cell at the board — no motor supply and no boost for U2
//   steady under run motor is drawing nothing: open motor lead, Q1, or U2 2Y
//   sags under run   motor is drawing current
//
// Commands (send one character, 115200 baud):
//   p  pulsed run for 3 s — 5 Hz, 50%, kick + run duty, same as clown_arm.ino
//   s  steady run for 2 s at the run duty
//   any other key  motor off now
//
// Board:  Seeed XIAO ESP32-C3
// Core:   ESP32 Arduino core 3.x  (ledcAttach)
// Tools -> USB CDC On Boot: Enabled, or the Serial Monitor stays blank.

constexpr uint8_t PIN_LED   = 10;  // silk D10, strip data — held low, strip unused
constexpr uint8_t PIN_TRIG  = 3;   // silk D1, reported only
constexpr uint8_t PIN_MOTOR = 4;   // silk D2, -> 74AHCT125 2A
constexpr uint8_t PIN_VBAT  = 2;   // silk D0, VSENSE, half of VBATT

constexpr uint8_t  MOTOR_RUN_DUTY  = 230;   // same as clown_arm.ino
constexpr uint8_t  MOTOR_KICK_DUTY = 255;
constexpr uint16_t MOTOR_KICK_MS   = 80;
constexpr uint16_t MOTOR_PULSE_PERIOD_MS = 200;
constexpr uint16_t MOTOR_PULSE_ON_MS     = 100;
constexpr uint32_t MOTOR_PWM_HZ    = 20000;
constexpr uint8_t  MOTOR_PWM_BITS  = 8;

constexpr uint16_t PULSED_RUN_MS = 3000;
constexpr uint16_t STEADY_RUN_MS = 2000;

enum class Mode { Off, Pulsed, Steady };
Mode     mode     = Mode::Off;
uint32_t runStart = 0;
uint32_t runMinMv = 0;

// Average 16 reads; the divider is high impedance and C3 smooths it.
static uint32_t vbattMv() {
  uint32_t sum = 0;
  for (int i = 0; i < 16; i++) sum += analogReadMilliVolts(PIN_VBAT);
  return sum / 16 * 2;   // undo the 100k/100k divider
}

static void setMotor(uint8_t duty) { ledcWrite(PIN_MOTOR, duty); }

static void stop(const char* why) {
  setMotor(0);
  if (mode != Mode::Off)
    Serial.printf("[%lu ms] lowest VBATT during run %lu mV\n",
                  (unsigned long)millis(), (unsigned long)runMinMv);
  mode = Mode::Off;
  Serial.printf("[%lu ms] motor OFF (%s)\n", (unsigned long)millis(), why);
}

void setup() {
  pinMode(PIN_MOTOR, OUTPUT);
  digitalWrite(PIN_MOTOR, LOW);
  pinMode(PIN_LED, OUTPUT);
  digitalWrite(PIN_LED, LOW);
  pinMode(PIN_TRIG, INPUT_PULLUP);

  Serial.begin(115200);
  Serial.setTxTimeoutMs(0);

  ledcAttach(PIN_MOTOR, MOTOR_PWM_HZ, MOTOR_PWM_BITS);
  setMotor(0);
  Serial.println("motor_poke ready — p = pulsed 3 s, s = steady 2 s, other = off");
}

void loop() {
  uint32_t now = millis();

  while (Serial.available()) {
    char c = Serial.read();
    if (c == '\r' || c == '\n') continue;
    if (c == 'p') {
      mode = Mode::Pulsed; runStart = now; runMinMv = UINT32_MAX;
      Serial.printf("[%lu ms] motor PULSED for %u ms\n", (unsigned long)now, PULSED_RUN_MS);
    } else if (c == 's') {
      mode = Mode::Steady; runStart = now; runMinMv = UINT32_MAX;
      setMotor(MOTOR_KICK_DUTY);
      Serial.printf("[%lu ms] motor STEADY for %u ms\n", (unsigned long)now, STEADY_RUN_MS);
    } else {
      stop("key");
    }
  }

  uint32_t held = now - runStart;
  if (mode == Mode::Pulsed) {
    if (held >= PULSED_RUN_MS) { stop("timeout"); }
    else {
      uint32_t phase = held % MOTOR_PULSE_PERIOD_MS;
      setMotor(phase >= MOTOR_PULSE_ON_MS ? 0
               : (phase < MOTOR_KICK_MS ? MOTOR_KICK_DUTY : MOTOR_RUN_DUTY));
    }
  } else if (mode == Mode::Steady) {
    if (held >= STEADY_RUN_MS) stop("timeout");
    else setMotor(held < MOTOR_KICK_MS ? MOTOR_KICK_DUTY : MOTOR_RUN_DUTY);
  }

  uint32_t mv = vbattMv();
  if (mode != Mode::Off && mv < runMinMv) runMinMv = mv;

  static uint32_t lastReport = 0;
  if (now - lastReport >= 1000) {
    Serial.printf("[%lu ms] mode %d, trig raw %d, VBATT %lu mV\n", (unsigned long)now,
                  (int)mode, digitalRead(PIN_TRIG) == LOW, (unsigned long)mv);
    lastReport = now;
  }
  delay(5);
}
