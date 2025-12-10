
import sys
import unittest
from unittest.mock import MagicMock

# Mock modules
sys.modules['gpiozero'] = None

# Create OPi package and OPi.GPIO module
OPi = MagicMock()
OPi_GPIO = MagicMock()
# We need to make sure OPi is a package
sys.modules['OPi'] = OPi
# And OPi.GPIO is a module inside it
sys.modules['OPi.GPIO'] = OPi_GPIO

# Also we need to make sure that OPi has GPIO attribute if imported like `from OPi import GPIO` (not used here)
# But `import OPi.GPIO` requires OPi to be in sys.modules (checked) and OPi.GPIO to be in sys.modules.

sys.modules['smbus2'] = MagicMock()
sys.modules['pyaudio'] = MagicMock()
sys.modules['spidev'] = MagicMock()
sys.modules['robot_hat.modules'] = MagicMock()

# Manually load robot_hat.pin
import importlib.util
import os

spec = importlib.util.spec_from_file_location("robot_hat.pin", os.path.abspath("robot_hat/pin.py"))
pin_module = importlib.util.module_from_spec(spec)
sys.modules["robot_hat.pin"] = pin_module

# I also need `robot_hat.basic`
spec_basic = importlib.util.spec_from_file_location("robot_hat.basic", os.path.abspath("robot_hat/basic.py"))
basic_module = importlib.util.module_from_spec(spec_basic)
sys.modules["robot_hat.basic"] = basic_module

spec_basic.loader.exec_module(basic_module)
try:
    spec.loader.exec_module(pin_module)
except Exception as e:
    print(f"Caught unexpected exception during import: {e}")
    raise

Pin = pin_module.Pin
# Grab the GPIO object that was actually used/imported by the module
GPIO = pin_module.GPIO

class TestPinOPi(unittest.TestCase):
    def test_opi_usage(self):
        # We expect OPi.GPIO to be used

        # Test Output
        # This calls setup()
        p = Pin("D0", mode=Pin.OUT)

        # Check if GPIO.setup was called
        # pin "D0" maps to 17 in Pin._dict
        GPIO.setup.assert_called_with(17, GPIO.OUT)

        p.on()
        GPIO.output.assert_called_with(17, GPIO.HIGH)

        p.off()
        GPIO.output.assert_called_with(17, GPIO.LOW)

        # Test Input
        p2 = Pin("D1", mode=Pin.IN, pull=Pin.PULL_UP)
        GPIO.setup.assert_called_with(4, GPIO.IN, pull_up_down=GPIO.PUD_UP)

        # Test Value Read
        GPIO.input.return_value = 1
        self.assertEqual(p2.value(), 1)
        GPIO.input.assert_called_with(4)

if __name__ == '__main__':
    unittest.main()
