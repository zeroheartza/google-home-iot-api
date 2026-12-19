# Google Home IoT API

ควบคุมไฟและแอร์ที่เชื่อมกับ Google Home ผ่าน REST API (FastAPI) หรือ command line
คำสั่งจะถูกส่งไปที่ Google Assistant เป็นภาษาอังกฤษ เหมือนพูดสั่งด้วยเสียง

วิธีเรียกใช้ API ทั้งหมดอยู่ใน [API.md](API.md)

## โครงสร้างโปรเจกต์

```
iot/
├── app/
│   ├── main.py             # สร้าง FastAPI app, รวม router, จัดการ error
│   ├── cli.py              # สั่งงานจาก command line และ login
│   ├── core/
│   │   ├── config.py       # ค่าตั้งค่า (อ่านจาก .env / ตัวแปร IOT_*)
│   │   └── security.py     # ตรวจ X-API-Key
│   ├── routers/            # endpoint ของ API
│   │   ├── general.py      # /health, /command, /last-reply
│   │   ├── lights.py       # /lights/...
│   │   └── ac.py           # /ac/...
│   ├── schemas/            # รูปแบบข้อมูล request/response (Pydantic)
│   │   ├── common.py
│   │   ├── lights.py
│   │   └── ac.py
│   └── services/           # logic การสั่งงาน
│       ├── assistant.py    # เชื่อมต่อ Google Assistant SDK
│       ├── lights.py       # ประโยคคำสั่งไฟ
│       └── ac.py           # ประโยคคำสั่งแอร์
├── tests/
│   └── test_api.py         # ทดสอบด้วย Google ปลอม (ไม่สั่งอุปกรณ์จริง)
├── credentials/            # client_secret.json, token.json  (ห้ามแชร์)
├── data/                   # last_reply.mp3 เสียงที่ Google ตอบล่าสุด
├── Dockerfile
├── docker-compose.yml
├── .env.example
├── requirements.txt
├── API.md
└── README.md
```

## ติดตั้ง

```powershell
cd D:\iot
python -m venv venv
.\venv\Scripts\python -m pip install -r requirements.txt
```

## ตั้งค่า Google ครั้งแรก (ทำครั้งเดียว)

1. ไปที่ https://console.cloud.google.com/ แล้วสร้าง Project ใหม่
2. เมนู **APIs & Services > Library** ค้นหา **Google Assistant API** แล้วกด Enable
3. เมนู **OAuth consent screen** เลือก **External** แล้วเพิ่มอีเมลบัญชี Google Home ใน **Test users**
4. เมนู **Credentials > Create credentials > OAuth client ID** เลือกแบบ **Desktop app**
   แล้วกด Download JSON เปลี่ยนชื่อเป็น `client_secret.json` วางไว้ใน `credentials\`
5. ล็อกอิน:
   ```powershell
   .\venv\Scripts\python -m app.cli login
   ```
   ถ้าขึ้นหน้า "Google hasn't verified this app" ให้กด Continue
   ระบบจะเก็บ token ไว้ที่ `credentials\token.json`

> ห้ามแชร์ไฟล์ในโฟลเดอร์ `credentials\` เพราะใช้แทนบัญชี Google ของคุณได้

## ตั้งชื่ออุปกรณ์ในแอป Google Home

Assistant SDK สั่งได้เฉพาะภาษาอังกฤษ ชื่ออุปกรณ์ในแอปจึงต้องเป็นภาษาอังกฤษด้วย เช่น
- ไฟห้องนอน → `bedroom light`
- แอร์ห้องนอน → `bedroom ac`

## รัน API ด้วย Docker (แนะนำ)

ต้องล็อกอิน Google ด้วย venv ให้เสร็จก่อน (ขั้นตอนด้านบน) เพราะการล็อกอินต้องเปิดเบราว์เซอร์ ซึ่งทำใน container ไม่ได้

```powershell
docker compose up -d --build     # build และเปิด (เปิดเองอัตโนมัติเมื่อ Docker เริ่มทำงาน)
docker compose logs -f           # ดู log
docker compose restart           # รีสตาร์ต (เช่น หลังแก้ .env)
docker compose down              # ปิด
docker compose up -d --build     # หลังแก้โค้ด ต้อง build ใหม่
```

- อ่าน API Key จาก `.env`
- โฟลเดอร์ `credentials\` และ `data\` ผูกเข้า container แบบ volume ไม่ได้ฝังไว้ใน image
- ปกติเรียกได้จากเครื่องนี้เท่านั้น ถ้าจะให้มือถือหรือ ESP32 เรียกได้ ให้แก้ใน `docker-compose.yml`
  จาก `"127.0.0.1:8000:8000"` เป็น `"8000:8000"` แล้วรัน `docker compose up -d`
- ถ้า login หมดอายุ ให้รัน `.\venv\Scripts\python -m app.cli login` บนเครื่องนี้ แล้วรัน `docker compose restart`

## รัน API แบบไม่ใช้ Docker

```powershell
.\venv\Scripts\uvicorn app.main:app --reload
```
แล้วเปิด http://127.0.0.1:8000/docs ดูรายละเอียดเพิ่มใน [API.md](API.md)
ห้ามเปิดพร้อมกับ Docker เพราะใช้พอร์ต 8000 เหมือนกัน

## สั่งจาก command line

```powershell
.\venv\Scripts\python -m app.cli lights on  "bedroom light"
.\venv\Scripts\python -m app.cli lights off "bedroom light"
.\venv\Scripts\python -m app.cli ac on   "bedroom ac"
.\venv\Scripts\python -m app.cli ac temp "bedroom ac" 25
.\venv\Scripts\python -m app.cli ac mode "bedroom ac" cool
.\venv\Scripts\python -m app.cli send turn off all lights
```

Google มักไม่ตอบกลับเป็นข้อความ ฟังคำตอบได้จาก `data\last_reply.mp3`
ถ้า Google พูดว่า "ขอโทษนะ พอดีไม่ค่อยเข้าใจ" แปลว่าชื่ออุปกรณ์ไม่ตรงกับในแอป

## ทดสอบ

```powershell
.\venv\Scripts\python -m pytest
```
ใช้ Google ปลอม จึงไม่มีคำสั่งไปถึงอุปกรณ์จริง
