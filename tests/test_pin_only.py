
import sys
import unittest
from unittest.mock import MagicMock

# Mock modules
sys.modules['gpiozero'] = MagicMock()
sys.modules['OPi'] = MagicMock()
sys.modules['OPi.GPIO'] = MagicMock()
sys.modules['smbus2'] = MagicMock()
sys.modules['pyaudio'] = MagicMock()
sys.modules['spidev'] = MagicMock()

# I want to mock `robot_hat.modules` to avoid the typing issue.
sys.modules['robot_hat.modules'] = MagicMock()

# But I want `robot_hat.pin` to be real.
# And `robot_hat.basic` to be real.

# `robot_hat/__init__.py` imports everything.
# I can prevent `robot_hat/__init__.py` from running or being useful?
# Not really if I do `from robot_hat.pin import Pin`.

# I can just fix the typing issue in `robot_hat/modules.py` first?
# No, I should test first.

# Let's try to mock the problematic `robot_hat.modules` import in `robot_hat/__init__.py`.
# But `robot_hat/__init__.py` does `from .modules import *`.

# I will manually load `robot_hat.pin` without loading `robot_hat`.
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
spec.loader.exec_module(pin_module)

Pin = pin_module.Pin

class TestPin(unittest.TestCase):
    def test_gpiozero_usage(self):
        # By default Pin uses gpiozero
        # Since I mocked gpiozero, I expect it to use the mock

        # Test Output
        p = Pin("D0", mode=Pin.OUT)
        # Check if OutputDevice was instantiated
        self.assertTrue(sys.modules['gpiozero'].OutputDevice.called)

        p.on()
        # p.gpio is the mock returned by OutputDevice()
        p.gpio.on.assert_called()

if __name__ == '__main__':
    unittest.main()
