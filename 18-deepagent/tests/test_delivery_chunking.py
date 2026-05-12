import unittest

from mybot_deep.server.delivery_worker import DeliveryWorker


class DummyEventBus:
    def subscribe(self, *_args, **_kwargs):
        return None

    def ack(self, *_args, **_kwargs):
        return None


class DummyAffinity:
    def get_source_by_session(self, _session_id):
        return "platform-cli:cli-user"


class DummyContext:
    def __init__(self):
        self.eventbus = DummyEventBus()
        self.affinity = DummyAffinity()


class DeliveryChunkTests(unittest.TestCase):
    def test_chunking_splits_large_message(self):
        worker = DeliveryWorker(DummyContext())
        chunks = worker._chunk("a" * 8000, size=3500)
        self.assertEqual(len(chunks), 3)
        self.assertEqual(len(chunks[0]), 3500)
        self.assertEqual(len(chunks[1]), 3500)
        self.assertEqual(len(chunks[2]), 1000)

