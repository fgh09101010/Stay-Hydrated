# task_manager.py
import uasyncio as asyncio

async def countdown_with_weight_monitor(tm, hx, threshold, start_seconds):
    while start_seconds > 0:
        weight = hx.get_weight()
        print(f"当前重量: {weight:.2f} kg")
        if weight < threshold:
            print("重量低于阈值，重置倒计时。")
            return False
        tm.number(start_seconds)
        await asyncio.sleep(1)
        start_seconds -= 1
    tm.number(0)
    print("倒计时结束。")
    return True

async def notify_tasks(ws2812b, buzzer):
    await asyncio.gather(ws2812b.alert(), buzzer.alert())



async def notify_tasks(ws2812b, buzzer):
    await asyncio.gather(ws2812b.alert(), buzzer.alert())
