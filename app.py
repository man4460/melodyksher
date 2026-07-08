from ksher.ksher_pay_sdk import KsherPay

appid = "mch41182"
privatekey = "C:\qrpayment\ksher_sdk_python\Mch41182_PrivateKey.pem"
pubkey = "C:\qrpayment\ksher_sdk_python\ksher\ksher_pubkey.pem"

payment_handle = KsherPay(appid, privatekey, pubkey)
data = {
    "mch_order_no": "65M000001202410141005",
    "device_id": "65M000001",
    # "channel_order_no":"promptpay",
    "product": "1",
    "total_fee": "100",
    "fee_type":"THB",
    "channel": "promptpay",
    "notify_url": "http://mawell.thddns.net:4740/ksher"
}
# data['mch_order_no'] = "melody0002"
resp = payment_handle.native_pay(data)

# data = {
#     "mch_order_no": "HelloKiosk",
#     "ksher_order_no": "90020240928174247340716",
#     "channel_order_no":"PromptPay"
# }
# data['mch_order_no'] = "HelloKiosk"
# resp = payment_handle.order_close(data)

# print("mawell...")
# print(resp)