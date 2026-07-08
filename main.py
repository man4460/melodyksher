from ksher.ksher_pay_sdk import KsherPay
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import mysql.connector
import os

# รันโปรเจค แบบที่ 1
# fastapi dev main.py --host 0.0.0.0 --port 4740
# รันโปรเจค แบบที่ 2
# python -m uvicorn main:app --host 0.0.0.0 --port 4740
# โหลด .env ถ้ามี (pip install python-dotenv)
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

# run the system : fastapi dev main.py

BASE_PATH = os.path.dirname(os.path.abspath(__file__))
# โฟลเดอร์เก็บไฟล์ Private Key: ใช้ KSHER_KEYS_DIR ใน .env ได้ (ถ้าไม่ตั้ง = ใช้โฟลเดอร์โปรเจค)
KEYS_DIR = os.path.abspath(os.getenv("KSHER_KEYS_DIR", BASE_PATH))
PUBKEY = os.path.join(BASE_PATH, "ksher", "ksher_pubkey.pem")

# เพิ่ม mch ใหม่: ใส่บรรทัดด้านล่าง แล้ววางไฟล์ MchXXXXX_PrivateKey.pem ใน KEYS_DIR (หรือโฟลเดอร์โปรเจค)
# รูปแบบ: gid: ("appid จาก Ksher", "ชื่อร้าน/หมายเหตุ"),
# ตัวอย่าง: 54: ("mch49000", "ร้านใหม่"),
MERCHANTS = {
    0: ("mch41182", "melody"),  # melody
    1: ("mch41182", "melody"),
    2: ("mch41182", "melody"),
    31: ("mch43105", "An An"),
    39: ("mch43625", "An An"),
    47: ("mch46043", "JJ"),
    49: ("mch41182", "melody"),  # Wal
    50: ("mch47544", "PJ"),
    51: ("mch47665", "Tawan"),
    52: ("mch48477", "monkey"),
    53: ("mch48412", "shark"),
    # เพิ่มตรงนี้ เช่น 54: ("mch49000", "ร้านใหม่"),
}


def get_db_connection():
    """เชื่อมต่อ DB โดยอ่านจากตัวแปรสภาพแวดล้อม (เช่น .env): DB_HOST, DB_USER, DB_PASSWORD, DB_NAME"""
    cnx = mysql.connector.connect(
        host=os.getenv("DB_HOST", "localhost"),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", ""),
        database=os.getenv("DB_NAME", "melody"),
    )
    return cnx

app = FastAPI()

class postQr(BaseModel):
    mch_order_no: str
    device_id: str
    product: str
    total_fee: str
    attach:str
    # operator_id:str

@app.post('/postqr')
def create_postqr(postqr: postQr):
    try:
        gid = int(postqr.attach)
    except (ValueError, TypeError):
        raise HTTPException(status_code=400, detail="Invalid attach (gid)")
    merchant = MERCHANTS.get(gid)
    if not merchant:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported merchant gid: {gid}",
        )
    appid, name = merchant
    # private key path: Mch41182_PrivateKey.pem (capital M from mch41182)
    key_name = appid.replace("mch", "Mch", 1) + "_PrivateKey.pem"
    privatekey = os.path.join(KEYS_DIR, key_name)
    if not os.path.isfile(privatekey):
        raise HTTPException(
            status_code=500,
            detail=f"Merchant key not found: {key_name}",
        )
    postdata = {
        "mch_order_no": postqr.mch_order_no,
        "device_id": postqr.device_id,
        "product": postqr.product,
        "total_fee": postqr.total_fee,
        "attach": postqr.attach,
        "fee_type": "THB",
        "channel": "promptpay",
        "notify_url": "http://mawell.thddns.net:4740/ksher",
    }
    payment_handle = KsherPay(appid, privatekey, PUBKEY)
    resp = payment_handle.native_pay(postdata)
    return resp

@app.get('/esp')
def get_data():
    cnx = get_db_connection()
    cursor = cnx.cursor()
    query = "SELECT * FROM melody.esp"
    cursor.execute(query)
    rows = cursor.fetchall()
    cursor.close()
    cnx.close()
    
    data = []
    for row in rows:
        data.append({
            "id" : row[0],
            "idUser" : row[1],
            "idSharepoint" : row[2],
            "noserial" : row[3],
            "status" : row[4]
        })
    return data

@app.get('/')
def read_root():
    return {"message":"hello melody"}
    
