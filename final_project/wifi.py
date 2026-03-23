import network
import utime

# WiFi 配置
wifi_ssid = "Gary"                # 替換為你的 WiFi 名稱
wifi_password = "qwe123poi456"    # 替換為你的 WiFi 密碼

wifi = network.WLAN(network.STA_IF)
 
try:
    wifi.active(False)
    wifi.active(True)
    wifi.connect(wifi_ssid, wifi_password)  # wifi ssid and password
    print("開始連接WiFi")
    for i in range(20):
        print("嘗試於{}秒內連接WiFi".format(i))
        utime.sleep(1)
        if wifi.isconnected():
            break
    if wifi.isconnected():
        print("WiFi連接成功！")
        print("網路配置=", wifi.ifconfig())
    else:
        print("WiFi連接錯誤")
except Exception as e:
    print(e)