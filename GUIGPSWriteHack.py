#!/usr/bin/env python3
from scapy.all import IP, UDP, Raw, conf
import tkinter as tk
from tkinter import scrolledtext, messagebox
import time
import math
import threading
from datetime import datetime, timezone

# =============================
# CONFIGURATION
# =============================
SRC_IP      = '192.168.1.11'
DEST_IP     = '192.168.1.255'
DEST_PORT   = 5016
SRC_PORT    = 1028
INTERFACE   = "eth0"

BASE_LAT    = 34.14135015
BASE_LON    = -77.867823
OFFSET_N_FT = 100
SCALE_FACTOR= 0.0003 
SPEED_KNOTS = 100.0
UPDATE_HZ   = 25.0

# =============================
# RAIL FONT (CONNECTED BASELINE)
# =============================
# All characters Start at (0,0) and End at (1,0).
# This forces the "drag line" to become a neat underline connecting the text.
FONT = {
    'A': [[(0.000,0.000),(0.000,0.400),(0.125,0.900),(0.250,1.400),(0.500,2.000),(0.750,1.400),(0.875,0.900),(1.000,0.400),(1.000,0.000)],
          [(0.200,0.500),(0.800,0.500)]],
    'B': [[(0.000,0.000),(0.000,2.000),(0.450,2.000),(0.700,1.750),(0.850,1.400),(0.700,1.100),(0.450,1.000),
           (0.000,1.000),(0.450,1.000),(0.700,0.700),(0.850,0.350),(0.450,0.000),(0.000,0.000)]],
    'C': [[(1.000,0.100),(0.900,0.050),(0.700,0.000),(0.450,0.000),(0.200,0.150),(0.050,0.450),(0.000,0.900),
           (0.050,1.350),(0.200,1.650),(0.450,1.900),(0.700,2.000),(0.900,1.950),(1.000,1.900)]],
    'D': [[(0.000,0.000),(0.000,2.000),(0.550,2.000),(0.800,1.700),(0.950,1.250),(0.950,0.750),(0.800,0.300),
           (0.550,0.000),(0.000,0.000)]],
    'E': [[(0.000,0.000),(0.000,2.000),(0.850,2.000)],[(0.000,1.000),(0.650,1.000)],[(0.000,0.000),(0.900,0.000)]],
    'F': [[(0.000,0.000),(0.000,2.000),(0.850,2.000)],[(0.000,1.000),(0.700,1.000)],[(0.000,0.000),(0.900,0.000)]],
    'G': [[(0.900,0.100),(0.700,0.000),(0.450,0.000),(0.200,0.150),(0.050,0.450),(0.000,0.900),(0.050,1.350),
           (0.250,1.700),(0.450,1.900),(0.700,1.800),(0.850,1.550),(0.700,1.450),(0.550,1.450),(0.550,1.000),
           (0.900,1.000)]],
    'H': [[(0.000,0.000),(0.000,2.000)],[(1.000,0.000),(1.000,2.000)],[(0.000,1.000),(1.000,1.000)]],
    'I': [[(0.500,0.000),(0.200,0.000),(0.800,0.000)],[(0.500,0.000),(0.500,2.000)],[(0.200,2.000),(0.800,2.000)]],
    'J': [[(0.800,2.000),(0.800,0.300),(0.700,0.100),(0.550,0.000),(0.350,0.000),(0.200,0.100),(0.200,0.300)]],
    'K': [[(0.000,0.000),(0.000,2.000)],[(0.000,1.000),(0.700,2.000)],[(0.000,1.000),(0.850,0.000)]],
    'L': [[(0.000,0.000),(0.000,2.000),(0.000,0.000),(1.000,0.000)]],
    'M': [[(0.000,0.000),(0.000,2.000),(0.200,1.100),(0.500,1.400),(0.800,1.100),(1.000,2.000),(1.000,0.000)]],
    'N': [[(0.000,0.000),(0.000,2.000),(1.000,0.000),(1.000,2.000)]],
    'O': [[(0.500,0.000),(0.250,0.075),(0.100,0.300),(0.050,0.600),(0.050,1.400),(0.100,1.700),
           (0.250,1.925),(0.500,2.000),(0.750,1.925),(0.900,1.700),(0.950,1.400),(0.950,0.600),(0.900,0.300),
           (0.750,0.075),(0.500,0.000)]],
    'P': [[(0.000,0.000),(0.000,2.000),(0.600,2.000),(0.800,1.700),(0.700,1.350),(0.450,1.200),(0.000,1.200)]],
    'Q': [[(0.500,0.000),(0.250,0.075),(0.100,0.300),(0.050,0.600),(0.050,1.400),(0.100,1.700),
           (0.250,1.925),(0.500,2.000),(0.750,1.925),(0.900,1.700),(0.950,1.400),(0.950,0.600),
           (0.900,0.300),(0.750,0.075),(0.500,0.000),(0.700,0.200),(0.900,0.000)]],
    'R': [[(0.000,0.000),(0.000,2.000),(0.600,2.000),(0.800,1.700),(0.700,1.350),(0.450,1.200),(0.000,1.200)],
          [(0.400,1.200),(0.900,0.000)]],
    'S': [[(0.900,0.200),(0.700,0.050),(0.500,0.000),(0.250,0.075),(0.100,0.300),(0.150,0.550),(0.400,0.800),
           (0.650,1.050),(0.850,1.400),(0.800,1.700),(0.600,1.925),(0.350,2.000),(0.150,1.900),(0.300,1.650),
           (0.450,1.450),(0.300,1.250),(0.150,1.050),(0.200,0.800),(0.450,0.550),(0.700,0.300),(0.900,0.200)]],
    'T': [[(0.000,2.000),(1.000,2.000)],[(0.500,2.000),(0.500,0.000)]],
    'U': [[(0.000,2.000),(0.000,0.600),(0.150,0.250),(0.350,0.100),(0.650,0.100),(0.850,0.250),(1.000,0.600),(1.000,2.000)]],
    'V': [[(0.000,2.000),(0.330,0.400),(0.500,0.000),(0.670,0.400),(1.000,2.000)]],
    'W': [[(0.000,2.000),(0.200,0.500),(0.400,1.000),(0.500,0.200),(0.600,1.000),(0.800,0.500),(1.000,2.000)]],
    'X': [[(0.000,0.000),(0.450,1.000),(0.000,2.000)],[(1.000,0.000),(0.550,1.000),(1.000,2.000)]],
    'Y': [[(0.000,2.000),(0.450,1.100),(0.500,0.600),(0.500,0.000)],[(1.000,2.000),(0.550,1.100),(0.500,0.600)]],
    'Z': [[(0.000,2.000),(1.000,2.000),(0.000,0.000),(1.000,0.000)]],
    '1': [[(0.500,0.000),(0.500,2.000),(0.300,1.700),(0.700,1.700)]],
    '2': [[(0.100,1.800),(0.250,2.000),(0.600,2.000),(0.900,1.700),(0.900,1.300),(0.200,0.000),(1.000,0.000)]],
    '3': [[(0.100,0.100),(0.300,0.000),(0.700,0.000),(0.900,0.200),(0.700,0.450),(0.500,0.700),(0.700,0.950),
           (0.900,1.200),(0.700,1.400),(0.300,1.400),(0.100,1.300)]],
    '4': [[(0.800,0.000),(0.800,2.000),(0.200,0.800),(1.000,0.800)]],
    '5': [[(0.900,1.800),(0.700,2.000),(0.300,2.000),(0.100,1.800),(0.100,1.250),(0.400,1.050),(0.700,0.800),
           (0.700,0.350),(0.550,0.100),(0.300,0.000),(0.100,0.100)]],
    '6': [[(0.800,1.800),(0.600,2.000),(0.300,2.000),(0.100,1.700),(0.150,1.350),(0.400,1.150),(0.700,1.050),
           (0.800,0.850),(0.700,0.500),(0.450,0.300),(0.300,0.350),(0.150,0.600),(0.200,0.900)]],
    '7': [[(0.100,2.000),(0.900,2.000),(0.400,0.000)]],
    '8': [[(0.500,0.000),(0.300,0.050),(0.150,0.250),(0.150,0.600),(0.300,0.900),(0.500,1.000),(0.700,0.900),
           (0.850,0.600),(0.850,0.250),(0.700,0.050),(0.500,0.000)],[(0.500,1.000),(0.500,2.000)]],
    '9': [[(0.800,0.900),(0.700,0.600),(0.500,0.400),(0.250,0.350),(0.100,0.600),(0.150,0.900),(0.300,1.100),
           (0.550,1.250),(0.800,1.400),(0.700,1.800),(0.450,2.000),(0.300,1.800)]],
    '0': [[(0.500,0.000),(0.300,0.050),(0.150,0.300),(0.100,0.600),(0.100,1.400),(0.150,1.700),(0.300,1.950),
           (0.500,2.000),(0.700,1.950),(0.850,1.700),(0.900,1.400),(0.900,0.600),(0.850,0.300),(0.700,0.050),(0.500,0.000)]],
    ' ': [[(0.000,0.000),(1.000,0.000)]]
}

# [Math helper functions: nmea_checksum, decdeg_to_nmea, get_bearing, step_pos remain the same]
def nmea_checksum(s):
    c = 0
    for ch in s: c ^= ord(ch)
    return f"{c:02X}"

def decdeg_to_nmea(lat, lon):
    def conv(val, is_lat):
        v = abs(val); d = int(v); m = (v - d) * 60.0
        fmt = f"{d:02d}{m:07.4f}" if is_lat else f"{d:03d}{m:07.4f}"
        h = ("N" if val >= 0 else "S") if is_lat else ("E" if val >= 0 else "W")
        return fmt, h
    l_s, l_h = conv(lat, True); n_s, n_h = conv(lon, False)
    return l_s, l_h, n_s, n_h

def get_bearing(lat1, lon1, lat2, lon2):
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dl = math.radians(lon2 - lon1)
    y = math.sin(dl) * math.cos(p2)
    x = math.cos(p1)*math.sin(p2) - math.sin(p1)*math.cos(p2)*math.cos(dl)
    return (math.degrees(math.atan2(y, x)) + 360) % 360

def step_pos(lat, lon, speed, course, dt):
    dist = speed * 1852.0 * dt / 3600.0
    r_lat, r_lon = math.radians(lat), math.radians(lon)
    brg = math.radians(course); dr = dist / 6371000.0
    nl = math.asin(math.sin(r_lat)*math.cos(dr) + math.cos(r_lat)*math.sin(dr)*math.cos(brg))
    nlo = r_lon + math.atan2(math.sin(brg)*math.sin(dr)*math.cos(r_lat), math.cos(dr)-math.sin(r_lat)*math.sin(nl))
    return math.degrees(nl), ((math.degrees(nlo) + 540) % 360) - 180

# =============================
# GUI APPLICATION
# =============================
class SkywriterGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("GPS Skywriter Pro + Terminal")
        self.root.configure(bg="#1a1a1a")
        self.running = False

        # Controls
        ctrl_frame = tk.Frame(root, bg="#1a1a1a")
        ctrl_frame.pack(pady=10)

        tk.Label(ctrl_frame, text="SPOOF TEXT:", bg="#1a1a1a", fg="#00ff00", font=('Arial', 10, 'bold')).grid(row=0, column=0, padx=5)
        self.text_entry = tk.Entry(ctrl_frame, width=25, font=('Courier', 12))
        self.text_entry.grid(row=0, column=1, padx=5)
        self.text_entry.insert(0, "ABC 123")
        self.text_entry.bind("<KeyRelease>", lambda e: self.draw_preview())

        # Preview Canvas
        self.canvas = tk.Canvas(root, width=700, height=200, bg="black", highlightthickness=1, highlightbackground="#444")
        self.canvas.pack(pady=5, padx=20)

        # Buttons
        btn_frame = tk.Frame(root, bg="#1a1a1a")
        btn_frame.pack(pady=5)
        self.start_btn = tk.Button(btn_frame, text="START BROADCAST", bg="#27ae60", fg="white", width=20, command=self.run_broadcast)
        self.start_btn.grid(row=0, column=0, padx=5)
        self.stop_btn = tk.Button(btn_frame, text="STOP", bg="#c0392b", fg="white", width=10, state="disabled", command=self.stop_broadcast)
        self.stop_btn.grid(row=0, column=1, padx=5)

        # Terminal Output
        tk.Label(root, text="PROGRAM CONSOLE:", bg="#1a1a1a", fg="gray", font=('Arial', 8)).pack(anchor="w", padx=20)
        self.terminal = scrolledtext.ScrolledText(root, width=85, height=10, bg="#000", fg="#00ff00", font=('Courier', 9))
        self.terminal.pack(pady=10, padx=20)

        self.draw_preview()
        self.log("System Ready. Waiting for input...")

    def log(self, msg):
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.terminal.insert(tk.END, f"[{timestamp}] {msg}\n")
        self.terminal.see(tk.END)

    def draw_preview(self):
        self.canvas.delete("all")
        text = self.text_entry.get().upper()
        draw_scale = 35; pad_x, pad_y = 30, 40; cursor_x = 0
        for char in text:
            if char in FONT:
                for segment in FONT[char]:
                    pts = []
                    for x, y in segment:
                        px = pad_x + (x + cursor_x) * draw_scale
                        py = (200 - pad_y) - (y * draw_scale)
                        pts.append((px, py))
                    if len(pts) > 1: self.canvas.create_line(pts, fill="#00ffff", width=2)
                    for px, py in pts: self.canvas.create_oval(px-2, py-2, px+2, py+2, fill="red")
            # CHANGED: Exact spacing of 1.0 ensures letters touch perfectly
            cursor_x += 1.0

    def stop_broadcast(self):
        self.running = False
        self.log("!!! STOP SIGNAL RECEIVED !!!")

    def run_broadcast(self):
        if self.running: return
        self.running = True
        self.start_btn.config(state="disabled")
        self.stop_btn.config(state="normal")
        threading.Thread(target=self.broadcast_thread, args=(self.text_entry.get(),), daemon=True).start()

    def broadcast_thread(self, text):
        try:
            sock = conf.L3socket(iface=INTERFACE)
            self.log(f"Socket opened on {INTERFACE}")
        except Exception as e:
            self.log(f"CRITICAL ERROR: {e}")
            self.running = False
            self.root.after(0, lambda: self.start_btn.config(state="normal"))
            return

        self.log(f"Starting Spoof for: {text}")
        start_lat = BASE_LAT + (OFFSET_N_FT / 364000.0)
        start_lon = BASE_LON
        curr_lat, curr_lon = BASE_LAT, BASE_LON
        dt = 1.0 / UPDATE_HZ

        # Process Waypoints
        cursor_x = 0
        for char_idx, char in enumerate(text.upper()):
            if not self.running: break
            if char not in FONT: 
                # CHANGED: Exact spacing of 1.0 ensures letters touch perfectly
                cursor_x += 1.0
                continue
            
            self.log(f"Drawing Character: {char} ({char_idx+1}/{len(text)})")
            for seg_idx, segment in enumerate(FONT[char]):
                if not self.running: break
                for pt_idx, (x, y) in enumerate(segment):
                    if not self.running: break
                    target_lat = start_lat + (y * SCALE_FACTOR)
                    target_lon = start_lon + ((x + cursor_x) * SCALE_FACTOR)
                    
                    self.log(f"  -> Moving to Node {pt_idx+1} of Stroke {seg_idx+1}")
                    
                    while self.running:
                        dist = math.sqrt((target_lat - curr_lat)**2 + (target_lon - curr_lon)**2)
                        if dist < (SCALE_FACTOR * 0.05): break

                        course = get_bearing(curr_lat, curr_lon, target_lat, target_lon)
                        l_s, l_h, n_s, n_h = decdeg_to_nmea(curr_lat, curr_lon)
                        t_str = datetime.now(timezone.utc).strftime("%H%M%S")
                        d_str = datetime.now(timezone.utc).strftime("%d%m%y")

                        gga = f"GPGGA,{t_str},{l_s},{l_h},{n_s},{n_h},1,08,1.0,5.0,M,0.0,M,,"
                        rmc = f"GPRMC,{t_str},A,{l_s},{l_h},{n_s},{n_h},{SPEED_KNOTS:.1f},{course:.1f},{d_str},,,"
                        payload = f"${gga}*{nmea_checksum(gga)}\r\n${rmc}*{nmea_checksum(rmc)}\r\n"

                        sock.send(IP(src=SRC_IP, dst=DEST_IP)/UDP(sport=SRC_PORT, dport=DEST_PORT)/Raw(load=payload))
                        curr_lat, curr_lon = step_pos(curr_lat, curr_lon, SPEED_KNOTS, course, dt)
                        time.sleep(dt)
            # CHANGED: Exact spacing of 1.0 ensures letters touch perfectly
            cursor_x += 1.0

        self.log("Sequence Complete.")
        self.running = False
        self.root.after(0, lambda: [self.start_btn.config(state="normal"), self.stop_btn.config(state="disabled")])

if __name__ == "__main__":
    root = tk.Tk()
    app = SkywriterGUI(root)
    root.mainloop()
