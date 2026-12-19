# Google Home IoT API

REST API สำหรับควบคุมไฟและแอร์ที่เชื่อมกับ Google Home
API จะส่งคำสั่งภาษาอังกฤษไปที่ Google Assistant เหมือนพูดสั่งด้วยเสียง

ต้องตั้งค่า `credentials\client_secret.json` และล็อกอินครั้งแรกให้เสร็จก่อน (ดู [README.md](README.md))

---

## เริ่มเซิร์ฟเวอร์

### ด้วย Docker (แนะนำ)
```powershell
cd D:\iot
docker compose up -d --build
```
ใช้ได้ที่ `http://127.0.0.1:8000` ถ้าจะให้อุปกรณ์อื่นใน Wi-Fi เรียกได้ ให้แก้ port ใน `docker-compose.yml` เป็น `"8000:8000"` (ดู [README.md](README.md))

### แบบไม่ใช้ Docker
```powershell
cd D:\iot
.\venv\Scripts\uvicorn app.main:app --reload
```

| ใช้จาก | คำสั่ง | URL |
|---|---|---|
| เครื่องนี้เท่านั้น | `.\venv\Scripts\uvicorn app.main:app` | `http://127.0.0.1:8000` |
| อุปกรณ์อื่นใน Wi-Fi เดียวกัน (มือถือ, ESP32, ...) | `.\venv\Scripts\uvicorn app.main:app --host 0.0.0.0` | `http://<IP เครื่องนี้>:8000` |
| เปลี่ยนพอร์ต | `.\venv\Scripts\uvicorn app.main:app --port 9000` | |

`--reload` ใช้ตอนแก้โค้ด เซิร์ฟเวอร์จะรีสตาร์ตเองเมื่อบันทึกไฟล์

ดู IP เครื่องนี้ด้วยคำสั่ง `ipconfig` (บรรทัด IPv4 Address)
ถ้าเปิดให้เครื่องอื่นเรียก ต้องกดอนุญาต Python ใน Windows Firewall

### หน้าทดลองยิง API
เปิด **http://127.0.0.1:8000/docs** ในเบราว์เซอร์ จะมีปุ่ม "Try it out" ให้ทดลองทุกคำสั่งได้เลยโดยไม่ต้องเขียนโค้ด

### ตั้งรหัส API Key (แนะนำเมื่อใช้ `--host 0.0.0.0`)

ถ้าไม่ตั้ง ใครก็ตามที่อยู่ใน Wi-Fi เดียวกันจะสั่งไฟและแอร์ได้

คัดลอก `.env.example` เป็น `.env` แล้วใส่รหัส:
```
IOT_API_KEY=ตั้งรหัสยาวๆ ที่เดายาก
```
หรือตั้งเป็นตัวแปรชั่วคราวใน PowerShell:
```powershell
$env:IOT_API_KEY = "ตั้งรหัสยาวๆ ที่เดายาก"
.\venv\Scripts\uvicorn app.main:app --host 0.0.0.0
```

เมื่อตั้งแล้ว ทุก request ต้องส่ง header `X-API-Key: <รหัส>` ไม่อย่างนั้นจะได้ `401`

---

## รายการ Endpoint

`{name}` คือชื่ออุปกรณ์ในแอป Google Home เช่น `bedroom light`, `bedroom ac`
ช่องว่างในชื่อให้เขียนเป็น `%20` เช่น `/lights/bedroom%20light/on` (curl, Python requests และเบราว์เซอร์แปลงให้เองได้)

### ทั่วไป

| Method | Path | Body | คำอธิบาย |
|---|---|---|---|
| GET | `/health` | - | เช็กว่าเซิร์ฟเวอร์ทำงานอยู่ |
| POST | `/command` | `{"text": "turn on bedroom light"}` | ส่งคำสั่งภาษาอังกฤษอะไรก็ได้ |
| GET | `/last-reply` | - | ไฟล์เสียง MP3 ที่ Google ตอบคำสั่งล่าสุด |

### ไฟ

| Method | Path | Body | คำอธิบาย |
|---|---|---|---|
| POST | `/lights/{name}/on` | - | เปิดไฟ |
| POST | `/lights/{name}/off` | - | ปิดไฟ |
| POST | `/lights/{name}/brightness` | `{"percent": 50}` (1–100) | ปรับความสว่าง* |
| POST | `/lights/{name}/color` | `{"color": "red"}` | เปลี่ยนสี* |
| GET | `/lights/{name}/status` | - | ถามสถานะ |
| POST | `/lights/all-off` | - | ปิดไฟทุกดวง |

\* ใช้ได้เฉพาะหลอดที่รองรับ ถ้าเป็นสวิตช์ไฟธรรมดาจะทำได้แค่เปิดและปิด

### แอร์

| Method | Path | Body | คำอธิบาย |
|---|---|---|---|
| POST | `/ac/{name}/on` | - | เปิดแอร์ |
| POST | `/ac/{name}/off` | - | ปิดแอร์ |
| POST | `/ac/{name}/temperature` | `{"degrees": 25}` (16–30) | ตั้งอุณหภูมิ |
| POST | `/ac/{name}/mode` | `{"mode": "cool"}` | ตั้งโหมด: `cool`, `heat`, `dry`, `fan`, `auto` |
| POST | `/ac/{name}/up` | - | เพิ่ม 1 องศา |
| POST | `/ac/{name}/down` | - | ลด 1 องศา |
| GET | `/ac/{name}/status` | - | ถามสถานะ |

---

## ผลลัพธ์ที่ได้กลับมา

สำเร็จ (`200`):
```json
{ "ok": true, "action": "turn on bedroom light", "reply": null }
```

`reply` มักเป็น `null` เพราะ Google ไม่ตอบกลับเป็นข้อความ
ถ้าอยากรู้ว่า Google ตอบอะไร ให้เปิด `GET /last-reply` ซึ่งเป็นไฟล์เสียง
ถ้า Google พูดว่า "ขอโทษนะ พอดีไม่ค่อยเข้าใจ" แปลว่าชื่ออุปกรณ์ไม่ตรงกับในแอป

| รหัส | ความหมาย |
|---|---|
| `200` | ส่งคำสั่งถึง Google แล้ว |
| `401` | ไม่ได้ส่ง `X-API-Key` หรือรหัสผิด |
| `422` | ข้อมูลใน body ผิด เช่น อุณหภูมิเกิน 30 หรือโหมดไม่ถูกต้อง |
| `502` | ติดต่อ Google Assistant ไม่ได้ (เช่น เน็ตหลุด) |
| `503` | ยังไม่ได้ล็อกอิน หรือ login หมดอายุ ให้รัน `.\venv\Scripts\python -m app.cli login` |

---

## ตัวอย่างการเรียกใช้

### PowerShell
```powershell
Invoke-RestMethod -Method Post "http://127.0.0.1:8000/lights/bedroom%20light/on"

Invoke-RestMethod -Method Post "http://127.0.0.1:8000/ac/bedroom%20ac/temperature" `
  -ContentType "application/json" -Body '{"degrees": 25}'

# เมื่อตั้ง API Key
Invoke-RestMethod -Method Post "http://127.0.0.1:8000/ac/bedroom%20ac/off" `
  -Headers @{ "X-API-Key" = "รหัสของคุณ" }
```

### curl
```bash
curl -X POST "http://127.0.0.1:8000/lights/bedroom%20light/off"

curl -X POST "http://127.0.0.1:8000/ac/bedroom%20ac/mode" \
  -H "Content-Type: application/json" \
  -d '{"mode": "cool"}'

# บันทึกเสียงตอบกลับล่าสุด
curl -o reply.mp3 "http://127.0.0.1:8000/last-reply"
```

### Python
```python
import requests

BASE = "http://127.0.0.1:8000"
HEADERS = {"X-API-Key": "รหัสของคุณ"}   # ถ้าไม่ได้ตั้ง API Key ใช้ {}

requests.post(f"{BASE}/lights/bedroom light/on", headers=HEADERS)
requests.post(f"{BASE}/ac/bedroom ac/temperature", json={"degrees": 25}, headers=HEADERS)
r = requests.post(f"{BASE}/ac/bedroom ac/mode", json={"mode": "cool"}, headers=HEADERS)
print(r.status_code, r.json())
```

### JavaScript (เว็บหรือ Node.js)
```js
const BASE = "http://127.0.0.1:8000";

await fetch(`${BASE}/lights/${encodeURIComponent("bedroom light")}/on`, { method: "POST" });

await fetch(`${BASE}/ac/${encodeURIComponent("bedroom ac")}/temperature`, {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({ degrees: 25 }),
});
```

### ESP32 / Arduino
```cpp
#include <WiFi.h>
#include <HTTPClient.h>

void acOn() {
  HTTPClient http;
  http.begin("http://192.168.1.50:8000/ac/bedroom%20ac/on");  // IP เครื่องที่รันเซิร์ฟเวอร์
  http.addHeader("X-API-Key", "รหัสของคุณ");
  int code = http.POST("");
  http.end();
}
```

---

## ข้อจำกัด

- สั่งได้เฉพาะภาษาอังกฤษ เพราะ Assistant SDK ไม่รองรับภาษาไทย ชื่ออุปกรณ์ในแอปจึงต้องเป็นภาษาอังกฤษด้วย
- คำสั่งแต่ละครั้งใช้เวลา 1–3 วินาที และเซิร์ฟเวอร์ทำทีละคำสั่ง ถ้าส่งหลายคำสั่งพร้อมกันจะเข้าคิวรอ
- `status` ไม่ได้คืนค่าสถานะเป็นข้อมูล Google ตอบเป็นเสียง ให้ฟังจาก `/last-reply`
- Google อาจปิด Assistant SDK ในอนาคต เพราะกำลังเปลี่ยนไปใช้ Gemini
