#!/usr/bin/env python3
from .basic import _Basic_class
import Jetson.GPIO as GPIO

# It is necessary to set the GPIO mode. This should be done once per application.
# We will assume GPIO.BOARD mode is used, corresponding to the physical pin numbers
# on the 40-pin header. A check is added to ensure the mode is set.
# Example: GPIO.setmode(GPIO.BOARD)

class Pin(_Basic_class):
    """Pin manipulation class for Jetson Nano"""

    OUT = GPIO.OUT
    IN = GPIO.IN

    PULL_UP = GPIO.PUD_UP
    PULL_DOWN = GPIO.PUD_DOWN
    PULL_NONE = GPIO.PUD_OFF

    IRQ_FALLING = GPIO.FALLING
    IRQ_RISING = GPIO.RISING
    IRQ_RISING_FALLING = GPIO.BOTH

    _dict = {
        # Mappings based on physical pin numbers (BOARD mode) from RPi BCM numbers.
        # This assumes the Robot Hat is compatible with the Jetson Orin Nano
        # 40-pin header.
        "D0": 11,    # RPi BCM 17
        "D1": 7,     # RPi BCM 4
        "D2": 13,    # RPi BCM 27
        "D3": 15,    # RPi BCM 22
        "D4": 16,    # RPi BCM 23
        "D5": 18,    # RPi BCM 24
        "D6": 22,    # RPi BCM 25
        "D7": 7,     # RPi BCM 4 (Duplicate of D1)
        "D8": 29,    # RPi BCM 5
        "D9": 31,    # RPi BCM 6
        "D10": 32,   # RPi BCM 12
        "D11": 33,   # RPi BCM 13
        "D12": 35,   # RPi BCM 19
        "D13": 36,   # RPi BCM 16
        "D14": 37,   # RPi BCM 26
        "D15": 38,   # RPi BCM 20
        "D16": 40,   # RPi BCM 21
        "SW": 22,    # RPi BCM 25
        "USER": 22,  # RPi BCM 25
        "LED": 37,   # RPi BCM 26
        "BOARD_TYPE": 32, # RPi BCM 12
        "RST": 36,   # RPi BCM 16
        "BLEINT": 33,# RPi BCM 13
        "BLERST": 38,# RPi BCM 20
        "MCURST": 29,# RPi BCM 5
        "CE": 24,    # RPi BCM 8
    }
    _mode_set = False

    def __init__(self, pin, mode=None, pull=None, *args, **kwargs):
        """
        Initialize a pin
        :param pin: pin name or number
        :param mode: pin mode(IN/OUT)
        :param pull: pin pull up/down(PULL_UP/PULL_DOWN/PULL_NONE)
        """
        super().__init__(*args, **kwargs)

        # It is essential to set the GPIO mode. Assuming BOARD mode.
        # This should be called once in the application's lifecycle.
        if not Pin._mode_set:
            try:
                # Suppress warnings about channels already in use
                GPIO.setwarnings(False)
                GPIO.setmode(GPIO.BOARD)
                Pin._mode_set = True
                self._info("GPIO mode set to BOARD.")
            except Exception as e:
                self._error(f"Failed to set GPIO mode: {e}")
                # Check if the mode is already set
                if GPIO.getmode() is not None:
                    Pin._mode_set = True
                else:
                    raise RuntimeError("GPIO mode has not been set. Please call GPIO.setmode(GPIO.BOARD) or equivalent.") from e

        # parse pin
        if isinstance(pin, str):
            if pin not in self.dict().keys():
                raise ValueError(
                    f'Pin should be in {self._dict.keys()}, not "{pin}"')
            self._board_name = pin
            self._pin_num = self.dict()[pin]
        elif isinstance(pin, int):
            if pin not in self.dict().values():
                # Allow using pin numbers directly
                pass
            self._board_name = {i for i in self._dict if self._dict[i] == pin}
            self._pin_num = pin
        else:
            raise ValueError(
                f'Pin should be in {self._dict.keys()} or a valid integer, not "{pin}"')

        self._mode = mode
        self._pull = pull
        self.setup(mode, pull)
        self._info("Pin init finished.")

    def setup(self, mode, pull=None):
        """
        Setup the pin
        :param mode: pin mode(IN/OUT)
        :param pull: pin pull up/down(PUD_UP/PUD_DOWN/PUD_NONE)
        """
        if mode not in [self.OUT, self.IN, None]:
            raise ValueError(f'mode param error, should be Pin.OUT or Pin.IN')

        if pull not in [self.PULL_UP, self.PULL_DOWN, self.PULL_NONE, None]:
            raise ValueError(f'pull param error, should be Pin.PULL_UP, Pin.PULL_DOWN, or Pin.PULL_NONE')

        self._mode = mode
        self._pull = pull

        if self._mode == self.OUT:
            GPIO.setup(self._pin_num, GPIO.OUT)
        elif self._mode == self.IN:
            gpio_pull = GPIO.PUD_OFF
            if self._pull == self.PULL_UP:
                gpio_pull = GPIO.PUD_UP
            elif self._pull == self.PULL_DOWN:
                gpio_pull = GPIO.PUD_DOWN
            GPIO.setup(self._pin_num, GPIO.IN, pull_up_down=gpio_pull)

    def close(self):
        """Cleans up the GPIO channel."""
        try:
            GPIO.cleanup(self._pin_num)
        except Exception as e:
            self._warning(f"Could not cleanup pin {self._pin_num}. It might not have been configured. Error: {e}")

    def deinit(self):
        """Alias for close()."""
        self.close()

    def dict(self, _dict=None):
        """
        Set/get the pin dictionary
        :param _dict: pin dictionary, leave it empty to get the dictionary
        :return: pin dictionary
        """
        if _dict is None:
            return self._dict
        else:
            if not isinstance(_dict, dict):
                raise ValueError(f'Argument should be a pin dictionary.')
            self._dict = _dict

    def __call__(self, value=None):
        """
        Set/get the pin value
        :param value: pin value, leave it empty to get the value(0/1)
        :return: pin value(0/1)
        """
        return self.value(value)

    def value(self, value=None):
        """
        Set/get the pin value
        :param value: pin value, leave it empty to get the value(0/1)
        :return: pin value(0/1)
        """
        if value is None:
            # Read value
            if self._mode != self.IN:
                self.setup(self.IN, self._pull)
            result = GPIO.input(self._pin_num)
            self._debug(f"read pin {self._pin_num}: {result}")
            return result
        else:
            # Write value
            if self._mode != self.OUT:
                self.setup(self.OUT)
            val_to_set = GPIO.HIGH if value else GPIO.LOW
            GPIO.output(self._pin_num, val_to_set)
            return value

    def on(self):
        """Set pin on(high)"""
        return self.value(1)

    def off(self):
        """Set pin off(low)"""
        return self.value(0)

    def high(self):
        """Set pin high(1)"""
        return self.on()

    def low(self):
        """Set pin low(0)"""
        return self.off()

    def irq(self, handler, trigger, bouncetime=200, pull=None):
        """
        Set the pin interrupt
        :param handler: interrupt handler callback function
        :param trigger: interrupt trigger(RISING, FALLING, BOTH)
        :param bouncetime: interrupt bouncetime in milliseconds
        :param pull: pull resistor configuration
        """
        if trigger not in [self.IRQ_FALLING, self.IRQ_RISING, self.IRQ_RISING_FALLING]:
            raise ValueError(f'trigger param error, should be IRQ_FALLING, IRQ_RISING, or IRQ_RISING_FALLING')

        if pull is not None:
            self._pull = pull

        # Setup pin as input with specified pull resistor
        self.setup(self.IN, self._pull)

        # Remove previous event detect if any
        try:
            GPIO.remove_event_detect(self._pin_num)
        except Exception:
            pass

        # Add new event detect
        GPIO.add_event_detect(self._pin_num, trigger, callback=handler, bouncetime=bouncetime)

    def name(self):
        """
        Get the pin name
        :return: pin name
        """
        return f"BOARD Pin {self._pin_num}"