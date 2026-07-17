import unittest
from app.main import app

class TestMain(unittest.TestCase):
    def test_home(self):
        client = app.test_client()
        r = client.get('/')
        self.assertEqual(r.status_code, 200)
