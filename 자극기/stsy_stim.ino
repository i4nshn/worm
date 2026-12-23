/* STSY 자극기 — 버튼을 누를 때마다 SEQ 대로 5 ms 펄스를 쏜다. 지금 SEQ 는 약한 세기 · 최대를 번갈아 30발이다(2026-11-13).
 *
 * D4 · D5 는 220 Ω, D6 · D7 은 1 kΩ 을 거쳐 자극+ 에서 만난다. 어느 핀을 켜느냐가 세기다(무부하 전압 8가지).
 * 켜지 않은 핀도 LOW 로 둔다 — 그래야 저항 넷이 늘 병렬이라 출력저항이 ≈ 90 Ω 으로 세기와 무관하다.
 * 네 핀이 모두 PORTD 라 한 번에 써서 같은 순간에 바뀐다. 다이얼은 없다(2026-11-04).
 * 결선은 도면생성/stsy_stim_data.py.
 *
 * 버튼을 뗐다가 누르면 SEQ 의 순서대로 GAP_MS 간격으로 쏜다. 도중에 버튼을 뗐다가 다시 누르면 남은 발을 쏘지 않는다.
 *
 * ★ 순서표 둘 — 켤 때 버튼을 누르고 있었는지로 고른다(2026-11-14). USB 로 다시 올리지 않고 바꾸려는 것이다.
 *   그냥 켜면           SEQ_LADDER — 약한 세기 다섯과 최대를 번갈아 30발(역치 + 속도)
 *   버튼을 누른 채 켜면 SEQ_OCT    — 최대 세기만 15발. 2026-10-28 노출 전 녹음(4단계 15발 · 3 s)과 같은 자극
 * ★ 도통 검사기 — 쏘지 않는 동안 L LED 가 「A0 탐침 선과 GND 가 이어졌는지」를 보여 준다(켜짐 = 이어짐).
 *   A0 에 내부 풀업을 걸고 전압을 읽는다. 약 1–3 kΩ 보다 작으면 이어진 것으로 본다(1 MΩ 은 안 켜진다).
 *   쏘는 동안에는 풀업을 끈다. 검사가 끝나면 탐침 선을 뽑는다 — 지렁이 쪽 전극에 닿으면 약한 직류가 흐른다.
 *
 * 무엇을 했는지 두 군데로 알린다 — 전극에는 아무것도 안 나간다.
 *   보드의 L LED : 켜질 때 빠르게 3번(30발) · 천천히 5번(최대 15발) · 한 발마다 짧게 1번 · 다 쏘면 길게 1번
 *                  · 그 밖의 시간에는 도통 표시
 *   시리얼 모니터(115200) : USB 를 꽂았을 때만 보인다 — 발마다 번호 · 세기 · 무부하 전압
 *
 * 실험 중에는 USB 를 빼고 AA 3개(5V 핀)로 돌린다 — 접지가 PC 와 이어지면 자극 전류가 그리로 흐른다.
 */

#if !defined(__AVR_ATmega328P__)
#error "클래식 나노(ATmega328P) 전용이다 — PORTD 를 직접 쓴다"
#endif

const int BTN = 8;            // 자극 버튼 (INPUT_PULLUP, 반대쪽은 GND)
const int LED = LED_BUILTIN;  // D13, 보드의 L LED
const int PROBE = A0;         // 도통 탐침 1 — 탐침 2 는 GND 레일
const int PROBE_MAX = 60;     // analogRead 가 이보다 작으면 이어짐. 풀업 20–50 kΩ 이면 약 1.2–3 kΩ 아래

// 지속시간(µs). 20 µs – 16 ms 밖은 컴파일이 안 된다.
const unsigned long PULSE_US = 5000;
static_assert(PULSE_US >= 20 && PULSE_US <= 16000, "PULSE_US must be 20 us - 16 ms");

// 세기 번호 → 켜는 핀(PORTD 윗 네 비트 D7 D6 D5 D4). 전압은 4.5 V 전원 · 부하 없음의 계산값이다.
const byte LEVEL[9] = {
  0b00000000,   // 0  0    V
  0b10000000,   // 1  0.41 V  D7
  0b11000000,   // 2  0.81 V  D6 D7
  0b00010000,   // 3  1.84 V  D4
  0b10010000,   // 4  2.25 V  D4 D7
  0b11010000,   // 5  2.66 V  D4 D6 D7
  0b00110000,   // 6  3.69 V  D4 D5
  0b10110000,   // 7  4.09 V  D4 D5 D7
  0b11110000,   // 8  4.50 V  넷 다
};
const int MILLIVOLT[9] = {0, 410, 810, 1840, 2250, 2660, 3690, 4090, 4500};

// ★ 세기 순서. 약한 세기 다섯(2–6번: 0.81 · 1.84 · 2.25 · 2.66 · 3.69 V)과 최대(8번 4.50 V)를 번갈아 쏘고,
//   약한 쪽은 낮은 것부터 높은 것으로 — 이것을 3바퀴. 30발 = 약한 세기마다 3발(역치) + 최대 15발(속도).
//   번갈아 쏘는 까닭 — 시간이 지나며 생기는 변화(습관화 · 움직임 · 마름)가 모든 세기에 고르게 나뉘고,
//   약한 발은 모두 최대 발 3 s 뒤, 최대 발은 모두 약한 발 3 s 뒤라 앞 자극의 영향이 발마다 같다.
//   분석(분석/find_ap_v3.py --ladder)이 같은 순서를 알고 있다 — 바꾸면 거기 SEQ 도 같이 바꾼다.
const byte SEQ_LADDER[] = {2, 8, 3, 8, 4, 8, 5, 8, 6, 8,
                           2, 8, 3, 8, 4, 8, 5, 8, 6, 8,
                           2, 8, 3, 8, 4, 8, 5, 8, 6, 8};
// 최대 세기만 15발 — 10월 녹음과 같은 자극. 분석은 --ladder 없이 쓴다.
const byte SEQ_OCT[] = {8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8};

const byte *SEQ = SEQ_LADDER;       // setup() 이 고른다
unsigned N_SHOTS = sizeof(SEQ_LADDER);

// 발 사이 간격(한 발의 시작에서 다음 발의 시작까지). 다 쏜 뒤에도 이만큼 지나야 다음 버튼을 받는다.
const unsigned long GAP_MS = 3000;

// 버튼을 뗐다가 다시 누를 때만 한 묶음이 나간다. 누른 채로 있으면 아무 일도 없다.
bool armed = false;
bool firedOnce = false;
unsigned long lastShot = 0;

void blink(int times, int onMs, int offMs) {
  for (int i = 0; i < times; i++) {
    digitalWrite(LED, HIGH); delay(onMs);
    digitalWrite(LED, LOW);  delay(offMs);
  }
}

// 한 발 — 인터럽트를 막아 폭이 흔들리지 않게 한다.
void pulse(byte pins) {
  noInterrupts();
  PORTD = (PORTD & 0b00001111) | pins;
  delayMicroseconds((unsigned int)PULSE_US);
  PORTD = PORTD & 0b00001111;
  interrupts();
}

// t0 부터 GAP_MS 가 지날 때까지 기다린다. 그 사이 버튼을 뗐다가(40 ms 이상) 다시 누르면(40 ms 이상) true.
// 쏘게 한 그 누름이 아직 눌려 있을 수 있으므로, 뗀 것을 먼저 본다.
bool waitGap(unsigned long t0, bool &released) {
  int up = 0, down = 0;
  while (millis() - t0 < GAP_MS) {
    if (digitalRead(BTN) == HIGH) { up++; down = 0; if (up >= 2) released = true; }
    else { down++; up = 0; if (released && down >= 2) return true; }
    delay(20);
  }
  return false;
}

bool seqOk() {
  for (unsigned i = 0; i < N_SHOTS; i++) if (SEQ[i] < 1 || SEQ[i] > 8) return false;
  return N_SHOTS > 0;
}

// 쏘지 않는 동안 — L LED 로 A0 탐침과 GND 가 이어졌는지 보인다.
void showProbe() {
  pinMode(PROBE, INPUT_PULLUP);
  digitalWrite(LED, analogRead(PROBE) < PROBE_MAX ? HIGH : LOW);
}

void setup() {
  PORTD &= 0b00001111;    // 네 핀을 LOW 로 먼저 두고
  DDRD  |= 0b11110000;    // 그다음 출력으로 바꾼다
  pinMode(BTN, INPUT_PULLUP);
  pinMode(LED, OUTPUT);
  pinMode(PROBE, INPUT);  // 풀업은 쏘지 않을 때만 건다
  Serial.begin(115200);
  delay(50);              // 풀업이 자리 잡을 때까지
  bool oct = digitalRead(BTN) == LOW;   // 켤 때 버튼을 누르고 있었다 — 최대 15발
  if (oct) { SEQ = SEQ_OCT; N_SHOTS = sizeof(SEQ_OCT); }
  if (!seqOk()) {         // 순서표가 틀리면 쏘지 않고 계속 빠르게 깜빡인다
    Serial.println(F("SEQ error: levels must be 1-8"));
    while (true) blink(1, 50, 50);
  }
  Serial.print(F("STSY stim ready. ")); Serial.print(PULSE_US);
  Serial.print(F(" us, ")); Serial.print(N_SHOTS); Serial.println(oct ? F(" shots per press (max only)") : F(" shots per press (ladder)"));
  if (oct) blink(5, 300, 300);   // 최대 15발 — 천천히 5번
  else     blink(3, 80, 80);     // 30발 — 빠르게 3번
  // 버튼을 누른 채 켰으면 loop() 가 뗀 것을 먼저 봐야 쏜다(armed) — 켜자마자 나가지 않는다
}

void loop() {
  if (digitalRead(BTN) == HIGH) {     // 뗐다 — 다음 묶음을 받을 준비
    armed = true;
    showProbe();
    delay(20);                        // 접점 떨림
    return;
  }
  if (!armed) return;
  armed = false;
  delay(20);

  if (firedOnce && millis() - lastShot < GAP_MS) {
    Serial.println(F("press -> skipped (within GAP_MS)"));
    return;
  }
  Serial.println(F("press -> fire"));
  pinMode(PROBE, INPUT);              // 쏘는 동안 탐침 풀업을 끈다
  digitalWrite(LED, LOW);
  bool released = false;
  for (unsigned n = 1; n <= N_SHOTS; n++) {
    byte lv = SEQ[n - 1];
    unsigned long t0 = millis();
    pulse(LEVEL[lv]);
    lastShot = t0;
    Serial.print(F("  ")); Serial.print(n); Serial.print(F(": level ")); Serial.print(lv);
    Serial.print(F(" (")); Serial.print(MILLIVOLT[lv]); Serial.println(F(" mV open)"));
    blink(1, 30, 0);
    if (n == N_SHOTS) break;
    if (waitGap(t0, released)) {
      Serial.print(F("  aborted after ")); Serial.print(n); Serial.println(F(" shots"));
      break;
    }
  }
  firedOnce = true;
  blink(1, 600, 0);                   // 다 쐈다 — 펄스 뒤라 겹치지 않는다
}
