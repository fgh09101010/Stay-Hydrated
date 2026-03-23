### main.py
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
tm1637 = TM1637(clk=Pin(14), dio=Pin(13))  # 假设 CLK 为 GPIO 18, DIO 为 GPIO 19

# 初始化网络管理
mqtt = NetworkManager(
    broker="broker.mqttgo.io",
    port=1883,
    client_id="esp-client",
    topic="esp32/final_project"
)
mqtt.connect()

# 重量检测阈值
WEIGHT_THRESHOLD = 0.1  # 公斤
MIN_CHANGE_THRESHOLD = 0.01  # 最小重量变化阈值

# 喝水记录
drink_log = []
last_weight = hx711.get_weight()

# 主循环
while True:
    try:
        weight = hx711.get_weight()
        print(f"当前重量: {weight:.2f} kg")

        # 发布当前重量到 MQTT
        mqtt.publish(f"{{\"weight\": {weight:.2f}}}")

        if last_weight - weight > MIN_CHANGE_THRESHOLD:
            consumed = last_weight - weight
            current_time = time.localtime()
            formatted_time = strftime("%Y-%m-%d %H:%M:%S", current_time)
            print(f"喝水量: {consumed:.2f} kg 时间: {formatted_time}")
            
            drink_log.append({"time": formatted_time, "amount": consumed})
            print("喝水记录:", drink_log)

            # 发布喝水记录到 MQTT
            mqtt_message = {
                "time": formatted_time,
                "amount": consumed
            }
            mqtt.publish(str(mqtt_message))

        last_weight = weight

        if weight > WEIGHT_THRESHOLD:
            print("检测到重量超过阈值，启动倒计时...")

            if asyncio.run(countdown_with_weight_monitor(tm1637, hx711, WEIGHT_THRESHOLD, 10)):
                asyncio.run(notify_tasks(ws2812b, buzzer))
            else:
                print("倒计时被重置，等待重量重新达到阈值。")

        time.sleep(2)

    except KeyboardInterrupt:
        print("程序终止。")
        mqtt.disconnect()
        hx711.power_down()
        break
