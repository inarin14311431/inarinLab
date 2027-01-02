"""台帳の誤編集を原本に触れず検出する。"""
import copy
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import catalog


class CatalogTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = {k: catalog.load(k) for k in ('schema', *catalog.KINDS)}

    def broken(self, kind, mutate, error):
        snapshot = self.data.copy()
        snapshot[kind] = copy.deepcopy(self.data[kind])
        mutate(snapshot[kind])
        with patch.object(catalog, 'load', side_effect=snapshot.__getitem__):
            with self.assertRaisesRegex(ValueError, error):
                catalog.validate()

    def test_duplicate(self):
        self.broken('characters', lambda a: a.append(a[0]), 'ID重複')

    def test_bad_source(self):
        self.broken('experiments', lambda a: a[0]['sourceIds'].append('BAD-REF'), 'BAD-REF')

    def test_value_requires_number(self):
        self.broken('metrics', lambda a: a[0].update(value='95点目標'), 'number')

    def test_local_path(self):
        self.broken('characters', lambda a: a[0].update(paths=['file:' + '///example']), '公開範囲')

    def test_invalid_status(self):
        self.broken('experiments', lambda a: a[0].update(status=['たぶん成功']), 'たぶん成功')

    def test_bad_character(self):
        self.broken('experiments', lambda a: a[0].update(characterId='NO-CHARACTER'), 'NO-CHARACTER')

    def test_missing_condition(self):
        self.broken('metrics', lambda a: a[0].update(condition='未確認'), '条件欠落')

    def test_bad_measurement_owner(self):
        def reassign(rows):
            old = rows[0]['experimentId']
            rows[0]['experimentId'] = next(
                r['id'] for r in self.data['experiments'] if r['id'] != old)
        self.broken('metrics', reassign, '実測の所属|測定条件')

    def test_self_reference(self):
        self.broken('experiments', lambda a: a[0].update(relatedResearchIds=[a[0]['id']]), '自己参照')

    def test_markdown_link(self):
        with TemporaryDirectory() as tmp, patch.object(catalog, 'ROOT', Path(tmp)):
            (Path(tmp)/'INDEX.md').write_text('[検査](absent.md)', encoding='utf8')
            with self.assertRaisesRegex(ValueError, 'absent.md'):
                catalog.check_files({}, {}, False)

    def test_stale_markdown(self):
        with TemporaryDirectory() as tmp, patch.object(catalog, 'ROOT', Path(tmp)):
            with self.assertRaisesRegex(ValueError, '未生成'):
                catalog.check_files({}, {'INDEX.md':'new'}, False)


if __name__ == '__main__':
    unittest.main()
