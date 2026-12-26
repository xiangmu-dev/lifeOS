"""Offline story generation and archive checks, without a GUI or real save."""
from datetime import date, timedelta
import json
import random
import sqlite3
import unittest
from unittest.mock import patch

from cat_journal import STORIES, has_journal, read_journal
from kitten import Cat


class CatJournalTests(unittest.TestCase):
    def setUp(self):
        calendar = self.enterContext(patch('cat_journal.date', wraps=date))
        self.today = date(2026, 12, 21)
        self.clock = calendar.today
        self.clock.return_value = self.today
        self.day = str(self.today)
        self.db = sqlite3.connect(':memory:')
        self.addCleanup(self.db.close)
        self.db.row_factory = sqlite3.Row
        self.db.executescript('''
            CREATE TABLE diary(day TEXT PRIMARY KEY, body TEXT);
            CREATE TABLE state(task INTEGER, day TEXT, done INTEGER DEFAULT 0,
                alerted INTEGER DEFAULT 0, PRIMARY KEY(task,day));
        ''')
        self.cat = Cat(self.db)

    def note(self, body, day=None):
        with self.db:
            self.db.execute('INSERT OR REPLACE INTO diary VALUES(?,?)', (day or self.day, body))

    def test_lock_before_first_read_and_after_deletion(self):
        for body in (None, '', '  \r\n\t', '\u3000\u200b\ufeff'):
            self.note(body)
            self.assertFalse(has_journal(self.db, self.day))
            self.assertIsNone(read_journal(self.db, self.day))
        for day in ('2026-12-22', '20261221', '2026-12-32'):
            self.note('测试', day)
            self.assertIsNone(read_journal(self.db, day))
            self.assertFalse(has_journal(self.db, day))
        self.note('不会被引用的一句私密文字')
        self.assertFalse(has_journal(self.db, self.day))
        self.assertEqual(self.db.execute('SELECT COUNT(*) FROM kitten').fetchone()[0], 1)
        first = read_journal(self.db, self.day)
        self.assertTrue(has_journal(self.db, self.day))
        self.assertNotIn('私密文字', first)
        self.note('修改个人日记')
        self.assertEqual(read_journal(self.db, self.day), first)
        self.note('   ')
        self.assertIsNone(read_journal(self.db, self.day))
        self.db.execute('DELETE FROM diary WHERE day=?', (self.day,))
        self.assertFalse(has_journal(self.db, self.day))
        self.assertIsNone(read_journal(self.db, self.day))
        self.note('重新记录')
        self.assertEqual(read_journal(self.db, self.day), first)

    def test_pet_save_and_backup_do_not_change_a_page(self):
        self.note('只留在个人日记')
        p = self.cat.read()
        version = self.db.execute('PRAGMA schema_version').fetchone()[0]
        first = read_journal(self.db, self.day)
        self.assertEqual(self.db.execute('PRAGMA schema_version').fetchone()[0], version)
        self.assertEqual(p, self.cat.read())
        self.assertEqual(self.db.execute('SELECT body FROM diary').fetchone()[0], '只留在个人日记')
        p.update(coins=99, name='另一个名字')
        with self.db:
            self.cat.save(p)
        restored = sqlite3.connect(':memory:')
        self.addCleanup(restored.close)
        self.db.backup(restored)
        self.assertTrue(has_journal(restored, self.day))
        self.assertEqual(read_journal(restored, self.day), first)
        self.assertEqual(restored.total_changes, 0)

    def test_current_events_are_not_backdated(self):
        self.note('今天')
        past = str(self.today - timedelta(days=1))
        self.note('昨天', past)
        with self.db:
            self.cat.save(dict(daily=dict(day=self.day, count=37, chosen='double'),
                               equipment={'weapon': 'star_blade'},
                               boss=dict(week=self.day, id='moon', hp=0), name='小纽扣'))
        self.assertIn('月影蝠王', read_journal(self.db, self.day))
        for word in ('月影蝠王', '黄金鱼塘', '星辉长剑', '37', '小纽扣'):
            self.assertNotIn(word, read_journal(self.db, past))
        tomorrow = self.today + timedelta(days=1)
        self.clock.return_value = tomorrow
        self.note('第二天', str(tomorrow))
        self.assertNotIn('月影蝠王', read_journal(self.db, str(tomorrow)))

    def test_contextual_plots(self):
        for values, word in [
            (dict(daily=dict(day=self.day, chosen='double')), '黄金鱼塘'),
            (dict(daily=dict(day=self.day, count=37)), '37'),
            (dict(equipment={'weapon': 'star_blade'}), '星辉长剑'),
            (dict(name='小纽扣'), '小纽扣'),
        ]:
            with self.subTest(word=word):
                with self.db:
                    self.db.execute('DELETE FROM kitten WHERE id<0')
                    self.cat.save(values)
                self.note('内容与选题无关')
                self.assertIn(word, read_journal(self.db, self.day))

    def test_each_ending_fits_the_page(self):
        words = dict(place='棉花糖小巷', pal='花栗鼠', count=876, card='黄金鱼塘',
                     gear='星辉战甲', boss='苔角巨兽', name='一二三四五六七八')
        samples = [(opening + ending).format(**words) for group in STORIES.values()
                   for opening, *endings in group for ending in endings]
        self.assertTrue(all(15 <= len(s) <= 60 for s in samples))
        self.assertEqual(len(samples), len(set(samples)))

    def test_years_of_distinct_short_stories(self):
        days = [str(self.today - timedelta(days=i)) for i in range(1, 731)]
        # Exercise forward and reverse reading plus revisiting a missed day.
        tail = days[365:]
        random.Random(42).shuffle(tail)
        pages = {}
        for day in days[:365] + tail:
            self.note('同一份正文', day)
            pages[day] = read_journal(self.db, day)
        self.assertEqual(len(set(pages.values())), len(days))
        self.assertTrue(all(15 <= len(s) <= 60 for s in pages.values()))
        cycle = len(STORIES['trip'])
        data = self.db.execute('SELECT data FROM kitten WHERE id<0 ORDER BY id LIMIT ?', (2 * cycle,))
        stories = [json.loads(row[0]) for row in data]
        self.assertEqual(len({s['plot'] for s in stories[:cycle]}), cycle)
        self.assertEqual(len({(s['plot'], s['ending']) for s in stories}), 2 * cycle)
        for day in days:
            self.assertEqual(read_journal(self.db, day), pages[day])


if __name__ == '__main__':
    unittest.main()
