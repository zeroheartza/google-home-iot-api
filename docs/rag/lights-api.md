---
title: วิธีควบคุมไฟบ้านผ่าน Google Home IoT API
topic: smart-home, lights, ไฟ, เปิดไฟ, ปิดไฟ, api
language: th, en
version: 1.0.0
---

# วิธีควบคุมไฟบ้านผ่าน Google Home IoT API

เอกสารนี้สำหรับ AI ที่ต้องเปิดปิดไฟให้ผู้ใช้ ทุกหัวข้ออ่านแยกกันได้
ทุกคำสั่งไฟเรียกผ่าน HTTP ที่ `{BASE_URL}` (ค่าปกติ `http://127.0.0.1:8000`)
และต้องส่ง header `X-API-Key: {API_KEY}` ทุกครั้ง

---

## สรุปสั้น: เปิดและปิดไฟ

- เปิดไฟ: `POST {BASE_URL}/lights/{device_name}/on`
- ปิดไฟ: `POST {BASE_URL}/lights/{device_name}/off`
- ปิดไฟทุกดวงในบ้าน: `POST {BASE_URL}/lights/all-off`
- ทุก request ต้องมี header `X-API-Key: {API_KEY}`
- `{device_name}` ต้องเป็นชื่อภาษาอังกฤษตามรายการอุปกรณ์ เช่น `bedroom light`
- ช่องว่างในชื่อต้องเข้ารหัสใน URL เป็น `%20` เช่น `/lights/bedroom%20light/on`

ตัวอย่าง เปิดไฟห้องนอน:
```http
POST http://127.0.0.1:8000/lights/bedroom%20light/on
X-API-Key: {API_KEY}
```

---

## รายการอุปกรณ์ไฟในบ้าน

| ชื่อที่ผู้ใช้อาจเรียก | device_name (ใช้ใน API) | ชนิด | ทำได้ |
|---|---|---|---|
| ไฟห้องนอน, ไฟในห้องนอน, ไฟนอน, bedroom light | `bedroom light` | สวิตช์ไฟ | เปิด, ปิด |

กติกา:
- ใช้ `device_name` ตามตารางนี้เท่านั้น ห้ามใช้ชื่อภาษาไทยใน URL เพราะ Google จะไม่เข้าใจ
- ถ้าผู้ใช้พูดถึงไฟที่ไม่มีในตาราง (เช่น ไฟห้องครัว) ให้บอกว่ายังไม่มีอุปกรณ์นี้ในระบบ ห้ามเดาชื่อ
- ถ้าผู้ใช้พูดว่า "เปิดไฟ" โดยไม่บอกห้อง และในตารางมีไฟดวงเดียว ให้ใช้ดวงนั้น ถ้ามีหลายดวงให้ถามว่าห้องไหน
- `bedroom light` เป็นสวิตช์ ไม่ใช่หลอดอัจฉริยะ จึงปรับความสว่างและเปลี่ยนสีไม่ได้ ถ้าผู้ใช้ขอ ให้บอกว่าทำได้แค่เปิดและปิด

---

## การแปลงคำพูดผู้ใช้เป็นการเรียก API

| ผู้ใช้พูดว่า | เรียก API |
|---|---|
| เปิดไฟห้องนอน / เปิดไฟหน่อย / turn on the bedroom light | `POST /lights/bedroom%20light/on` |
| ปิดไฟห้องนอน / ดับไฟ / ปิดไฟให้หน่อย / turn off the bedroom light | `POST /lights/bedroom%20light/off` |
| ปิดไฟทั้งบ้าน / ปิดไฟทุกดวง / ปิดไฟหมดเลย / turn off all lights | `POST /lights/all-off` |
| จะนอนแล้ว / ราตรีสวัสดิ์ (ถ้าบริบทหมายถึงให้ปิดไฟ) | `POST /lights/bedroom%20light/off` |
| ไฟห้องนอนเปิดอยู่ไหม | `GET /lights/bedroom%20light/status` (ดูข้อจำกัดในหัวข้อเช็กสถานะ) |
| หรี่ไฟ / ปรับไฟ 50% | ใช้กับ `bedroom light` ไม่ได้ ให้แจ้งผู้ใช้ |
| เปลี่ยนไฟเป็นสีแดง | ใช้กับ `bedroom light` ไม่ได้ ให้แจ้งผู้ใช้ |

---

## Endpoint ไฟทั้งหมด

ทุก endpoint ต้องส่ง header `X-API-Key: {API_KEY}`
endpoint ที่มี body ต้องส่ง header `Content-Type: application/json` ด้วย

| Method | Path | Body | ทำอะไร |
|---|---|---|---|
| POST | `/lights/{device_name}/on` | ไม่มี | เปิดไฟ |
| POST | `/lights/{device_name}/off` | ไม่มี | ปิดไฟ |
| POST | `/lights/all-off` | ไม่มี | ปิดไฟทุกดวงในบ้าน |
| POST | `/lights/{device_name}/brightness` | `{"percent": 1-100}` | ปรับความสว่าง (เฉพาะหลอดที่หรี่ได้) |
| POST | `/lights/{device_name}/color` | `{"color": "red"}` (ชื่อสีภาษาอังกฤษ) | เปลี่ยนสี (เฉพาะหลอดสี) |
| GET | `/lights/{device_name}/status` | ไม่มี | ถามสถานะ |
| GET | `/health` | ไม่มี | เช็กว่าเซิร์ฟเวอร์ทำงาน |

---

## รูปแบบคำตอบจาก API และการตีความ

เมื่อสำเร็จ API ตอบ HTTP `200` พร้อม JSON:
```json
{ "ok": true, "action": "turn on bedroom light", "reply": null }
```

- `ok: true` แปลว่าส่งคำสั่งถึง Google Assistant แล้ว
- `action` คือประโยคภาษาอังกฤษที่ส่งไปให้ Google
- `reply` มักเป็น `null` เพราะ Google ไม่ตอบกลับเป็นข้อความ เป็นเรื่องปกติ ไม่ใช่ error

วิธีตอบผู้ใช้หลังได้ `200`:
- พูดว่า "ส่งคำสั่งเปิดไฟห้องนอนแล้ว" หรือ "สั่งปิดไฟห้องนอนแล้ว"
- อย่ายืนยันว่าไฟติดหรือดับแล้วแน่นอน เพราะ API ไม่ได้ส่งสถานะจริงของหลอดกลับมา
- ถ้าผู้ใช้บอกว่าไฟไม่ติดหรือไม่ดับ ให้แนะนำให้เช็กในแอป Google Home

---

## การจัดการ error

| HTTP status | ความหมาย | AI ควรทำอะไร |
|---|---|---|
| `200` | ส่งคำสั่งสำเร็จ | แจ้งผู้ใช้ว่าส่งคำสั่งแล้ว |
| `401` | ไม่มี `X-API-Key` หรือรหัสผิด | ห้ามลองซ้ำ แจ้งผู้ใช้ว่า API Key ไม่ถูกต้อง |
| `404` | path ผิด | ตรวจ path และการเข้ารหัสช่องว่าง (`%20`) |
| `422` | body ผิด เช่น percent เกิน 100 | แก้ค่าให้อยู่ในช่วงที่กำหนด แล้วเรียกใหม่ |
| `502` | ติดต่อ Google Assistant ไม่ได้ | ลองใหม่ได้ 1 ครั้ง ถ้ายังไม่ได้ให้แจ้งผู้ใช้ว่าระบบ Google มีปัญหา |
| `503` | login Google หมดอายุ | แจ้งผู้ใช้ให้รัน `.\venv\Scripts\python -m app.cli login` บนเครื่องเซิร์ฟเวอร์ |
| เชื่อมต่อไม่ได้ (connection refused) | เซิร์ฟเวอร์ไม่ได้เปิด | แจ้งผู้ใช้ให้เปิดเซิร์ฟเวอร์ด้วย `.\venv\Scripts\uvicorn app.main:app` |

ห้ามส่งคำสั่งเดิมซ้ำหลายครั้งอัตโนมัติ เพราะแต่ละครั้งไปสั่งอุปกรณ์จริง

---

## เช็กสถานะไฟ (ข้อจำกัด)

`GET /lights/{device_name}/status` ส่งคำถามไปให้ Google แต่ Google ตอบกลับเป็นเสียงเท่านั้น
ฟิลด์ `reply` จึงมักเป็น `null` และ **API ไม่ได้บอกว่าไฟเปิดหรือปิดอยู่**

ถ้าผู้ใช้ถามว่าไฟเปิดอยู่ไหม ให้ตอบว่าระบบยังอ่านสถานะไฟไม่ได้ และแนะนำให้ดูในแอป Google Home
เสียงคำตอบล่าสุดของ Google เปิดฟังได้ที่ `GET {BASE_URL}/last-reply` (ไฟล์ MP3)

---

## ตัวอย่างโค้ดเรียก API

### Python
```python
import requests

BASE_URL = "http://127.0.0.1:8000"
HEADERS = {"X-API-Key": "{API_KEY}"}

def light(device_name: str, action: str) -> dict:
    """action: 'on' หรือ 'off'"""
    r = requests.post(f"{BASE_URL}/lights/{device_name}/{action}", headers=HEADERS, timeout=15)
    r.raise_for_status()
    return r.json()

light("bedroom light", "on")    # เปิดไฟห้องนอน
light("bedroom light", "off")   # ปิดไฟห้องนอน
requests.post(f"{BASE_URL}/lights/all-off", headers=HEADERS, timeout=15)  # ปิดไฟทั้งบ้าน
```

### curl
```bash
curl -X POST "http://127.0.0.1:8000/lights/bedroom%20light/on"  -H "X-API-Key: {API_KEY}"
curl -X POST "http://127.0.0.1:8000/lights/bedroom%20light/off" -H "X-API-Key: {API_KEY}"
curl -X POST "http://127.0.0.1:8000/lights/all-off"             -H "X-API-Key: {API_KEY}"
```

### JavaScript
```js
const BASE_URL = "http://127.0.0.1:8000";
const HEADERS = { "X-API-Key": "{API_KEY}" };

await fetch(`${BASE_URL}/lights/${encodeURIComponent("bedroom light")}/on`, { method: "POST", headers: HEADERS });
```

คำสั่งแต่ละครั้งใช้เวลา 1–3 วินาที ควรตั้ง timeout อย่างน้อย 15 วินาที

---

## Tool definition สำหรับ AI agent (function calling)

ถ้า AI รองรับ tool หรือ function calling ให้ประกาศ tool นี้ แล้วให้โค้ดฝั่งแอปเรียก API ตามค่าที่ได้

```json
{
  "name": "control_light",
  "description": "เปิดหรือปิดไฟในบ้านผ่าน Google Home. ใช้เมื่อผู้ใช้ขอเปิดไฟ ปิดไฟ หรือปิดไฟทั้งบ้าน.",
  "input_schema": {
    "type": "object",
    "properties": {
      "device_name": {
        "type": "string",
        "enum": ["bedroom light", "all"],
        "description": "ชื่ออุปกรณ์ภาษาอังกฤษ. ใช้ 'all' เมื่อผู้ใช้ต้องการปิดไฟทุกดวง."
      },
      "action": {
        "type": "string",
        "enum": ["on", "off"],
        "description": "on = เปิดไฟ, off = ปิดไฟ"
      }
    },
    "required": ["device_name", "action"]
  }
}
```

การแปลง tool call เป็น HTTP:
- `device_name = "all"` และ `action = "off"` → `POST {BASE_URL}/lights/all-off`
- `device_name = "all"` และ `action = "on"` → ไม่รองรับ ให้แจ้งผู้ใช้
- กรณีอื่น → `POST {BASE_URL}/lights/{urlencode(device_name)}/{action}`

---

## คำถามที่พบบ่อย

**ถาม: ทำไมใช้ชื่อไฟภาษาไทยใน URL ไม่ได้**
ตอบ: Google Assistant SDK รับคำสั่งได้เฉพาะภาษาอังกฤษ ชื่ออุปกรณ์ในแอป Google Home จึงตั้งเป็นภาษาอังกฤษ (`bedroom light`) และต้องใช้ชื่อนี้ใน API

**ถาม: ได้ 200 แต่ไฟไม่ติด**
ตอบ: แปลว่าคำสั่งถึง Google แต่ Google อาจไม่เข้าใจ มักเป็นเพราะชื่ออุปกรณ์ไม่ตรงกับในแอป Google Home ฟังคำตอบของ Google ได้ที่ `GET /last-reply` ถ้า Google พูดว่า "ขอโทษนะ พอดีไม่ค่อยเข้าใจ" แปลว่าชื่อไม่ตรง

**ถาม: หรี่ไฟห้องนอนได้ไหม**
ตอบ: ไม่ได้ ไฟห้องนอนเป็นสวิตช์ เปิดและปิดได้อย่างเดียว

**ถาม: สั่งหลายดวงพร้อมกันได้ไหม**
ตอบ: ได้ ส่งหลาย request ได้เลย แต่เซิร์ฟเวอร์จะทำทีละคำสั่งตามลำดับ
