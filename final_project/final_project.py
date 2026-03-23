import uasyncio as asyncio
import time
from time_helper import strftime
from machine import Pin, PWM
from hx711 import HX711  # HX711 库
from tm1637 import TM1637  # TM1637 库
from neopixel import NeoPixel  # WS2812B 库
import json
from umqtt.simple import MQTTClient

# 初始化 HX711
hx711_dout = Pin(26, Pin.IN)  # HX711 数据输出引脚
hx711_sck = Pin(27, Pin.OUT)  # HX711 时钟引脚
hx = HX711(hx711_dout, hx711_sck)

# 设置校正因子，根據校正过程调整
CALIBRATION_FACTOR = 110000  # 根据测试的值进行调整

# 初始化传感器
hx.set_scale(CALIBRATION_FACTOR)
hx.tare()  # 将传感器归零

# 初始化 WS2812B
num_pixels = 8  # 假设连接了 8 个 LED
np = NeoPixel(Pin(15), num_pixels)  # WS2812B 数据引脚连接到 GPIO 5

# 初始化蜂鸣器
buzzer = PWM(Pin(4), freq=262, duty=0)  # 蜂鸣器连接到 GPIO 4

# 初始化 TM1637 数字钟
tm = TM1637(clk=Pin(14), dio=Pin(13))  # 假设 CLK 为 GPIO 18, DIO 为 GPIO 19

# 重量检测阈值（公斤）
WEIGHT_THRESHOLD = 0.1  # 当物品净重量大于此值时启动倒计时
MIN_CHANGE_THRESHOLD = 0.01  # 定义最小重量变化阈值

# 初始化记录变量
last_weight = hx.get_weight(10)  # 初始化为传感器当前的初始重量
drink_log = []  # 用于存储喝水记录

# 倒计时和重量监控函数
async def countdown_with_weight_monitor(start_seconds):
    while start_seconds > 0:
        try:
            # 读取当前重量
            weight = hx.get_weight(10)  # 平均读取 10 次数据
            print(f"當前重量: {weight:.2f} kg")

            if weight < WEIGHT_THRESHOLD:
                print("重量低於阈值，重置倒計時。")
                return False  # 返回 False 表示需要重置计时

            # 显示剩余秒数
            tm.number(start_seconds)
            await asyncio.sleep(1)  # 每秒更新一次
            start_seconds -= 1
        except KeyboardInterrupt:
            print("\n程序中断，清理 GPIO 资源...")
            hx.power_down()
            break

    # 倒计时完成，显示 0
    tm.number(0)
    print("倒计时结束。")
    return True  # 返回 True 表示倒计时完成

# WS2812B 提示函数
async def ws2812b_alert():
    for _ in range(3):  # 闪烁 3 次
        for i in range(num_pixels):
            np[i] = (50, 0, 0)  # 设置为较暗的红色
        np.write()  # 更新显示
        await asyncio.sleep(0.2)

        for i in range(num_pixels):
            np[i] = (0, 0, 0)  # 清除显示
        np.write()
        await asyncio.sleep(0.2)

# 蜂鸣器任务
async def buzzer_task(duration=1):
    buzzer.duty(512)  # 打开蜂鸣器
    await asyncio.sleep(duration)
    buzzer.duty(0)  # 关闭蜂鸣器

# 任务通知
async def notify_tasks():
    await asyncio.gather(
        ws2812b_alert(),  # 同时运行灯条任务
        buzzer_task()     # 同时运行蜂鸣器任务
    )

# 主循环
while True:
    try:
        # 读取传感器重量
        weight = hx.get_weight(10)  # 平均读取 10 次数据
        print(f"当前重量: {weight:.2f} kg")

        # 检测重量是否发生显著变化
        if last_weight - weight > MIN_CHANGE_THRESHOLD:  # 当前重量减少超过阈值
            consumed = last_weight - weight
            current_time = time.localtime()  # 获取当前时间
            formatted_time = strftime("%Y-%m-%d %H:%M:%S", current_time)  # 格式化日期和时间
            print(f"喝水量：{consumed:.2f} kg 时间: {formatted_time}")

            # 保存记录到日志
            drink_log.append({
                "time": formatted_time,
                "amount": consumed
            })
            print("喝水记录:", drink_log)

        # 更新上次重量
        last_weight = weight

        # 检测重量是否超过阈值
        if weight > WEIGHT_THRESHOLD:
            print("检测到重量超过阈值，启动倒计时...")

            # 启动倒计时并监控重量
            if asyncio.run(countdown_with_weight_monitor(10)):
                asyncio.run(notify_tasks())  # 倒计时完成后触发蜂鸣器和灯条同步提示
            else:
                print("倒计时被重置，等待重量重新达到阈值。")

        time.sleep(2)  # 等待片刻，避免过于频繁的重量检测
    except KeyboardInterrupt:
        print("程序终止。")
        hx.power_down()
        break
