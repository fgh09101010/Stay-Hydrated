import uasyncio as asyncio
import time
from time_helper import strftime
from machine import Pin, PWM
from hx711 import HX711
from tm1637 import TM1637
from alert_manager import WS2812BManager, BuzzerManager
from task_manager import countdown_with_weight_monitor, notify_tasks
from mqtt import NetworkManager


# 初始化 HX711
hx711 = HX711(dout_pin=26, sck_pin=27)
# 设置校正因子，根據校正过程调整
CALIBRATION_FACTOR = 110000  # 根据测试的值进行调整

# 初始化传感器
hx711.set_scale(CALIBRATION_FACTOR)
hx711.tare()

# 初始化 WS2812B
ws2812b = WS2812BManager(data_pin=15, num_pixels=8)

# 初始化蜂鸣器
buzzer = BuzzerManager(pin=4, freq=262)

# 初始化 TM1637
tm1637 = TM1637(clk=Pin(14), dio=Pin(13))  

mqtt_weight = NetworkManager(
    broker="broker.mqttgo.io",
    port=1883,
    client_id="esp-client-weight",
    topic="esp32/weight"
)

mqtt_log = NetworkManager(
    broker="broker.mqttgo.io",
    port=1883,
    client_id="esp-client-log",
    topic="esp32/drink_log"
)

mqtt_rev = NetworkManager(
    broker="broker.mqttgo.io",
    port=1883,
    client_id="esp-client-rev",
    topic="esp32/rev_log"
)

mqtt_weight.connect()
mqtt_log.connect()
mqtt_rev.connect()


# 重量检测阈值
WEIGHT_THRESHOLD = 0.1  # 公斤
MIN_CHANGE_THRESHOLD = 0.01  # 最小重量变化阈值

# 喝水记录
drink_log = []
last_weight = 0

weights = [0, 0 ,0]

# 主循环
while True:
    try:
        weight = hx711.get_weight()
        print(f"当前重量: {weight:.2f} kg")
        mqtt_weight.publish(f"{{\"weight\": {weight:.2f}}}")
        
        weights.append(round(weight,2))
        weights.pop(0)
        mqtt_rev.client.set_callback(mqtt_rev.message_callback)
        mqtt_rev.client.subscribe(mqtt_rev.topic)
        print(mqtt_rev.msg)

        if weights[0] == weights[1] and weights[1] == weights[2] and weight > MIN_CHANGE_THRESHOLD:
        # 发布当前重量到 MQTT 的主题 "esp32/weight"
            

            if weight < last_weight:
                
                consumed = last_weight - weight
                current_time = time.localtime()
                formatted_time = strftime("%Y-%m-%d %H:%M:%S", current_time)
                print(f"喝水量: {consumed:.2f} kg 时间: {formatted_time}")
                
                drink_log.append({"time": formatted_time, "amount": consumed})
                print("喝水记录:", drink_log)

                # 发布喝水记录到 MQTT 的主题 "esp32/drink_log"
                mqtt_message = {
                    "time": formatted_time,
                    "amount": consumed,
                    "record": "1"
                }
                mqtt_log.publish(message=str(mqtt_message))
                last_weight = weight
                
            elif weight > last_weight:
                
                consumed = weight - last_weight
                current_time = time.localtime()
                formatted_time = strftime("%Y-%m-%d %H:%M:%S", current_time)
                print(f"裝水量: {consumed:.2f} kg 时间: {formatted_time}")
                
                drink_log.append({"time": formatted_time, "amount": consumed})
                print("裝水记录:", drink_log)

                # 发布喝水记录到 MQTT 的主题 "esp32/drink_log"
                mqtt_message = {
                    "time": formatted_time,
                    "amount": consumed,
                    "record": "0"
                }
                mqtt_log.publish(message=str(mqtt_message))
                last_weight = weight
                print(last_weight)
                
            if weight > WEIGHT_THRESHOLD:
                print("检测到重量超过阈值，启动倒计时...")
                
                current = time.localtime()
                current_hours = current[3]
                current_minutes = current[4]
                seconds = None
                
                while mqtt_rev.msg:
                    mqtt_hours, mqtt_minutes = map(int, mqtt_rev.msg[0].split(":"))

                    # 計算 mqtt 時間的 datetime
                    current_total_minutes = current_hours * 60 + current_minutes
                    mqtt_total_minutes = mqtt_hours * 60 + mqtt_minutes
                    # 如果 mqtt_time 在 current_time 之後，處理跨天情況
                    if mqtt_total_minutes < current_total_minutes:
                        mqtt_rev.msg.pop(0)
                        continue

                    # 計算時間差（以分鐘為單位）
                    time_difference = mqtt_total_minutes - current_total_minutes
                    hours = time_difference // 60 * 60
                    seconds = (hours + time_difference % 60) * 60

                    print(f"時間差：{seconds} 秒")
                    break
                if seconds:
                    if asyncio.run(countdown_with_weight_monitor(tm1637, hx711, WEIGHT_THRESHOLD, seconds)):  
                        asyncio.run(notify_tasks(ws2812b, buzzer))
                    else:
                        print("倒计时被重置，等待重量重新达到阈值。")
                else:
                    print("已達到目標")
            time.sleep(2)
                    
    except KeyboardInterrupt:
        print("程序终止。")
        mqtt.disconnect()
        hx711.power_down()
        break
