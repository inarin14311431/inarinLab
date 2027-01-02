"""制作事例の対象範囲と測定条件を検査する。"""
import copy
import unittest

import catalog


class CaseTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ids = {r['id']: r for k in catalog.KINDS for r in catalog.load(k)}
        cls.data = catalog.load('live2d/cases')

    def setUp(self):
        self.study = copy.deepcopy(self.data)
        self.case = self.study['cases'][0]
        self.first, self.second = self.case['chapters'][:2]

    def check_error(self, pattern):
        with self.assertRaisesRegex(ValueError, pattern):
            catalog.validate_cases(self.study, self.ids)

    def test_missing(self):
        self.first['researchIds'].pop()
        self.first['metricIds'] = []
        self.check_error('事例から欠落')

    def test_duplicate(self):
        self.second['researchIds'].append(self.first['researchIds'][0])
        self.check_error('章への二重登録')

    def test_wrong_person(self):
        other = self.study['cases'][1]['chapters'][0]
        self.first['researchIds'].append(other['researchIds'][0])
        self.check_error('人物の不一致')

    def test_wrong_chapter(self):
        self.first['metricIds'].append(self.second['metricIds'][0])
        self.check_error('章の指標')

    def test_observation_requires_own_source(self):
        chapter = next(a for a in self.case['chapters'] if a['observations'])
        chapter['observations'][0]['sourceId'] = 'REF-MISSING'
        self.check_error('制作時の所見の出典')

    def test_mixed_tests(self):
        self.study['measurements'][0]['metricIds'].append(self.first['metricIds'][0])
        self.check_error('測定系列・単位')

    def test_mixed_units(self):
        key = self.study['measurements'][0]['metricIds'][0]
        ids = dict(self.ids)
        ids[key] = dict(ids[key], unit='別単位')
        with self.assertRaisesRegex(ValueError, '測定系列・単位'):
            catalog.validate_cases(self.study, ids)

    def test_reversed(self):
        self.study['comparisons'][0]['examples'].reverse()
        self.check_error('比較の章と人物')

    def test_invalid_property(self):
        self.first['score'] = 95
        self.check_error('制作事例')

    def test_navigate_both_ways(self):
        docs = {}
        pages, nav = catalog.render_cases(self.study, self.ids, docs.__setitem__)
        for key, (dest, _) in nav.items():
            path, anchor = dest.split('#')
            self.assertEqual(pages[self.ids[key]['characterId']], path)
            self.assertIn(f'id="{anchor}"', '\n'.join(docs[path]))
            self.assertIn(catalog.ref(path, catalog.target(self.ids[key]), key), '\n'.join(docs[path]))

    def test_later_record(self):
        who = self.case['characterId']
        key = self.first['researchIds'][0]
        ids = self.ids.copy()
        ids[who] = dict(ids[who], relatedResearchIds=ids[who]['relatedResearchIds'] + ['FUTURE'])
        ids['FUTURE'] = dict(ids[key], id='FUTURE', createdAt='9999-01-01')
        docs = {}
        pages, _ = catalog.render_cases(self.study, ids, docs.__setitem__)
        self.assertIn('[FUTURE]', '\n'.join(docs[pages[who]]))


if __name__ == '__main__':
    unittest.main()
