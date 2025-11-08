#include <Servo.h>

// ====== Function Prototype ======
void moveArmSmooth(int baseTarget, int shoulderTarget, int elbowTarget, int gripperTarget, int stepDelay = 15);

// ====== Servo Objects ======
Servo baseServo;
Servo shoulderServo;
Servo elbowServo;
Servo gripperServo;

// ====== Pin Assignments ======
const int basePin = 3;
const int shoulderPin = 5;
const int elbowPin = 6;
const int gripperPin = 9;
const int potPin = A0;

// ====== Speed Range ======
const int minDelay = 5;   // fastest
const int maxDelay = 90;  // slowest

// ====== Position Presets (Adjust these for your arm) ======
int pos_pick[4]  = {10, 120, 80, 90};    // base, shoulder, elbow, gripper (open)
int pos_place[4] = {160, 120, 80, 90};   // base, shoulder, elbow, gripper (open)
int pos_grip_close = 108;                // gripper closed

void setup() {
  baseServo.attach(basePin);
  shoulderServo.attach(shoulderPin);
  elbowServo.attach(elbowPin);
  gripperServo.attach(gripperPin);

  Serial.begin(9600);

  // Move to initial pick position
  moveArmSmooth(pos_pick[0], pos_pick[1], pos_pick[2], pos_pick[3]);
}

void loop() {
  int potValue = analogRead(potPin);
  Serial.println(potValue);  // This sends it to your PC over USB
  delay(100);                // Adjust delay as needed

  int speedDelay = map(potValue, 0, 1023, minDelay, maxDelay);

  Serial.print("Speed Delay: ");
  Serial.println(speedDelay);

  // === PICK ===
  moveArmSmooth(pos_pick[0], pos_pick[1], pos_pick[2], pos_pick[3], speedDelay);
  delay(500);

  // === CLOSE GRIPPER (grab object) BEFORE lifting ===
  gripperServo.write(pos_grip_close);
  delay(500);

  // === LIFT UP ===
  moveArmSmooth(pos_pick[0], 70, 140, pos_grip_close, speedDelay);  // Raise arm
  delay(500);

  // === MOVE TO PLACE (lifted) ===
  moveArmSmooth(pos_place[0], 70, 140, pos_grip_close, speedDelay);  // Arm still lifted
  delay(500);

  // === LOWER DOWN TO PLACE ===
  moveArmSmooth(pos_place[0], pos_place[1], pos_place[2], pos_grip_close, speedDelay);
  delay(500);

  // === OPEN GRIPPER ===
  gripperServo.write(pos_place[3]); // open
  delay(500);

  // === RETURN TO PICK POSITION ===
  moveArmSmooth(pos_place[0], 70, 140, pos_place[3], speedDelay);  // lift while moving back
  delay(500);

  moveArmSmooth(pos_pick[0], 70, 140, pos_place[3], speedDelay);  // Arm still lifted
  delay(500);

  moveArmSmooth(pos_pick[0], pos_pick[1], pos_pick[2], pos_pick[3], speedDelay); // lower to pick
  delay(500);

}


// ====== Smooth Movement Function ======
void moveArmSmooth(int baseTarget, int shoulderTarget, int elbowTarget, int gripperTarget, int stepDelay) {
  int currentBase = baseServo.read();
  int currentShoulder = shoulderServo.read();
  int currentElbow = elbowServo.read();
  int currentGripper = gripperServo.read();

  int steps = 100;  // total steps for smooth transition

  for (int i = 0; i <= steps; i++) {
    baseServo.write(map(i, 0, steps, currentBase, baseTarget));
    shoulderServo.write(map(i, 0, steps, currentShoulder, shoulderTarget));
    elbowServo.write(map(i, 0, steps, currentElbow, elbowTarget));
    gripperServo.write(map(i, 0, steps, currentGripper, gripperTarget));
    delay(stepDelay);
  }
}
