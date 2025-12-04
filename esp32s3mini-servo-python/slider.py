
import sys
import serial
import serial.tools.list_ports
import tkinter as tk

# ---------- Configuration ----------
BAUD = 115200
# If you know your port (e.g., COM7 on Windows), set it here:
DEFAULT_PORT = None  # e.g. "COM7" or "/dev/ttyUSB0"
# -----------------------------------

def pick_port():
    """Return a serial port. If DEFAULT_PORT set, use it; otherwise prompt."""
    if DEFAULT_PORT:
        return DEFAULT_PORT
    ports = list(serial.tools.list_ports.comports())
    if not ports:
        print("No serial ports found.")
        sys.exit(1)
    print("Available ports:")
    for i, p in enumerate(ports):
        print(f"  [{i}] {p.device} - {p.description}")
    try:
        idx = int(input(f"Select index [0..{len(ports)-1}]: "))
        return ports[idx].device
    except Exception:
        print("Invalid selection.")
        sys.exit(1)

def open_serial(port):
    try:
        ser = serial.Serial(port, BAUD, timeout=0.2)
        print(f"Connected to {port} @ {BAUD}")
        return ser
    except Exception as e:
        print(f"Failed to open {port}: {e}")
        sys.exit(1)

class ServoGUI:
    def __init__(self, ser):
        self.ser = ser
        self.root = tk.Tk()
        self.root.title("ESP32-S3 Servo Slider")

        self.value_var = tk.IntVar(value=90)
        label = tk.Label(self.root, text="Angle (0–180°):")
        label.pack(padx=12, pady=(12, 4))

        self.slider = tk.Scale(self.root, from_=0, to=180, orient=tk.HORIZONTAL,
                               length=400, variable=self.value_var, command=self.on_change)
        self.slider.pack(padx=12, pady=8)

        self.status = tk.Label(self.root, text="Ready", anchor="w")
        self.status.pack(padx=12, pady=(8, 12), fill="x")

        # Send initial angle
        self.send_angle(90)

        # Clean close
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

    def on_change(self, _):
        angle = self.value_var.get()
        self.send_angle(angle)

    def send_angle(self, angle):
        msg = f"{angle}\n".encode("utf-8")  # matches Arduino readStringUntil('\n')
        try:
            self.ser.write(msg)
            self.status.config(text=f"Sent: {angle}°")
        except Exception as e:
            self.status.config(text=f"Error sending: {e}")

    def on_close(self):
        try:
            self.ser.close()
        except:
            pass
        self.root.destroy()

    def run(self):
        self.root.mainloop()

if __name__ == "__main__":
    port = pick_port()
    ser = open_serial(port)
    app = ServoGUI(ser)
