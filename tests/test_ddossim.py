import contextlib
import io
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

from ddossim.cli import main
from ddossim.detect import detect, score
from ddossim.simulate import SCENARIOS, Request, generate


def run(name):
    scenario = SCENARIOS[name]
    requests = generate(scenario)
    return score(requests, detect(requests, scenario.duration))


class ScenarioTest(unittest.TestCase):
    def test_same_seed_gives_same_traffic(self):
        self.assertEqual(generate(SCENARIOS["flood"]), generate(SCENARIOS["flood"]))

    def test_normal_traffic_is_quiet(self):
        result = run("normal")
        self.assertEqual((result.wrongly_blocked, result.false_alarm_seconds), (0, 0))

    def test_flood_sources_are_blocked(self):
        result = run("flood")
        self.assertEqual((result.caught, result.attackers, result.wrongly_blocked), (5, 5, 0))

    def test_distributed_flood_needs_the_total_rule(self):
        result = run("distributed")
        self.assertEqual(result.caught, 0)
        self.assertLessEqual(result.delay, 1)


class DetectorTest(unittest.TestCase):
    def test_limit_is_exact(self):
        def blocked(count):
            return detect([Request(i / 100, "a", False) for i in range(count)], 1).blocked
        self.assertEqual(blocked(50), set())
        self.assertEqual(blocked(51), {"a"})

    def test_no_requests(self):
        self.assertEqual(detect([], 10).flood_seconds, [])


class CliTest(unittest.TestCase):
    def test_charts_are_valid_svg(self):
        with tempfile.TemporaryDirectory() as folder, contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(main(["all", "--charts", folder]), 0)
            files = list(Path(folder).glob("*.svg"))
            self.assertEqual(len(files), 4)
            for file in files:
                ET.parse(file)


if __name__ == "__main__":
    unittest.main()
