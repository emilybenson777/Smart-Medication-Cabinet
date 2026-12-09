from machine import Pin, I2C
import ssd1306

i2c = I2C(0, scl=Pin(22), sda=Pin(21))
oled = ssd1306.SSD1306_I2C(128, 64, i2c)

oled.fill(0)
oled.text("MED CABINET", 16, 8)
oled.text("----------------", 0, 22)
oled.text("LOCKED", 40, 34)
oled.text("ENTER PIN", 32, 50)
oled.show()
