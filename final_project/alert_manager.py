# alert_manager.py
from machine import Pin, PWM
from neopixel import NeoPixel
import uasyncio as asyncio

class WS2812BManager:
    def __init__(self, data_pin, num_pixels):
        self.np = NeoPixel(Pin(data_pin), num_pixels)
        self.num_pixels = num_pixels
    
    async def alert(self, color=(50, 0, 0), flashes=3, delay=0.2):
        for _ in range(flashes):
            for i in range(self.num_pixels):
                self.np[i] = color
            self.np.write()
            await asyncio.sleep(delay)
            for i in range(self.num_pixels):
                self.np[i] = (0, 0, 0)
            self.np.write()
            await asyncio.sleep(delay)

class BuzzerManager:
    def __init__(self, pin, freq):
        self.buzzer = PWM(Pin(pin), freq=freq, duty=0)
    
    async def alert(self, duration=1):
        self.buzzer.duty(512)
        await asyncio.sleep(duration)
        self.buzzer.duty(0)
