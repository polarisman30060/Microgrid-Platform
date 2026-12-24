import tkinter as tk
import unittest

from microgrid_simulator.app import SimulatorApp


class AppWindowTests(unittest.TestCase):
    def setUp(self):
        try:
            self.root = tk.Tk()
        except tk.TclError as error:
            self.skipTest(f"No display available: {error}")
        self.root.withdraw()
        self.addCleanup(self.root.destroy)
        self.app = SimulatorApp(self.root)

    def test_window_opens_with_every_module_panel(self):
        self.assertEqual(set(self.app.module_panels), set(self.app.nodes))


if __name__ == "__main__":
    unittest.main()
