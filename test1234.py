# import sys
# import json

# def main():
#     input_data = sys.stdin.read()
#     data = json.loads(input_data)
#     print(f"Received JSON data: {data}")

# if __name__ == "__main__":
#     main()

# print("test")
# return "test"

import json
import sys
# รับข้อมูล JSON จาก Node-RED
data = json.loads(sys.argv[1])
# ประมวลผลข้อมูล
result = {
"message": "Hello from Python",
"data_received": data
}
# ส่งผลลัพธ์กลับไปยัง Node-RED
print(json.dumps(result))