/*
 * AgentLight firmware for CH552G development boards
 * ------------------------------------------------------------------
 * Toolchain : Arduino IDE + ch55xduino core
 *             (https://github.com/DeqingSun/ch55xduino)
 * Board     : "CH552 Board", USB Settings: "Default CDC"
 *
 * The firmware only drives three LEDs. All decision making lives in the
 * Windows application, which talks to this board over USB CDC (virtual
 * COM port). One command per line (or a single character); case-insensitive.
 *
 *   R  -> red on          (agent failed)
 *   Y  -> yellow on       (agent working)
 *   B  -> yellow blinking (agent needs attention)
 *   G  -> green on        (agent finished)
 *   O  -> all off         (idle)
 *   T  -> run LED self-test, then return to previous state
 *   ?  -> reply "AGENTLIGHT <version> <state>"
 *
 * Every accepted command is answered with "OK <state>", unknown input
 * with "ERR". Optional host watchdog: "W<seconds>" (e.g. W30) turns all
 * LEDs off if no command arrives within that time; "W0" disables it.
 */

#define FW_VERSION "1.0.0"

// ---- pin mapping (ch55xduino numbering: Px.y -> x*10 + y) ----------
// Change these to suit your board. Avoid P3.6/P3.7 (USB D+/D-).
#define PIN_RED     15   // P1.5
#define PIN_YELLOW  16   // P1.6
#define PIN_GREEN   17   // P1.7

// 1 = LED anode on the pin, cathode to GND via resistor (source mode)
// 0 = LED cathode on the pin, anode to VCC via resistor (sink mode)
#define LED_ACTIVE_HIGH 1

#define BLINK_HALF_PERIOD_MS 400

enum { ST_OFF = 'O', ST_RED = 'R', ST_YELLOW = 'Y', ST_BLINK = 'B', ST_GREEN = 'G' };

static uint8_t state = ST_OFF;
static uint32_t blinkStamp = 0;
static uint8_t blinkOn = 0;
static uint32_t lastCommand = 0;
static uint16_t watchdogSec = 0;

// line parser
static char lineBuf[12];
static uint8_t lineLen = 0;

static void ledWrite(uint8_t pin, uint8_t on) {
#if LED_ACTIVE_HIGH
  digitalWrite(pin, on ? HIGH : LOW);
#else
  digitalWrite(pin, on ? LOW : HIGH);
#endif
}

static void showLeds(uint8_t r, uint8_t y, uint8_t g) {
  ledWrite(PIN_RED, r);
  ledWrite(PIN_YELLOW, y);
  ledWrite(PIN_GREEN, g);
}

static void applyState(void) {
  switch (state) {
    case ST_RED:    showLeds(1, 0, 0); break;
    case ST_YELLOW: showLeds(0, 1, 0); break;
    case ST_GREEN:  showLeds(0, 0, 1); break;
    case ST_BLINK:  showLeds(0, blinkOn, 0); break;
    default:        showLeds(0, 0, 0); break;
  }
}

static void selfTest(void) {
  showLeds(1, 0, 0); delay(250);
  showLeds(0, 1, 0); delay(250);
  showLeds(0, 0, 1); delay(250);
  showLeds(1, 1, 1); delay(250);
  showLeds(0, 0, 0); delay(150);
}

// Prints "<state>\r\n". Callers print a string-literal prefix first
// (ch55xduino's generic print does not accept const char* variables).
static void replyState(void) {
  USBSerial_write((char)state);
  USBSerial_print("\r\n");
  USBSerial_flush();
}

static void handleCommand(void) {
  if (lineLen == 0) return;
  char c = lineBuf[0];
  if (c >= 'a' && c <= 'z') c -= 32;

  switch (c) {
    case 'R': case 'Y': case 'B': case 'G': case 'O':
      if (state != (uint8_t)c) {
        state = c;
        blinkOn = 1;
        blinkStamp = millis();
      }
      applyState();
      USBSerial_print("OK "); replyState();
      break;
    case 'T':
      selfTest();
      applyState();
      USBSerial_print("OK "); replyState();
      break;
    case '?':
      USBSerial_print("AGENTLIGHT " FW_VERSION " ");
      replyState();
      break;
    case 'W': {
      uint16_t v = 0;
      for (uint8_t i = 1; i < lineLen && lineBuf[i] >= '0' && lineBuf[i] <= '9'; i++) {
        v = v * 10 + (lineBuf[i] - '0');
      }
      watchdogSec = v;
      USBSerial_print("OK "); replyState();
      break;
    }
    default:
      USBSerial_print("ERR\r\n");
      USBSerial_flush();
      break;
  }
}

void setup() {
  pinMode(PIN_RED, OUTPUT);
  pinMode(PIN_YELLOW, OUTPUT);
  pinMode(PIN_GREEN, OUTPUT);
  selfTest();
  state = ST_OFF;
  applyState();
  lastCommand = millis();
}

void loop() {
  while (USBSerial_available()) {
    char ch = USBSerial_read();
    lastCommand = millis();
    if (ch == '\r' || ch == '\n') {
      handleCommand();
      lineLen = 0;
    } else if (lineLen < sizeof(lineBuf) - 1) {
      lineBuf[lineLen++] = ch;
      // single-character state commands act immediately (no newline needed)
      if (lineLen == 1 && ch != 'W' && ch != 'w') {
        handleCommand();
        lineLen = 0;
      }
    }
  }

  if (state == ST_BLINK && (uint32_t)(millis() - blinkStamp) >= BLINK_HALF_PERIOD_MS) {
    blinkStamp = millis();
    blinkOn = !blinkOn;
    applyState();
  }

  if (watchdogSec && state != ST_OFF &&
      (uint32_t)(millis() - lastCommand) >= (uint32_t)watchdogSec * 1000UL) {
    state = ST_OFF;
    applyState();
  }
}
