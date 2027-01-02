import contextlib
import hashlib
import io
import json
import os
from pathlib import Path
import tempfile
import unittest
from argparse import Namespace

import storage


class StorageTest(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.base = Path(t.name).resolve()
        self.root = self.base/'tree'
        (self.root/'downloads').mkdir(parents=True)
        self.a = self.root/'downloads'/'sample.zip'
        self.b = self.root/'original.zip'
        self.a.write_bytes(b'copy')
        self.b.write_bytes(b'copy')
        self.row = dict(remove='downloads/sample.zip', keep='original.zip', bytes=4,
                        sha256=hashlib.sha256(b'copy').hexdigest(),
                        review='unreferenced-copy', reason='unit test')

    def execute(self, rows, apply=False):
        plan = self.base/'plan.json'
        plan.write_text(json.dumps(rows), encoding='utf8')
        out = self.base/('done' if apply else 'trial')
        with contextlib.redirect_stdout(io.StringIO()):
            storage.cleanup(Namespace(plan=plan, root=self.root, out=out, apply=apply))
        return out

    def test_default_and_apply(self):
        self.execute([self.row])
        self.assertEqual(self.a.read_bytes(), b'copy')
        out = self.execute([self.row], True)
        self.assertFalse(self.a.exists())
        self.assertEqual(self.b.read_bytes(), b'copy')
        self.assertEqual(json.loads((out/'restore.json').read_text(encoding='utf8')), [self.row])

    def test_changed_same_size(self):
        self.b.write_bytes(b'else')
        with self.assertRaises(ValueError):
            self.execute([self.row], True)
        self.assertTrue(self.a.is_file())

    def test_path_escape_and_repository(self):
        for name in ['../original.zip', 'a/../original.zip', '/tmp/z', 'a\\b', 'c:/b']:
            with self.assertRaises(ValueError):
                storage.checked_file(self.root, name)
        (self.a.parent/'.git').touch()
        with self.assertRaises(ValueError):
            self.execute([self.row], True)

    def test_protected_format_and_chain(self):
        vrm = self.a.with_suffix('.vrm')
        vrm.write_bytes(b'copy')
        with self.assertRaises(ValueError):
            storage.check_pair(self.root, dict(self.row, remove='downloads/sample.vrm'))
        with self.assertRaises(ValueError):
            self.execute([self.row, dict(self.row, remove='original.zip')], True)
        self.assertTrue(self.a.is_file())

    def test_hardlinks_exclusions_and_different_content(self):
        (self.root/'different.zip').write_bytes(b'diff')
        (self.root/'skip').write_bytes(b'copy')
        try:
            os.link(self.b, self.root/'alias.zip')
        except OSError:
            self.skipTest('no hardlink support')
        out = self.base/'out'
        with contextlib.redirect_stdout(io.StringIO()):
            storage.scan(Namespace(root=self.root, out=out, exclude=['skip'],
                                   hash_all=False, sizes_only=False, jobs=2))
        stats = json.loads((out/'summary.json').read_text(encoding='utf8'))
        self.assertEqual((stats['files'], stats['extra_files'], stats['extra_paths'],
                          stats['extra_bytes']), (4, 1, 2, 4))
        with self.assertRaises(ValueError):
            storage.check_pair(self.root, self.row)
