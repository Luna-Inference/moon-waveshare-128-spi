#!/usr/bin/python3
import os
import sys 
import time
import logging
import spidev as SPI

# Import the Orange Pi version
sys.path.insert(0, '/home/luna/moon-waveshare-128-spi/lib')
import lcdconfig_orangepi as lcdconfig
sys.modules['lib.lcdconfig'] = lcdconfig

from lib import LCD_1inch28
from PIL import Image, ImageDraw

# Orange Pi 5 Pro GPIO pin configuration
RST = 41  # GPIO1_B1 (Pin 21)
DC = 40   # GPIO1_B0 (Pin 22)  
BL = 39   # GPIO1_A7 (Pin 12)

logging.basicConfig(level=logging.DEBUG)

try:
    print("=== SPI LCD Debug Test ===")
    
    # Test SPI device first
    print("1. Testing SPI device...")
    spi_test = SPI.SpiDev(0, 0)
    spi_test.max_speed_hz = 1000000  # Slow speed for testing
    spi_test.mode = 0
    
    # Send test data
    test_data = [0x01, 0x02, 0x03]
    spi_test.writebytes(test_data)
    print(f"   SPI test data sent: {test_data}")
    spi_test.close()
    
    # Test GPIO
    print("2. Testing GPIO...")
    def test_gpio(pin, name):
        try:
            with open(f'/sys/class/gpio/gpio{pin}/value', 'w') as f:
                f.write('1')
            print(f"   {name} (GPIO{pin}): HIGH - OK")
            time.sleep(0.1)
            with open(f'/sys/class/gpio/gpio{pin}/value', 'w') as f:
                f.write('0')
            print(f"   {name} (GPIO{pin}): LOW - OK")
        except Exception as e:
            print(f"   {name} (GPIO{pin}): ERROR - {e}")
    
    test_gpio(RST, "RST")
    test_gpio(DC, "DC")
    test_gpio(BL, "BL")
    
    # Test display initialization
    print("3. Initializing display...")
    disp = LCD_1inch28.LCD_1inch28(
        spi=SPI.SpiDev(0, 0),
        spi_freq=1000000,  # Very slow for debugging
        rst=RST,
        dc=DC,
        bl=BL
    )
    
    print("4. Resetting display...")
    disp.reset()
    time.sleep(0.1)
    
    print("5. Sending init commands...")
    disp.Init()
    
    print("6. Setting backlight...")
    disp.bl_DutyCycle(100)  # Full brightness
    
    print("7. Creating simple test pattern...")
    # Create a very simple test - solid colors
    
    # Test 1: Solid white
    print("   Test 1: Solid white")
    image = Image.new("RGB", (240, 240), "WHITE")
    disp.ShowImage(image)
    time.sleep(2)
    
    # Test 2: Solid red
    print("   Test 2: Solid red")
    image = Image.new("RGB", (240, 240), "RED")
    disp.ShowImage(image)
    time.sleep(2)
    
    # Test 3: Simple pattern
    print("   Test 3: Simple pattern")
    image = Image.new("RGB", (240, 240), "BLACK")
    draw = ImageDraw.Draw(image)
    draw.rectangle((0, 0, 120, 120), fill="RED")
    draw.rectangle((120, 0, 240, 120), fill="GREEN")
    draw.rectangle((0, 120, 120, 240), fill="BLUE")
    draw.rectangle((120, 120, 240, 240), fill="WHITE")
    disp.ShowImage(image)
    
    print("8. Test complete! If you see nothing, there's an SPI/wiring issue.")
    print("   Check:")
    print("   - SPI overlay (should be spi4-m2 for your pins)")
    print("   - Wire connections")
    print("   - Power (3.3V not 5V)")
    
    time.sleep(10)
    
except Exception as e:
    print(f"ERROR: {e}")
    import traceback
    traceback.print_exc()
finally:
    try:
        disp.module_exit()
    except:
        pass