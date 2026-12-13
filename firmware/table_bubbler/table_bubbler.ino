// table_bubbler — the pod board as a tabletop bubble machine, fired over WiFi.
//
// Same board, same pins and the same blower drive as clown_arm, but the
// trigger is a network message: something on the network (a Mac for now, the
// photo-booth Pi later) asks for a run of N milliseconds and the XIAO does
// the rest. The palm microswitch still works as a manual fire button.
//
// clown_arm is untouched — the costume firmware stays byte-identical on both
// arms. This is a separate sketch for the table build.
//
// HTTP, port 80, host bubbler.local (mDNS):
//   GET /              tiny page with Fire / Stop buttons, for a phone
//   GET /fire?ms=N     run the blower for N ms (default 3000, capped at
//                      MAX_RUN_MS). The run ends on its own: if WiFi drops
//                      mid-run, the blower still stops on time
//   GET /stop          blower off now
//   GET /led?fx=F&c=RRGGBB,...   the strip's effect, until the next /led or a
//                      reboot (the photo booth sends its lights' look):
//                        auto   the built-in embers / fire (the default)
//                        pulse  each colour in turn, bright then dim, beat=ms each
//                        blink  c's first colour on / off, rate=ms per on+off
//                        siren  blocks of the first two colours swapping fast
//                        solid  c's first colour
//                        flash  a siren in c for ms=N, then back to the effect
//                               it interrupted (the shutter)
//   GET /status        JSON: battery, firing, latches, rssi, uptime, fx
//
// Network: joins the WiFi in secrets.h. No secrets.h, or it can't join within
// STA_TIMEOUT_MS, and it starts its own network instead (AP_SSID, see below)
// at 192.168.4.1, so it is always reachable.
//
// Reflash over the network with ArduinoOTA once the first USB flash is done.
//
// Board:  Seeed XIAO ESP32-C3, external antenna fitted (no antenna = no range)
// Core:   ESP32 Arduino core 3.x
// Lib:    FastLED
// Tools -> USB CDC On Boot: Enabled, for the Serial Monitor.

#include <WiFi.h>
#include <WebServer.h>
#include <ESPmDNS.h>
#include <ArduinoOTA.h>
#include <FastLED.h>

// WiFi credentials live in secrets.h (gitignored). Copy secrets.h.example.
#if __has_include("secrets.h")
#include "secrets.h"
#endif
#ifndef WIFI_SSID
#define WIFI_SSID ""
#endif
#ifndef WIFI_PASS
#define WIFI_PASS ""
#endif
#ifndef AP_PASS
#define AP_PASS "bubblesbubbles"   // fallback network password, 8+ chars
#endif
#ifndef OTA_PASS
#define OTA_PASS ""                // empty = no password on network reflash
#endif

// ---------------------------------------------------------------------------
// Tunables
// ---------------------------------------------------------------------------

constexpr char     HOSTNAME[]       = "bubbler";        // -> bubbler.local
constexpr char     AP_SSID[]        = "bubbler-setup";
constexpr uint32_t STA_TIMEOUT_MS   = 15000;

// Runs. Every run ends by itself; MAX_RUN_MS caps one continuous run however
// it was started, so a stuck Pi script or a jammed switch can't empty the
// bottle onto the table. 30 s, was 10: the booth keeps one run going from the
// countdown to the last photo, and through a print, re-sending a short /fire
// every second; 10 s cut those mid-session (2026-12-11).
constexpr uint32_t DEFAULT_RUN_MS   = 3000;
constexpr uint32_t MAX_RUN_MS       = 30000;

// Motor — identical to clown_arm. Pulsed at 5 Hz, 50%, each burst kickstarted.
constexpr uint8_t  MOTOR_RUN_DUTY  = 230;
constexpr uint8_t  MOTOR_KICK_DUTY = 255;
constexpr uint16_t MOTOR_KICK_MS   = 80;
constexpr uint16_t MOTOR_PULSE_PERIOD_MS = 200;
constexpr uint16_t MOTOR_PULSE_ON_MS     = 100;
constexpr uint32_t MOTOR_PWM_HZ    = 20000;
constexpr uint8_t  MOTOR_PWM_BITS  = 8;

// Strip, optional. One straight run, pixel 0 at the box, the last pixel at the
// nozzle. With nothing on J2 the data line just goes nowhere — harmless.
// Inferno look: embers at idle, a white-hot comet cooling to deep red as it
// travels to the nozzle, an orange flare on release.
// Length unknown (cut from the 300-LED roll), so drive the whole roll: data for
// pixels past the end of a shorter piece just goes nowhere. Trim to the real
// count once known so the comet lands on the last pixel.
constexpr int      NUM_LEDS        = 300;
// Strip current cap. 300 px at full white is ~18 A; the MT3608 on one cell
// manages ~1 A at 5 V, less with the blower running. FastLED dims to fit.
constexpr uint32_t STRIP_LIMIT_MA  = 800;
constexpr uint8_t  MAX_BRIGHTNESS  = 180;
constexpr uint8_t  IDLE_BRIGHTNESS = 40;
constexpr uint16_t COMET_TRAVEL_MS = 250;   // match the blower's spin-up
constexpr uint16_t COMET_REPEAT_MS = 320;
constexpr uint16_t RELEASE_FADE_MS = 400;
constexpr uint8_t  COMET_FADE      = 64;
constexpr uint8_t  THEME_HUE       = 12;    // orange-red, for the release flare
constexpr uint8_t  FRAME_MS        = 16;

// Battery — identical thresholds and latch behaviour to clown_arm.
constexpr uint16_t VBAT_WARN_MV        = 3400;
constexpr uint16_t VBAT_WARN_CLEAR_MV  = 3550;
constexpr uint16_t VBAT_SAMPLE_MS      = 2000;
constexpr uint16_t VBAT_CUTOFF_MV      = 3000;
constexpr uint16_t VBAT_RECOVER_MV     = 3600;
constexpr uint8_t  VBAT_CUTOFF_CONFIRM = 3;
constexpr uint16_t VBAT_ABSENT_MV      = 2500;

// Pins — same board as clown_arm. Avoid GPIO8/GPIO9, boot straps.
constexpr uint8_t PIN_LED   = 10;  // silk D10, via 74AHCT125
constexpr uint8_t PIN_TRIG  = 3;   // silk D1,  microswitch to GND
constexpr uint8_t PIN_MOTOR = 4;   // silk D2,  MOSFET gate via 74AHCT125
constexpr uint8_t PIN_VBAT  = 2;   // silk D0,  VSENSE, half of VBATT

constexpr uint16_t DEBOUNCE_MS = 25;

// ---------------------------------------------------------------------------

CRGB leds[NUM_LEDS];
WebServer server(80);

enum State : uint8_t { IDLE, FIRING, RELEASING, LOCKOUT };
State state = IDLE;

uint32_t fireStart    = 0;
uint32_t cometStart   = 0;
uint32_t releaseStart = 0;

// Network run request. remoteMs counts from remoteStart.
bool     remoteActive = false;
uint32_t remoteStart  = 0;
uint32_t remoteMs     = 0;

// The strip's effect, set over the network (/led). FX_AUTO is the built-in look.
enum Fx : uint8_t { FX_AUTO, FX_PULSE, FX_BLINK, FX_SIREN, FX_SOLID };
constexpr uint8_t FX_MAX_COLOURS = 4;
Fx       fx         = FX_AUTO;
CRGB     fxC[FX_MAX_COLOURS] = {CRGB::Red, CRGB::Black, CRGB::Black, CRGB::Black};
uint8_t  fxN        = 1;
uint16_t fxPeriod   = 800;     // pulse: ms per colour; blink: ms per on+off
uint32_t fxStart    = 0;
// A shutter flash: a siren in its own colours over whatever fx is, until flashEnd.
bool     flashOn    = false;
CRGB     flashC[2]  = {CRGB::White, CRGB::Green};
uint32_t flashEnd   = 0;

bool     trigStable   = false;
bool     trigLastRaw  = false;
uint32_t trigChangeAt = 0;
bool     trigSpent    = false;   // held past MAX_RUN_MS: release before refiring

uint32_t vbatLastRead = 0;
uint16_t vbatMv       = 4200;
bool     vbatLow      = false;
bool     vbatDead     = false;
uint8_t  vbatLowCount = 0;

bool     apMode       = false;
bool     netUp        = false;   // OTA + mDNS started
uint32_t staStart     = 0;
bool     otaActive    = false;

// ---------------------------------------------------------------------------
// Inputs
// ---------------------------------------------------------------------------

static void readTrigger() {
  bool raw = (digitalRead(PIN_TRIG) == LOW);   // active low
  uint32_t now = millis();
  if (raw != trigLastRaw) {
    trigLastRaw  = raw;
    trigChangeAt = now;
  } else if (raw != trigStable && (now - trigChangeAt) >= DEBOUNCE_MS) {
    trigStable = raw;
  }
  if (!trigStable) trigSpent = false;
}

static uint16_t sampleBatteryMv() {
  return (uint16_t)(analogReadMilliVolts(PIN_VBAT) * 2);
}

static bool cellPresent() { return vbatMv >= VBAT_ABSENT_MV; }

static void readBattery() {
  uint32_t now = millis();
  if (now - vbatLastRead < VBAT_SAMPLE_MS) return;
  vbatLastRead = now;

  vbatMv = (uint16_t)((vbatMv * 3 + sampleBatteryMv()) / 4);

  if (vbatMv < VBAT_ABSENT_MV) {   // USB only, no cell: bench case
    vbatLowCount = 0;
    vbatLow      = false;
    vbatDead     = false;
    return;
  }

  if (!vbatLow && vbatMv < VBAT_WARN_MV)            vbatLow = true;
  else if (vbatLow && vbatMv > VBAT_WARN_CLEAR_MV)  vbatLow = false;

  if (vbatMv < VBAT_CUTOFF_MV) {
    if (vbatLowCount < VBAT_CUTOFF_CONFIRM) vbatLowCount++;
    if (vbatLowCount >= VBAT_CUTOFF_CONFIRM) vbatDead = true;
  } else {
    vbatLowCount = 0;
  }

  if (vbatDead && vbatMv > VBAT_RECOVER_MV) {
    vbatDead = false;
    vbatLow  = false;
  }
}

// ---------------------------------------------------------------------------
// Motor
// ---------------------------------------------------------------------------

static void setMotor(uint8_t duty) { ledcWrite(PIN_MOTOR, duty); }

static uint8_t pulsedMotorDuty(uint32_t runMs) {
  uint32_t phase = runMs % MOTOR_PULSE_PERIOD_MS;
  if (phase >= MOTOR_PULSE_ON_MS) return 0;
  return (phase < MOTOR_KICK_MS) ? MOTOR_KICK_DUTY : MOTOR_RUN_DUTY;
}

// Does anything want the blower on right now?
static bool wantFire(uint32_t now) {
  if (otaActive) return false;
  bool manual = trigStable && !trigSpent;
  bool remote = remoteActive && (now - remoteStart < remoteMs);
  if (remoteActive && !remote) remoteActive = false;   // request ran out
  return manual || remote;
}

static void startFiring(uint32_t now) {
  state      = FIRING;
  fireStart  = now;
  cometStart = now;
  setMotor(MOTOR_KICK_DUTY);
}

static void stopFiring(uint32_t now) {
  state        = RELEASING;
  releaseStart = now;
  setMotor(0);
}

// ---------------------------------------------------------------------------
// Lights
// ---------------------------------------------------------------------------

static void renderIdle() {
  // Embers: each pixel flickers on its own between dark red and orange.
  for (int i = 0; i < NUM_LEDS; i++) {
    uint8_t heat = inoise8(i * 60, millis() / 4) / 3;   // 0..85: red to orange
    leds[i] = HeatColor(heat);
    leds[i].nscale8_video(IDLE_BRIGHTNESS);
  }
}

static void renderFiring() {
  uint32_t now = millis();
  fadeToBlackBy(leds, NUM_LEDS, COMET_FADE);
  // Whole strip flares while firing, so a long strip reads as fire and not as
  // one fast speck. The comet rides on top.
  for (int i = 0; i < NUM_LEDS; i++) {
    uint8_t heat = 90 + scale8(inoise8(i * 40, now / 2), 110);   // red to yellow
    leds[i] |= HeatColor(heat);
  }
  if (now - cometStart >= COMET_REPEAT_MS) cometStart = now;

  uint32_t age = now - cometStart;
  if (age <= COMET_TRAVEL_MS && NUM_LEDS > 1) {
    float t   = (float)age / COMET_TRAVEL_MS;
    float pos = t * (NUM_LEDS - 1);
    // White-hot at the box, cooling to deep red by the nozzle.
    CRGB head = HeatColor((uint8_t)(255 - 170 * t));
    int   lo   = (int)pos;
    float frac = pos - lo;
    CRGB a = head; a.nscale8_video((uint8_t)(255 * (1.0f - frac)));
    leds[lo] += a;
    if (lo + 1 < NUM_LEDS) {
      CRGB b = head; b.nscale8_video((uint8_t)(255 * frac));
      leds[lo + 1] += b;
    }
  }

  // Nozzle pixel burns once the first comet has landed.
  if (now - fireStart >= COMET_TRAVEL_MS) {
    leds[NUM_LEDS - 1] |= HeatColor(160 + (inoise8(0, now / 2) >> 2));
  }
}

static void renderReleasing() {
  uint32_t age = millis() - releaseStart;
  if (age >= RELEASE_FADE_MS) { state = IDLE; return; }
  fadeToBlackBy(leds, NUM_LEDS, 40);
  uint8_t v = 255 - (uint8_t)(255UL * age / RELEASE_FADE_MS);
  leds[NUM_LEDS - 1] |= CHSV(THEME_HUE, 200, v);
}

// The booth's effects. Pulse and blink take whole-strip colours at full
// brightness; the power cap in setup() dims them to what the boost can give.
constexpr uint8_t  PULSE_LOW       = 51;    // the dim half of a pulse beat, 20%: the Govee's low
constexpr uint8_t  SIREN_BLOCK     = 12;    // pixels per siren block
constexpr uint16_t SIREN_SWAP_MS   = 140;

static void renderSiren(const CRGB &a, const CRGB &b, uint32_t now) {
  bool swap = (now / SIREN_SWAP_MS) & 1;
  for (int i = 0; i < NUM_LEDS; i++) {
    bool first = ((i / SIREN_BLOCK) & 1) ^ swap;
    leds[i] = first ? a : b;
  }
}

// True if the booth's effect drew the frame; false leaves it to the built-in look.
static bool renderFx() {
  uint32_t now = millis();
  if (flashOn) {
    if ((int32_t)(now - flashEnd) < 0) { renderSiren(flashC[0], flashC[1], now); return true; }
    flashOn = false;
  }
  uint32_t t = now - fxStart;
  switch (fx) {
    case FX_AUTO:
      return false;
    case FX_PULSE: {
      uint32_t beat = t / fxPeriod;
      CRGB c = fxC[beat % fxN];
      if ((t % fxPeriod) >= fxPeriod / 2) c.nscale8_video(PULSE_LOW);
      fill_solid(leds, NUM_LEDS, c);
      return true;
    }
    case FX_BLINK:
      fill_solid(leds, NUM_LEDS, (t % fxPeriod) < fxPeriod / 2 ? fxC[0] : CRGB::Black);
      return true;
    case FX_SIREN:
      renderSiren(fxC[0], fxN > 1 ? fxC[1] : CRGB::Black, now);
      return true;
    case FX_SOLID:
      fill_solid(leds, NUM_LEDS, fxC[0]);
      return true;
  }
  return false;
}

// Status lives on pixel 0, in blue: red and orange are the theme, so a red
// warning would vanish into it.
static void overlayLowBattery() {
  if (vbatDead || !vbatLow) return;
  uint8_t pulse = cubicwave8((millis() / 8) & 0xFF);
  leds[0] = CRGB(0, 0, scale8(pulse, 180));
}

static void renderLockout() {
  fill_solid(leds, NUM_LEDS, CRGB::Black);
  uint16_t phase = millis() % 2000;
  bool on = (phase < 120) || (phase >= 260 && phase < 380);
  if (on) leds[0] = CRGB(0, 0, 160);
}

// ---------------------------------------------------------------------------
// Network
// ---------------------------------------------------------------------------

static void sendJson(int code, const String &body) {
  server.sendHeader("Access-Control-Allow-Origin", "*");
  server.send(code, "application/json", body);
}

static String statusJson() {
  uint32_t now = millis();
  String s = "{";
  s += "\"vbat_mv\":" + String(cellPresent() ? vbatMv : 0);
  s += ",\"cell_present\":" + String(cellPresent() ? "true" : "false");
  s += ",\"firing\":" + String(state == FIRING ? "true" : "false");
  s += ",\"remote_ms_left\":" +
       String(remoteActive && now - remoteStart < remoteMs ? remoteMs - (now - remoteStart) : 0);
  s += ",\"low\":" + String(vbatLow ? "true" : "false");
  s += ",\"dead\":" + String(vbatDead ? "true" : "false");
  s += ",\"mode\":\"" + String(apMode ? "ap" : "sta") + "\"";
  s += ",\"ip\":\"" + (apMode ? WiFi.softAPIP() : WiFi.localIP()).toString() + "\"";
  s += ",\"rssi\":" + String(apMode ? 0 : WiFi.RSSI());
  s += ",\"uptime_s\":" + String(now / 1000);
  s += ",\"max_run_ms\":" + String(MAX_RUN_MS);
  static const char *const FX_NAMES[] = {"auto", "pulse", "blink", "siren", "solid"};
  s += ",\"fx\":\"" + String(FX_NAMES[fx]) + "\"";
  s += "}";
  return s;
}

static void handleFire() {
  if (vbatDead) {
    sendJson(409, "{\"ok\":false,\"error\":\"battery cutoff: charge or swap the cell\"}");
    return;
  }
  if (otaActive) {
    sendJson(409, "{\"ok\":false,\"error\":\"updating firmware\"}");
    return;
  }
  uint32_t ms = DEFAULT_RUN_MS;
  if (server.hasArg("ms")) {
    long v = server.arg("ms").toInt();
    if (v <= 0) {
      sendJson(400, "{\"ok\":false,\"error\":\"ms must be a positive number\"}");
      return;
    }
    ms = (uint32_t)v;
  }
  bool clamped = ms > MAX_RUN_MS;
  if (clamped) ms = MAX_RUN_MS;

  remoteActive = true;
  remoteStart  = millis();
  remoteMs     = ms;

  String s = "{\"ok\":true,\"ms\":" + String(ms);
  if (clamped) s += ",\"clamped\":true";
  if (vbatLow) s += ",\"warning\":\"battery low\"";
  s += "}";
  sendJson(200, s);
}

// "ff0000,00eb10" -> colours; returns how many were read (0: none or a bad one).
static uint8_t parseColours(const String &arg, CRGB *out, uint8_t max) {
  uint8_t n = 0;
  int from = 0;
  while (n < max && from <= (int)arg.length()) {
    int comma = arg.indexOf(',', from);
    String hex = arg.substring(from, comma < 0 ? arg.length() : comma);
    hex.trim();
    if (hex.startsWith("#")) hex.remove(0, 1);
    if (hex.length() != 6) return 0;
    for (unsigned i = 0; i < hex.length(); i++) if (!isxdigit((unsigned char)hex[i])) return 0;
    uint32_t v = strtoul(hex.c_str(), nullptr, 16);
    out[n++] = CRGB((v >> 16) & 0xFF, (v >> 8) & 0xFF, v & 0xFF);
    if (comma < 0) break;
    from = comma + 1;
  }
  return n;
}

static void handleLed() {
  String name = server.hasArg("fx") ? server.arg("fx") : "auto";
  if (name == "auto") {
    fx = FX_AUTO;
    flashOn = false;
    sendJson(200, "{\"ok\":true,\"fx\":\"auto\"}");
    return;
  }
  CRGB c[FX_MAX_COLOURS];
  uint8_t n = server.hasArg("c") ? parseColours(server.arg("c"), c, FX_MAX_COLOURS) : 0;
  if (n == 0) {
    sendJson(400, "{\"ok\":false,\"error\":\"c: one to four RRGGBB colours, comma-separated\"}");
    return;
  }
  if (name == "flash") {
    long ms = server.hasArg("ms") ? server.arg("ms").toInt() : 1500;
    flashC[0] = c[0];
    flashC[1] = n > 1 ? c[1] : CRGB::Black;
    flashEnd  = millis() + (uint32_t)constrain(ms, 100L, 10000L);
    flashOn   = true;
    sendJson(200, "{\"ok\":true,\"fx\":\"flash\"}");
    return;
  }
  Fx next;
  if      (name == "pulse") next = FX_PULSE;
  else if (name == "blink") next = FX_BLINK;
  else if (name == "siren") next = FX_SIREN;
  else if (name == "solid") next = FX_SOLID;
  else {
    sendJson(400, "{\"ok\":false,\"error\":\"fx: auto, pulse, blink, siren, solid or flash\"}");
    return;
  }
  long period = next == FX_BLINK ? 300 : 800;
  if (server.hasArg("beat")) period = server.arg("beat").toInt();
  if (server.hasArg("rate")) period = server.arg("rate").toInt();
  for (uint8_t i = 0; i < n; i++) fxC[i] = c[i];
  fxN      = n;
  fxPeriod = (uint16_t)constrain(period, 60L, 10000L);
  if (next != fx) fxStart = millis();   // the same fx again keeps its phase
  fx = next;
  sendJson(200, "{\"ok\":true}");
}

static void handleStop() {
  remoteActive = false;
  if (trigStable) trigSpent = true;   // a held switch has to be let go first
  if (state == FIRING) stopFiring(millis());
  sendJson(200, "{\"ok\":true}");
}

static const char PAGE[] PROGMEM = R"HTML(<!DOCTYPE html>
<html><head><meta name="viewport" content="width=device-width,initial-scale=1">
<title>bubbler</title>
<style>
body{font-family:system-ui,sans-serif;background:#140604;color:#f3d6c4;
     max-width:28rem;margin:2rem auto;padding:0 1rem}
button{font-size:1.4rem;padding:1rem;width:100%;margin:.4rem 0;border:0;
       border-radius:.6rem;background:#c2410c;color:#fff}
button.stop{background:#3f3f46}
pre{background:#2a0f08;padding:.8rem;border-radius:.4rem;white-space:pre-wrap}
</style></head><body>
<h1>bubbler</h1>
<button onclick="go('/fire?ms=1000')">Fire 1 s</button>
<button onclick="go('/fire?ms=3000')">Fire 3 s</button>
<button class="stop" onclick="go('/stop')">Stop</button>
<pre id="out">...</pre>
<script>
async function go(p){out.textContent=await (await fetch(p)).text();}
async function poll(){try{out.textContent=await (await fetch('/status')).text();}catch(e){}}
setInterval(poll,2000);poll();
</script></body></html>)HTML";

static void setupServer() {
  server.on("/", HTTP_GET, []() { server.send_P(200, "text/html", PAGE); });
  server.on("/fire", HTTP_GET, handleFire);
  server.on("/stop", HTTP_GET, handleStop);
  server.on("/led", HTTP_GET, handleLed);
  server.on("/status", HTTP_GET, []() { sendJson(200, statusJson()); });
  server.onNotFound([]() { sendJson(404, "{\"ok\":false,\"error\":\"not found\"}"); });
  server.begin();
}

static void startAp() {
  WiFi.disconnect(true);
  WiFi.mode(WIFI_AP);
  WiFi.softAP(AP_SSID, AP_PASS);
  // Lower transmit power for our own network: whoever joins it (the Pi) is a
  // metre away, and it softens the current spikes that could dip a tired cell
  // during a motor kick. Not used when joining a router: at 8.5 dBm a router
  // across the room (−70 dBm here) never heard the XIAO and the join timed out.
  WiFi.setTxPower(WIFI_POWER_8_5dBm);
  apMode = true;
  Serial.printf("[net] own network \"%s\" up, http://%s/\n",
                AP_SSID, WiFi.softAPIP().toString().c_str());
}

// OTA and mDNS, once we have a network (either kind).
static void startNetServices() {
  ArduinoOTA.setHostname(HOSTNAME);   // also starts mDNS as bubbler.local
  if (strlen(OTA_PASS) > 0) ArduinoOTA.setPassword(OTA_PASS);
  ArduinoOTA.onStart([]() {
    otaActive    = true;
    remoteActive = false;
    setMotor(0);
    state = IDLE;
  });
  ArduinoOTA.onEnd([]()   { otaActive = false; });
  ArduinoOTA.onError([](ota_error_t) { otaActive = false; });
  ArduinoOTA.begin();
  MDNS.addService("http", "tcp", 80);
  netUp = true;
  Serial.printf("[net] http://%s.local/\n", HOSTNAME);
}

// Called every loop: finish joining, or give up and run our own network.
static void serviceNetwork() {
  if (!netUp) {
    if (!apMode && WiFi.status() == WL_CONNECTED) {
      Serial.printf("[net] joined \"%s\", ip %s, rssi %d\n", WIFI_SSID,
                    WiFi.localIP().toString().c_str(), WiFi.RSSI());
      startNetServices();
    } else if (!apMode && millis() - staStart >= STA_TIMEOUT_MS) {
      Serial.println("[net] couldn't join, starting own network");
      startAp();
      startNetServices();
    }
    return;
  }
  ArduinoOTA.handle();
  server.handleClient();
}

// ---------------------------------------------------------------------------

void setup() {
  // Gate low before anything slow runs — see clown_arm.
  pinMode(PIN_MOTOR, OUTPUT);
  digitalWrite(PIN_MOTOR, LOW);
  pinMode(PIN_TRIG, INPUT_PULLUP);
  ledcAttach(PIN_MOTOR, MOTOR_PWM_HZ, MOTOR_PWM_BITS);
  setMotor(0);

  Serial.begin(115200);

  vbatMv = sampleBatteryMv();
  if (vbatMv >= VBAT_ABSENT_MV && vbatMv < VBAT_CUTOFF_MV) vbatDead = true;
  if (vbatMv >= VBAT_ABSENT_MV && vbatMv < VBAT_WARN_MV)   vbatLow  = true;
  state = vbatDead ? LOCKOUT : IDLE;

  FastLED.addLeds<WS2812B, PIN_LED, GRB>(leds, NUM_LEDS);
  FastLED.setBrightness(MAX_BRIGHTNESS);
  FastLED.setMaxPowerInVoltsAndMilliamps(5, STRIP_LIMIT_MA);
  FastLED.clear(true);

  // Non-blocking join, so the manual switch works from the first second.
  WiFi.setHostname(HOSTNAME);
  if (strlen(WIFI_SSID) == 0) {
    startAp();
    startNetServices();
  } else {
    WiFi.mode(WIFI_STA);
    // IPv6 too, so mDNS can answer the AAAA half of a bubbler.local lookup.
    // Without it a Mac waits ~3-5 s for that answer on every lookup.
    WiFi.enableIPv6();
    WiFi.setAutoReconnect(true);
    WiFi.begin(WIFI_SSID, WIFI_PASS);
    // No modem sleep: with it the radio wakes only at the router's beacons, so every
    // request from the booth sat ~100 ms per round trip (ping 7-163 ms) and, at -74 dBm,
    // some ran past the booth's 2 s timeout and the bubbles came late.
    WiFi.setSleep(false);
    staStart = millis();
  }
  setupServer();
}

void loop() {
  serviceNetwork();
  readTrigger();
  readBattery();
  uint32_t now = millis();

  if (vbatDead && state != LOCKOUT) {
    setMotor(0);
    remoteActive = false;
    state = LOCKOUT;
  }

  bool want = wantFire(now);

  switch (state) {
    case IDLE:
      if (want) startFiring(now);
      break;

    case FIRING:
      if (now - fireStart >= MAX_RUN_MS) {   // hard cap, however it started
        remoteActive = false;
        if (trigStable) trigSpent = true;
        stopFiring(now);
      } else if (!want) {
        stopFiring(now);
      } else {
        setMotor(pulsedMotorDuty(now - fireStart));
      }
      break;

    case RELEASING:
      if (want) startFiring(now);
      break;

    case LOCKOUT:
      setMotor(0);
      remoteActive = false;
      if (!vbatDead) state = IDLE;
      break;
  }

  if (state == RELEASING && millis() - releaseStart >= RELEASE_FADE_MS) state = IDLE;   // also when an fx hides the fade
  if (state == LOCKOUT) {
    renderLockout();                       // battery cutoff wins over any effect
  } else if (!renderFx()) {
    switch (state) {
      case IDLE:      renderIdle();      break;
      case FIRING:    renderFiring();    break;
      case RELEASING: renderReleasing(); break;
      case LOCKOUT:   break;
    }
  }
  overlayLowBattery();

  FastLED.show();
  FastLED.delay(FRAME_MS);
}
