import tkinter as tk
import unittest

from microgrid_simulator.app import SimulatorApp
from microgrid_simulator.protocol import CanFrame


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

    def test_generator_cord_button_needs_the_start_permit(self):
        panel = self.app.module_panels["generator"]
        node = self.app.nodes["generator"]
        node.start(self.app._now_ms())
        node.handle_frame(CanFrame(0x100, bytes(8)), self.app._now_ms())
        panel.refresh()
        self.assertEqual(str(panel.cord_button["state"]), "disabled")

        panel.test_action_combo.current(6)
        panel._apply_test_command()
        self.assertEqual(str(panel.cord_button["state"]), "normal")

        panel.cord_button.invoke()
        self.assertEqual(node.get_telemetry_value("generator_mode"), "Warmup")
        self.assertEqual(str(panel.cord_button["state"]), "disabled")


if __name__ == "__main__":
    unittest.main()
