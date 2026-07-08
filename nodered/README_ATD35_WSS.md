# Node-RED — ATD35 WSS QR (import guide)

## ไฟล์ import

`ATD35_WSS_QR_import.json`

## ขั้นตอน

### 1) Import

1. เปิด Node-RED → เมนู **≡** → **Import** → **select a file**
2. เลือก `ATD35_WSS_QR_import.json`
3. กด **Import** → **Open "ATD35 WSS QR" tab**

### 2) ตั้งค่า MySQL

1. ดับเบิลคลิก node **qrdb INSERT**
2. เลือก database config **melodyqr** (หรือสร้างให้ตรงกับ tab Ksher เดิม — host/user/pass เดียวกัน)
3. ถ้ามี config เดิม `e21128491a75b16a` อยู่แล้ว ให้เปลี่ยน node ให้ใช้ config นั้นแทน

### 3) ตั้งค่า MQTT broker WSS

1. ดับเบิลคลิก **melody-wss** (mqtt-broker config)
2. ใส่ **Username / Password** = `mawell` / `4460` (เหมือน ESP)
3. ถ้า Node-RED เวอร์ชันใหม่มีช่อง **Transport** → เลือก **wss** หรือ **ws** + TLS
4. **Path** (ถ้ามี) = `/`
5. กด **Deploy** แล้วดู status node **sentCompleteWss** ต้อง **connected** (สีเขียว)

> ถ้า WSS ไม่ต่อ: ลองเปลี่ยน Transport เป็น `ws` + TLS on, หรือดู log Node-RED

### 4) Dual publish qrsuccess (สำคัญ — tab Ksher เดิม)

ไปที่ tab **Ksher** → node **sentmqtt** (function):

**เดิม:** output ไป `sentComplete` (TCP localhost) + debug

**เพิ่ม:** ลากสาย output เดียวกันไปยัง tab **ATD35 WSS QR** → node **sentCompleteWss**

```
sentmqtt ──► sentComplete (TCP)     ← เก่า ยังอยู่
         └──► sentCompleteWss (WSS) ← ใหม่ สำหรับ ATD35 v4
```

`msg.topic` ยังเป็น `V{attach}` อยู่แล้ว — ไม่ต้องแก้ function

### 5) (ทางเลือก) Dual publish qrgen

ถ้ายังมี client ใช้ MQTT `qrgen` และต้องการตอบบน WSS ด้วย:

- tab **Ksher** → node **resp** (หลัง postqr ใน flow qrgen)
- ลากสายไป **sentGenQrWss** ใน tab ATD35 WSS QR (คู่กับ **sentGenQr** เดิม)

สำหรับ ATD35 v4 ที่ใช้ HTTP `/espqr` **ไม่จำเป็น** — ได้ QR จาก HTTP response แล้ว

### 6) FastAPI URL

node **FastAPI postqr** ชี้ `http://127.0.0.1:4740/postqr`

ถ้า FastAPI รันพอร์ตอื่น (เช่น 8000) แก้ URL ให้ตรง

### 7) Deploy

กด **Deploy** ทั้ง flow

---

## ทดสอบ endpoint ATD35

```bash
curl -X POST "http://mawell.thddns.net:4740/espqr" \
  -H "Content-Type: application/json" \
  -d "{\"mch_order_no\":\"65M000000202607081400\",\"device_id\":\"65M000000\",\"total_fee\":\"4000\",\"attach\":\"54\",\"product\":\"1\"}"
```

คาดหวัง HTTP 200:

```json
{
  "result": "SUCCESS",
  "code_url": "...",
  "device_id": "65M000000",
  "mch_order_no": "...",
  "total_fee": "4000",
  "attach": "54"
}
```

ตรวจ DB:

```sql
SELECT * FROM melodyqr.qr ORDER BY id DESC LIMIT 1;
```

---

## ทดสอบ qrsuccess บน WSS

หลังจ่าย Ksher จริง (หรือจำลอง webhook `/ksher`):

1. ดู debug **ksherComplete** ใน tab Ksher
2. ดู MQTT broker WSS ว่ามี publish ไป `V{gid}` หรือไม่
3. MelodyWebapp → Mqtt Logs (WSS) ควรเห็น inbound `V54` (หรือ gid ที่ทดสอบ) `cm=qrsuccess`

---

## URL สำหรับ ATD35 firmware

```
POST http://mawell.thddns.net:4740/espqr
```

(ใช้ path `/espqr` ไม่ชนกับ FastAPI `/postqr`)

---

## สรุปสิ่งที่ flow ใหม่ทำ

| งาน | node |
|-----|------|
| รับ HTTP จาก ATD35 | `espqr ATD35` |
| INSERT melodyqr.qr | `espqr insert + globals` → `qrdb INSERT` |
| เรียก Ksher ผ่าน FastAPI | `FastAPI postqr` |
| คืน code_url | `espqr HTTP response` |
| publish qrsuccess WSS | `sentCompleteWss` (ต่อสายจาก sentmqtt) |

## สิ่งที่ไม่เปลี่ยน

- tab **Ksher** flow เดิม (qrgen MQTT, /ksher webhook, respondMc)
- **FastAPI** `main.py`
- TCP broker `localhost:1883` / fleet เก่า
