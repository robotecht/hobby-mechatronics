#include <ESP32Servo.h>

Servo myServo;

int servoPin = 4;

// sweep state
bool sweeping = false;
int startAngle = 0;
int endAngle = 180;
int currentAngle = 0;
int stepDir = 1;

String inputString = "";

void setup() {
  Serial.begin(115200);
  myServo.attach(servoPin);
}

void loop() {

  // ---- Read commands from PC ----
  while (Serial.available()) {
    char c = Serial.read();

    if (c == '\n') {
      processCommand(inputString);
      inputString = "";
    } else {
      inputString += c;
    }
  }

  // ---- Auto sweeping ----
  if (sweeping) {
    myServo.write(currentAngle);
    delay(20);  // sweep speed

    currentAngle += stepDir;

    if (currentAngle >= endAngle) stepDir = -1;
    if (currentAngle <= startAngle) stepDir = +1;
  }
}

void processCommand(String cmd) {
  if (cmd.startsWith("M")) {
    // Manual move
    sweeping = false;
    int val = cmd.substring(1).toInt();
    val = constrain(val, 0, 180);
    myServo.write(val);
    return;
  }

  if (cmd.startsWith("S")) {
    // Start sweep Sstart,end
    sweeping = true;

    int commaIndex = cmd.indexOf(',');
    startAngle = cmd.substring(1, commaIndex).toInt();
    endAngle = cmd.substring(commaIndex + 1).toInt();

    startAngle = constrain(startAngle, 0, 180);
    endAngle = constrain(endAngle, 0, 180);

    if (startAngle > endAngle) {
      int tmp = startAngle;
      startAngle = endAngle;
      endAngle = tmp;
    }

    currentAngle = startAngle;
    stepDir = 1;
    return;
  }

  if (cmd == "X") {
    // Stop sweep
    sweeping = false;
    return;
  }
}
