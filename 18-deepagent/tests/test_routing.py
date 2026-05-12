import unittest

from mybot_deep.core.config import Config, LLMConfig
from mybot_deep.core.routing import RoutingTable


class RoutingTests(unittest.TestCase):
    def test_routing_tiers(self):
        from pathlib import Path
        import tempfile

        with tempfile.TemporaryDirectory() as td:
            cfg = Config.model_validate(
                {
                    "workspace": str(Path(td)),
                    "llm": LLMConfig(api_key="x").model_dump(),
                    "default_agent": "pickle",
                    "routing": {
                        "bindings": [
                            {"value": "platform-ws:user-123", "agent": "cookie"},
                            {"value": "platform-ws:.*", "agent": "pickle"},
                            {"value": "cron:*", "agent": "cookie"},
                        ]
                    },
                }
            )
            routing = RoutingTable(cfg)
            self.assertEqual(routing.resolve_agent("platform-ws:user-123"), "cookie")
            self.assertEqual(routing.resolve_agent("platform-ws:abc"), "pickle")
            self.assertEqual(routing.resolve_agent("cron:nightly"), "cookie")
            self.assertEqual(routing.resolve_agent("unknown:source"), "pickle")

