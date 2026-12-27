# make → pad.hex；燒錄: make flash PORT=/dev/ttyACM0 (CH340 相容板多半是 /dev/ttyUSB0)
CC ?= avr-gcc
OBJCOPY ?= avr-objcopy
PORT ?= /dev/ttyACM0
pad.hex: pad/pad.c
	$(CC) -mmcu=atmega328p $(EXTRA) -O2 -std=gnu99 -Wall -o pad.elf pad/pad.c
	$(OBJCOPY) -O ihex pad.elf pad.hex
flash: pad.hex
	avrdude -c arduino -p atmega328p -P $(PORT) -b 115200 -D -U flash:w:pad.hex:i
