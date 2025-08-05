import os
import sys
import time
import spidev
import logging
import numpy as np

class RaspberryPi:
    def __init__(self, spi=spidev.SpiDev(0,0), spi_freq=40000000, 
                 rst=41, dc=40, bl=39, bl_freq=1000, i2c=None, i2c_freq=100000):
        self.np = np
        self.INPUT = False
        self.OUTPUT = True
        
        self.SPEED = spi_freq
        self.BL_freq = bl_freq
        
        # Store pin numbers
        self.rst_pin = rst
        self.dc_pin = dc
        self.bl_pin = bl
        
        # Create pin objects that match the expected interface
        self.RST_PIN = GPIOPin(rst)
        self.DC_PIN = GPIOPin(dc)
        self.BL_PIN = GPIOPin(bl)
        
        # Initialize GPIO
        self.gpio_export(self.rst_pin)
        self.gpio_export(self.dc_pin) 
        self.gpio_export(self.bl_pin)
        
        self.gpio_direction(self.rst_pin, "out")
        self.gpio_direction(self.dc_pin, "out")
        self.gpio_direction(self.bl_pin, "out")
        
        # Initialize backlight to off
        self.bl_DutyCycle(0)
        
        # Initialize SPI
        self.SPI = spi
        if self.SPI != None:
            self.SPI.max_speed_hz = spi_freq
            self.SPI.mode = 0b00
    
    def gpio_export(self, pin):
        try:
            with open('/sys/class/gpio/export', 'w') as f:
                f.write(str(pin))
        except:
            pass  # Already exported
    
    def gpio_direction(self, pin, direction):
        try:
            with open(f'/sys/class/gpio/gpio{pin}/direction', 'w') as f:
                f.write(direction)
        except Exception as e:
            print(f"Failed to set direction for GPIO {pin}: {e}")
    
    def gpio_write(self, pin, value):
        try:
            with open(f'/sys/class/gpio/gpio{pin}/value', 'w') as f:
                f.write('1' if value else '0')
        except Exception as e:
            print(f"Failed to write to GPIO {pin}: {e}")
    
    def gpio_mode(self, Pin, Mode, pull_up=None, active_state=True):
        return GPIOPin(Pin)  # Return GPIO pin object
    
    def digital_write(self, pin_obj, value):
        if hasattr(pin_obj, 'pin'):
            self.gpio_write(pin_obj.pin, value)
        else:
            self.gpio_write(pin_obj, value)
    
    def digital_read(self, pin_obj):
        pin_num = pin_obj.pin if hasattr(pin_obj, 'pin') else pin_obj
        try:
            with open(f'/sys/class/gpio/gpio{pin_num}/value', 'r') as f:
                return int(f.read().strip())
        except:
            return 0
    
    def delay_ms(self, delaytime):
        time.sleep(delaytime / 1000.0)
    
    def gpio_pwm(self, pin):
        return GPIOPin(pin)  # Return GPIO pin object
    
    def spi_writebyte(self, data):
        if self.SPI != None:
            self.SPI.writebytes(data)
    
    def bl_DutyCycle(self, duty):
        # Simple on/off control (PWM would be more complex)
        self.gpio_write(self.bl_pin, duty > 0)
    
    def bl_Frequency(self, freq):
        pass  # Not implemented for simple GPIO
    
    def module_init(self):
        if self.SPI != None:
            self.SPI.max_speed_hz = self.SPEED        
            self.SPI.mode = 0b00     
        return 0
    
    def module_exit(self):
        logging.debug("spi end")
        if self.SPI != None:
            self.SPI.close()
        
        # Cleanup GPIO
        try:
            self.gpio_write(self.rst_pin, 1)
            self.gpio_write(self.dc_pin, 0)
            self.gpio_write(self.bl_pin, 0)
        except:
            pass
        
        time.sleep(0.001)

class GPIOPin:
    """Simple GPIO pin wrapper to match gpiozero interface"""
    def __init__(self, pin_number):
        self.pin = pin_number
    
    def on(self):
        pass  # Handled by parent class
    
    def off(self):
        pass  # Handled by parent class
    
    @property
    def value(self):
        return 0
    
    @value.setter
    def value(self, val):
        pass  # Handled by parent class
    
    def close(self):
        pass