#!/usr/bin/env python3
"""SCADA-style web dashboard: reads Modbus registers and shows a live gauge."""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from pymodbus.client import ModbusTcpClient

MODBUS_HOST = "127.0.0.1"   # the Modbus server runs on this same Pi
WEB_PORT = 8000
STATUS = ["NORMAL", "WARNING", "ALARM"]
client = ModbusTcpClient(MODBUS_HOST, port=502)

PAGE = """<!DOCTYPE html><html><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Machine Health Monitor</title><style>
body{font-family:system-ui,Arial,sans-serif;background:#0f1115;color:#e6e6e6;
text-align:center;margin:0;padding:30px}
h1{font-weight:500;font-size:22px}.card{max-width:480px;margin:20px auto;
background:#181b22;border:1px solid #262a33;border-radius:16px;padding:26px}
.rms{font-size:52px;font-weight:600;margin:6px 0}
.unit{font-size:18px;color:#9aa0aa}
.bar{height:18px;background:#262a33;border-radius:9px;overflow:hidden;margin:18px 0}
.fill{height:100%;width:0;background:#3ba55d;transition:width .3s,background .3s}
.pill{display:inline-block;font-size:22px;font-weight:600;padding:8px 26px;
border-radius:999px;margin-top:6px}
.temp{color:#9aa0aa;margin-top:16px;font-size:16px}</style></head><body>
<h1>Industrial Machine Health Monitor</h1>
<div class="card">
<div class="rms"><span id="rms">--</span> <span class="unit">g RMS</span></div>
<div class="bar"><div class="fill" id="fill"></div></div>
<div class="pill" id="pill">--</div>
<div class="temp">Temperature: <span id="temp">--</span> &deg;C &nbsp;|&nbsp;
Alarm at <span id="alarm">--</span> g</div>
</div>
<script>
const COLORS={NORMAL:"#3ba55d",WARNING:"#e0a106",ALARM:"#e23b3b"};
async function tick(){
 try{
  const r=await fetch("/data");const d=await r.json();
  document.getElementById("rms").textContent=d.rms.toFixed(4);
  document.getElementById("temp").textContent=d.temp.toFixed(1);
  document.getElementById("alarm").textContent=d.alarm.toFixed(4);
  const pill=document.getElementById("pill");
  pill.textContent=d.status;pill.style.background=COLORS[d.status]||"#555";
  const pct=Math.min(100,(d.rms/d.alarm)*100);
  const f=document.getElementById("fill");
  f.style.width=pct+"%";f.style.background=COLORS[d.status]||"#555";
 }catch(e){document.getElementById("pill").textContent="NO LINK";}
}
setInterval(tick,1000);tick();
</script></body></html>"""


def read_regs():
    if not client.is_socket_open():
        client.connect()
    rr = client.read_holding_registers(address=0, count=4)
    if rr.isError():
        return None
    return {
        "rms": rr.registers[0] / 10000.0,
        "status": STATUS[rr.registers[1]] if rr.registers[1] < 3 else "?",
        "temp": rr.registers[2] / 10.0,
        "alarm": rr.registers[3] / 10000.0,
    }


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/data":
            data = read_regs()
            body = json.dumps(data or {}).encode()
            self.send_response(200 if data else 503)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(body)
        else:
            self.send_response(200)
            self.send_header("Content-Type", "text/html")
            self.end_headers()
            self.wfile.write(PAGE.encode())

    def log_message(self, *args):
        pass


def main():
    print(f"Dashboard running on port {WEB_PORT}. Open http://<pi-ip>:{WEB_PORT}")
    HTTPServer(("0.0.0.0", WEB_PORT), Handler).serve_forever()


if __name__ == "__main__":
    main()
