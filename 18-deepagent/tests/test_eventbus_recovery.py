import asyncio
import json
import unittest

from mybot_deep.core.eventbus import EventBus
from mybot_deep.core.events import OutboundEvent


class DummyContext:
    pass


class EventBusRecoveryTests(unittest.TestCase):
    def test_eventbus_ack_removes_pending(self):
        from pathlib import Path
        import tempfile

        with tempfile.TemporaryDirectory() as td:
            bus = EventBus(DummyContext(), Path(td))
            event = OutboundEvent(session_id="s1", source="platform-cli:cli-user", content="hello", timestamp=1.0)
            file = bus.pending_dir / "1.0_s1.json"
            file.write_text(json.dumps(event.to_dict()), encoding="utf-8")
            self.assertTrue(file.exists())
            bus.ack(event)
            self.assertFalse(file.exists())

    def test_eventbus_recover_dispatches(self):
        from pathlib import Path
        import tempfile

        with tempfile.TemporaryDirectory() as td:
            bus = EventBus(DummyContext(), Path(td))
            event = OutboundEvent(session_id="s2", source="platform-cli:cli-user", content="hello", timestamp=2.0)
            file = bus.pending_dir / "2.0_s2.json"
            file.write_text(json.dumps(event.to_dict()), encoding="utf-8")
            called = {"ok": False}

            async def handle(evt):
                called["ok"] = evt.session_id == "s2"

            bus.subscribe(OutboundEvent, handle)
            asyncio.run(bus._recover())
            self.assertTrue(called["ok"])

