import unittest

from microgrid_simulator.module_node import (
    BOOST_PROFILE,
    DISPLAY_PROFILE,
    GENERATOR_PROFILE,
    GRID_PROFILE,
    INVERTER_PROFILE,
    MODULE_PROFILES,
    SOLAR_PROFILE,
    ACK_ACCEPTED,
    ACK_REJECTED_CRC,
    GENERATOR_START_PERMIT_MS,
    ModuleNode,
    generator_current_limit_a,
    validate_telemetry_value,
)
from microgrid_simulator.battery_node import BatteryNode
from microgrid_simulator.protocol import CanFrame, crc8_sae_j1850


def command(profile, action, crc_valid=True, current_a=0.0):
    data = bytes((action,)) + bytes(2)
    data += round(current_a * 10).to_bytes(2, "little", signed=True) + bytes(2)
    crc = crc8_sae_j1850(data)
    if not crc_valid:
        crc ^= 0xFF
    return CanFrame(profile.control_id, data + bytes((crc,)))


class ModuleNodeTests(unittest.TestCase):
    def test_profiles_emit_identity_heartbeat_and_module_telemetry(self):
        for key, profile in MODULE_PROFILES.items():
            with self.subTest(profile=key):
                node = BatteryNode() if key == "battery" else ModuleNode(profile)
                node.start(0)

                frames = node.frames_due(0)
                identifiers = [frame.identifier for frame in frames]

                self.assertIn(profile.identity_id, identifiers)
                self.assertIn(profile.heartbeat_id, identifiers)
                if profile.telemetry_id is None:
                    self.assertEqual(len(frames), 2)
                else:
                    telemetry = next(
                        frame for frame in frames if frame.identifier == profile.telemetry_id
                    )
                    self.assertEqual(len(telemetry.data), 8)
                if profile.slow_telemetry_id is not None:
                    slow = next(
                        frame for frame in frames if frame.identifier == profile.slow_telemetry_id
                    )
                    self.assertEqual(len(slow.data), 8)

    def test_gateway_emits_only_the_defined_identity_and_heartbeat_frames(self):
        profile = MODULE_PROFILES["solar_gateway"]
        node = ModuleNode(profile)
        node.start(0)

        identifiers = [frame.identifier for frame in node.frames_due(0)]

        self.assertEqual(set(identifiers), {profile.identity_id, profile.heartbeat_id})
        self.assertEqual(profile.heartbeat_id, 0x638)

    def test_initial_telemetry_wire_examples_cover_each_module(self):
        expected = {
            "boost": (0x300, "80 07 A0 0F 00 00 26 50"),
            "solar": (0x400, "D0 02 64 00 00 00 23 00"),
            "generator": (0x410, "80 07 00 00 00 00 26 00"),
            "grid_interface": (0x420, "B0 04 00 00 64 23 03 62"),
            "inverter": (0x500, "B0 04 00 00 00 00 64 00"),
        }
        for key, (identifier, data_hex) in expected.items():
            with self.subTest(profile=key):
                node = ModuleNode(MODULE_PROFILES[key])
                node.start(0)
                frame = next(
                    item
                    for item in node.frames_due(0)
                    if item.identifier == identifier
                )
                self.assertEqual(frame.data, bytes.fromhex(data_hex))

    def test_boost_fbllc_enable_emits_fast_and_slow_telemetry(self):
        node = ModuleNode(BOOST_PROFILE)
        node.start(0)

        initial_slow = next(item for item in node.frames_due(0) if item.identifier == 0x310)
        self.assertEqual(initial_slow.data, bytes.fromhex("00 00 00 00 00 00 24 00"))

        node.handle_frame(command(BOOST_PROFILE, 1), 10)
        responses, _ = node.handle_frame(command(BOOST_PROFILE, 2), 20)
        self.assertEqual(responses[0].data[1], ACK_ACCEPTED)

        frames = node.frames_due(1000)
        fast = next(item for item in frames if item.identifier == 0x300)
        slow = next(item for item in frames if item.identifier == 0x310)
        # Fast byte 7: both phases (0x03) | Normal PFM (2<<2=0x08) | balance OK (0x10) | Q_ISOL (0x20) | Primary (0x40) = 0x7B
        self.assertEqual(fast.data[7], 0x7B)
        # Slow: 45.00 kHz (4500 = 0x1194), 0.0 V imbalance, 25.0 A (50=0x32) Ph1 & Ph2, 36 C (0x24), active_count=2 (0x02)
        self.assertEqual(slow.data, bytes.fromhex("94 11 00 00 32 32 24 02"))

    def test_noop_has_no_ack_and_supported_command_uses_profile_ack(self):
        node = ModuleNode(SOLAR_PROFILE)
        node.start(0)

        noop_responses, _ = node.handle_frame(command(SOLAR_PROFILE, 0), 10)
        accepted_responses, _ = node.handle_frame(command(SOLAR_PROFILE, 1), 20)

        self.assertEqual(noop_responses, [])
        self.assertEqual(accepted_responses[0].identifier, SOLAR_PROFILE.ack_id)
        self.assertEqual(accepted_responses[0].data[1], ACK_ACCEPTED)
        self.assertTrue(node.get_telemetry_value("output_connected"))

    def test_invalid_crc_ack_follows_profile(self):
        solar = ModuleNode(SOLAR_PROFILE)
        solar.start(0)
        boost = ModuleNode(BOOST_PROFILE)
        boost.start(0)

        solar_responses, _ = solar.handle_frame(command(SOLAR_PROFILE, 1, False), 0)
        boost_responses, _ = boost.handle_frame(command(BOOST_PROFILE, 1, False), 0)

        self.assertEqual(solar_responses[0].data[1], ACK_REJECTED_CRC)
        self.assertEqual(boost_responses, [])

    def _permitted_generator(self):
        node = ModuleNode(GENERATOR_PROFILE)
        node.start(0)
        node.handle_frame(CanFrame(0x100, bytes(8)), 0)
        responses, _ = node.handle_frame(command(GENERATOR_PROFILE, 6), 0)
        self.assertEqual(responses[0].data[1], ACK_ACCEPTED)
        return node

    def _generating(self, current_a):
        node = self._permitted_generator()
        self.assertTrue(node.pull_cord(100))
        node.handle_frame(CanFrame(0x100, bytes(8)), 1000)
        node.update(1100)
        node.handle_frame(command(GENERATOR_PROFILE, 0, current_a=current_a), 1200)
        return node

    def test_generator_start_permit_waits_for_the_operator(self):
        node = self._permitted_generator()
        for now in range(400, 20_000, 400):
            node.handle_frame(CanFrame(0x100, bytes(8)), now)
            node.update(now)
        self.assertEqual(node.get_telemetry_value("generator_mode"), "Start Permitted")
        self.assertEqual(node.get_telemetry_value("engine_rpm"), 0)
        self.assertEqual(node.get_telemetry_value("bus_current_a"), 0.0)

    def test_generator_runs_after_the_cord_is_pulled(self):
        node = self._permitted_generator()
        self.assertTrue(node.pull_cord(100))
        self.assertEqual(node.get_telemetry_value("generator_mode"), "Warmup")
        self.assertEqual(node.get_telemetry_value("bus_current_a"), 0.0)

        node.handle_frame(CanFrame(0x100, bytes(8)), 1000)
        node.update(1100)
        self.assertEqual(node.get_telemetry_value("generator_mode"), "Generating")
        self.assertTrue(node.get_telemetry_value("main_contactor_closed"))
        self.assertEqual(node.local_state, 3)

    def test_generator_cord_does_nothing_without_a_permit(self):
        node = ModuleNode(GENERATOR_PROFILE)
        node.start(0)
        self.assertFalse(node.pull_cord(0))
        self.assertEqual(node.get_telemetry_value("engine_rpm"), 0)

    def test_generator_start_permit_expires_to_a_fault(self):
        node = self._permitted_generator()
        node.handle_frame(CanFrame(0x100, bytes(8)), GENERATOR_START_PERMIT_MS)
        node.update(GENERATOR_START_PERMIT_MS)
        self.assertEqual(node.local_state, 5)
        self.assertFalse(node.pull_cord(GENERATOR_START_PERMIT_MS))
        frame = node._telemetry_frame(0)
        self.assertEqual(frame.data[7], 5 | 1 << 6)

        node.handle_frame(command(GENERATOR_PROFILE, 5), GENERATOR_START_PERMIT_MS)
        self.assertEqual(node.get_telemetry_value("generator_mode"), "Standby")
        self.assertFalse(node.get_telemetry_value("start_fail"))

    def test_generator_current_follows_the_coordinator_and_is_never_negative(self):
        node = self._generating(12.5)
        self.assertEqual(node.get_telemetry_value("bus_current_a"), 12.5)
        # Mode 3 plus Q_ISOL, 96.00 V, 12.5 A, 2800 RPM
        self.assertEqual(node._telemetry_frame(0).data, bytes.fromhex("80 07 7D 00 F0 0A 26 0B"))
        for requested, expected in ((50.0, 20.8), (0.0, 0.0), (-10.0, 0.0)):
            node.handle_frame(command(GENERATOR_PROFILE, 0, current_a=requested), 1300)
            self.assertEqual(node.get_telemetry_value("bus_current_a"), expected)

        node.handle_frame(command(GENERATOR_PROFILE, 0, False, current_a=9.0), 1400)
        self.assertEqual(node.get_telemetry_value("bus_current_a"), 0.0)

    def test_generator_current_limits(self):
        self.assertEqual(generator_current_limit_a(50, 1799, 96.0), 0.0)
        self.assertEqual(generator_current_limit_a(50, 1800, 96.0), 18.8)  # generator, 1.8 kW
        self.assertEqual(generator_current_limit_a(50, 3600, 96.0), 20.8)  # engine, 2 kW
        self.assertEqual(generator_current_limit_a(50, 3600, 100.8), 19.8)
        self.assertEqual(generator_current_limit_a(50, 3600, 101.65), 9.8)  # half way down the taper
        self.assertEqual(generator_current_limit_a(50, 3600, 102.5), 0.0)

    def test_generator_stop_and_coordinator_loss(self):
        node = self._permitted_generator()
        node.handle_frame(command(GENERATOR_PROFILE, 7), 100)
        self.assertEqual(node.get_telemetry_value("generator_mode"), "Standby")

        node = self._permitted_generator()
        node.update(600)
        self.assertEqual(node.get_telemetry_value("generator_mode"), "Standby")
        self.assertFalse(node.pull_cord(601))

        node = self._generating(10.0)
        node.update(1700)
        self.assertEqual(node.get_telemetry_value("generator_mode"), "Cooldown")
        self.assertEqual(node.get_telemetry_value("bus_current_a"), 0.0)
        self.assertFalse(node.get_telemetry_value("main_contactor_closed"))
        node.update(2700)
        self.assertEqual(node.get_telemetry_value("engine_rpm"), 0)

    def test_generator_fault_stops_the_engine(self):
        node = self._generating(10.0)
        node.inject_fault()
        node.handle_frame(command(GENERATOR_PROFILE, 7), 1300)
        self.assertEqual(node.get_telemetry_value("generator_mode"), "Fault")
        self.assertEqual(node.get_telemetry_value("engine_rpm"), 0)
        self.assertEqual(node.get_telemetry_value("bus_current_a"), 0.0)
        self.assertFalse(node.get_telemetry_value("main_contactor_closed"))

    def test_solar_child_accepts_gateway_forwarded_coordinator_heartbeat(self):
        node = ModuleNode(SOLAR_PROFILE)
        node.start(0)
        node.handle_frame(CanFrame(0x100, bytes(8)), 400)

        self.assertEqual(node.update(600), [])

    def test_profiles_use_registry_ids_without_same_bus_transmitter_collisions(self):
        tx_owners = {}
        for key, profile in MODULE_PROFILES.items():
            for identifier, _ in profile.tx_identifiers:
                tx_owners.setdefault((profile.network, identifier), []).append(key)

        conflicts = {
            bus_id: owners
            for bus_id, owners in tx_owners.items()
            if len(owners) > 1
        }
        self.assertEqual(conflicts, {})
        self.assertEqual(MODULE_PROFILES["battery"].global_node_id, 0x01)
        self.assertEqual(MODULE_PROFILES["boost"].global_node_id, 0x06)
        self.assertEqual(MODULE_PROFILES["generator"].global_node_id, 0x0B)
        self.assertEqual(MODULE_PROFILES["grid_interface"].global_node_id, 0x0D)
        self.assertEqual(MODULE_PROFILES["inverter"].global_node_id, 0x0F)
        self.assertEqual(MODULE_PROFILES["display"].global_node_id, 0x37)
        self.assertEqual(MODULE_PROFILES["solar_gateway"].global_node_id, 0x38)
        self.assertIsNone(SOLAR_PROFILE.global_node_id)
        self.assertEqual(SOLAR_PROFILE.local_address, 1)
        self.assertEqual(SOLAR_PROFILE.control_id, 0x121)
        self.assertEqual(MODULE_PROFILES["battery"].control_id, 0x121)
        self.assertEqual(MODULE_PROFILES["battery"].ack_id, 0x760)
        self.assertEqual(MODULE_PROFILES["battery"].heartbeat_period_ms, 250)
        self.assertEqual(MODULE_PROFILES["generator"].telemetry_period_ms, 500)

    def test_telemetry_validation_enforces_wire_range(self):
        field = next(field for field in GRID_PROFILE.fields if field.key == "grid_frequency_hz")

        self.assertEqual(validate_telemetry_value(field, 60.0), 60.0)
        with self.assertRaises(ValueError):
            validate_telemetry_value(field, 49.9)
        with self.assertRaises(ValueError):
            validate_telemetry_value(field, 75.6)


if __name__ == "__main__":
    unittest.main()
