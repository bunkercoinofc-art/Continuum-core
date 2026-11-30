import unittest
import tempfile
from pathlib import Path
from continuum_core import Queue

class QueueTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name)/"queue.db"
        self.q = Queue(self.path)
    def tearDown(self):
        self.q.close()
        self.tmp.cleanup()
    def test_lifecycle(self):
        ident = self.q.enqueue("hello")
        i,p,t = self.q.claim()
        self.assertEqual((i,p),(ident,"hello"))
        self.assertFalse(self.q.complete(i,"wrong"))
        self.assertTrue(self.q.complete(i,t))
        self.assertIsNone(self.q.claim())
    def test_recovery(self):
        ident = self.q.enqueue("recover")
        i,p,old = self.q.claim()
        with self.q.db:
            self.q.db.execute("UPDATE tasks SET deadline=0 WHERE id=?", (ident,))
        i,p,new = self.q.claim()
        self.assertNotEqual(old,new)
        self.assertFalse(self.q.complete(i,old))
        self.assertTrue(self.q.complete(i,new))
    def test_persistence(self):
        ident = self.q.enqueue("persist")
        self.q.close()
        self.q = Queue(self.path)
        self.assertEqual(self.q.claim()[0],ident)
    def test_invalid_lease(self):
        with self.assertRaises(ValueError):
            self.q.claim(0)

if __name__ == "__main__":
    unittest.main()
