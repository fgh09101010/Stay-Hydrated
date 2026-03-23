import machine
import time
from machine import Pin  # 确保导入 Pin 类

class HX711:
    def __init__(self, dout_pin, sck_pin, gain=128):
        self.dout = Pin(dout_pin, Pin.IN)
        self.sck = Pin(sck_pin, Pin.OUT)
        self.gain = gain
        self.offset = 0
        self.scale = 1
        self.set_gain()

    def set_gain(self):
        if self.gain == 128:
            self.gain_bits = 1
        elif self.gain == 64:
            self.gain_bits = 3
        elif self.gain == 32:
            self.gain_bits = 2
        else:
            raise ValueError("Invalid gain value")

    def read_raw(self):
        while self.dout.value() == 1:
            pass

        data = 0
        for _ in range(24):
            self.sck.value(1)
            data = (data << 1) | self.dout.value()
            self.sck.value(0)

        for _ in range(self.gain_bits):
            self.sck.value(1)
            self.sck.value(0)

        if data & 0x800000:
            data |= ~0xffffff

        return data

    def read_weight(self):
        raw = self.read_raw()
        return (raw - self.offset) / self.scale

    def tare(self, readings=10):
        total = 0
        for _ in range(readings):
            total += self.read_raw()
        self.offset = total // readings

    def set_scale(self, scale):
        self.scale = scale
        
    def get_weight(self, readings=10):
        """
        Reads the weight multiple times and returns the average.

        :param readings: Number of readings to average.
        :return: Average weight.
        """
        total_weight = 0
        for _ in range(readings):
            total_weight += self.read_weight()
        return total_weight / readings
    
    def power_down(self):
        """
        Powers down the HX711 to reduce power consumption.
        """
        self.sck.value(1)
        asyncio.sleep_ms(1)  # Wait for at least 60 microseconds

