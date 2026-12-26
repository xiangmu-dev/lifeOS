"""Adventure rules and save integration. Run with python test_adventure.py."""
import sqlite3
import unittest
from datetime import date, timedelta
from unittest.mock import patch

from adventure import CARDS, ITEMS, Reward, apply_hex, level_info, stats, boss_health
from kitten import Cat
from lifeos import Store


class AdventureTest(unittest.TestCase):
    def setUp(self):
        calendar = self.enterContext(patch('kitten.date', wraps=date))
        self.clock = calendar.today
        self.today = date(2024, 12, 30)  # Monday of a week spanning two years.
        self.clock.return_value = self.today
        self.day = str(self.today)
        self.db = Store(':memory:').db
        self.addCleanup(self.db.close)
        self.cat = Cat(self.db)

    def update(self, **changes):
        p = self.cat.read()
        p.update(changes)
        with self.db:
            self.cat.save(p)

    def test_upgrade_keeps_completed_tasks_and_cat(self):
        old = dict(day=self.day, fed=self.day, played='', name='栗子', sound=False,
                   coins=73, xp=120, bond=30, 猫粮=2, 药品=1, 逗猫棒=0,
                   dead=False, sick=False, owned=['草帽'], gear='草帽', event='你好')
        with self.db:
            self.cat.save(old)
            self.db.execute('INSERT INTO state(task,day,done) VALUES(1,?,1)', (self.day,))
        cat = Cat(self.db)
        p = cat.read()
        self.assertEqual({k: p[k] for k in old}, old)
        self.assertEqual(len(cat.quests(self.day)), 3)
        self.assertEqual(p['boss']['week'], self.day)
        cat.toggle(1, self.day, 0)
        cat.toggle(1, self.day, 1)
        self.assertIsNone(cat.last_reward)
        self.assertEqual(cat.read(), p)

    def test_restart_midnight_and_monday(self):
        cat = self.cat
        daily = cat.read()['daily']
        self.assertEqual(len(set(daily['quests'])), 3)
        self.assertEqual(len(set(daily['offers'])), 3)
        self.assertEqual(len({CARDS[k]['tier'] for k in daily['offers']}), 1)
        self.assertEqual(Cat(self.db).read()['daily'], daily)
        a, b, _ = daily['offers']
        cat.pick(self.day, next(k for k in CARDS if k not in daily['offers']))
        self.assertFalse(cat.read()['daily']['chosen'])
        cat.pick(self.day, a)
        cat.pick(self.day, b)
        cat.toggle(-2, self.day, 1)
        cat = Cat(self.db)
        saved = cat.read()
        self.assertEqual(saved['daily']['chosen'], a)
        self.assertEqual([q['completed'] for q in cat.quests(self.day)], [0, 1, 0])
        self.assertLess(saved['boss']['hp'], saved['boss']['maximum'])

        self.clock.return_value = date(2025, 1, 1)
        cat.pick(self.day, a)  # A pack left open over midnight.
        fresh = cat.read()
        self.assertEqual(fresh['daily']['day'], '2025-01-01')
        self.assertFalse(fresh['daily']['chosen'])
        self.assertEqual(fresh['daily']['boosted'], 0)
        self.assertTrue(set(fresh['daily']['quests']).isdisjoint(daily['quests']))
        self.assertNotEqual(set(fresh['daily']['offers']), set(daily['offers']))
        self.assertEqual(fresh['boss'], saved['boss'])
        self.assertFalse(any(q['completed'] for q in cat.quests('2025-01-01')))
        cat.toggle(-2, '2025-01-01', 1)
        self.assertEqual(cat.last_reward.coins, 7)

        self.clock.return_value = date(2025, 1, 5)
        self.update(fed='2025-01-05')
        sunday = Cat(self.db).read()['boss']
        self.assertEqual(sunday['week'], self.day)
        self.clock.return_value += timedelta(days=1)
        monday = Cat(self.db).read()['boss']
        self.assertEqual(monday['week'], '2025-01-06')
        self.assertNotEqual(monday['id'], sunday['id'])
        self.assertEqual(monday['hp'], monday['maximum'])

    def test_invalid_dates_and_quest_ids(self):
        before = self.cat.read()
        for key, day in ((-1, '2024-12-29'), (-4, self.day), (1, '2024-12-31')):
            self.cat.toggle(key, day, 1)
        self.assertFalse(self.db.execute('SELECT * FROM state').fetchall())
        self.cat.toggle(1, '2024-12-29', 1)  # Backdating a personal task is allowed.
        self.assertEqual(self.db.execute('SELECT done FROM state').fetchone()[0], 1)
        self.assertFalse(self.db.execute('SELECT * FROM paid').fetchall())
        self.assertEqual(self.cat.read(), before)

    def test_rollback_and_undo(self):
        before = self.cat.read()
        with patch.object(self.cat, 'save', side_effect=sqlite3.OperationalError):
            with self.assertRaises(sqlite3.OperationalError):
                self.cat.toggle(-1, self.day, 1)
        self.assertEqual(self.cat.read(), before)
        self.assertFalse(self.db.execute('SELECT * FROM state').fetchall())
        for key in (-1, 1):
            self.cat.toggle(key, self.day, 1)
            self.assertIsNotNone(self.cat.last_reward)
            earned = self.cat.read()
            self.cat.toggle(key, self.day, 0)
            cat = Cat(self.db)
            cat.toggle(key, self.day, 1)
            self.assertIsNone(cat.last_reward)
            self.assertEqual(cat.read(), earned)
        self.assertEqual(earned['daily']['count'], 2)
        self.assertEqual(earned['bond'], 2)

    def test_equipment_and_growth(self):
        cat = self.cat
        cat.equip('bronze_blade')
        self.assertEqual(cat.read()['coins'], 8)
        self.assertFalse(cat.read().get('equipment'))
        self.update(coins=200, xp=14, gear='草帽')
        for item in ('bronze_blade', 'bronze_mail', 'bronze_bell'):
            cat.equip(item)
        p = Cat(self.db).read()
        self.assertEqual(p['gear'], '草帽')
        self.assertEqual(p['coins'], 150)
        self.assertEqual(stats(p), dict(attack=15, xp=4, coins=6, suit='铜叶'))
        cat.equip('star_blade')
        self.assertEqual(stats(cat.read())['suit'], '')
        cat.equip('star_blade')
        self.assertNotIn('weapon', cat.read()['equipment'])
        cat.equip('bronze_blade')
        self.assertEqual(cat.read()['coins'], 85)
        self.assertEqual(len(cat.read()['armory']), 4)

        daily = p['daily']
        daily['offers'] = ['double', 'burst', 'jackpot']
        self.update(daily=daily)
        cat.pick(self.day, 'double')
        cat.toggle(-1, self.day, 1)
        self.assertEqual(cat.last_reward.coins, 16)
        self.assertEqual(cat.last_reward.level_up, 2)
        self.assertEqual(level_info(cat.read()['xp']), (2, 5, 20))
        self.assertEqual(stats(cat.read())['attack'], 16)

    def test_hex_effects(self):
        # Each tuple holds the card, trigger number and expected payout.
        cases = [
            ('purse', 1, Reward(8, 3, 8)), ('study', 1, Reward(5, 6, 8)),
            ('claw', 1, Reward(5, 3, 15)), ('lunch', 1, Reward(6, 3, 8, 1)),
            ('combo', 1, Reward(5, 4, 8)), ('combo', 2, Reward(11, 4, 18)),
            ('echo', 1, Reward(7, 5, 8)), ('ramp', 3, Reward(5, 6, 11)),
            ('ramp', 8, Reward(5, 9, 14)), ('double', 1, Reward(10, 3, 8)),
            ('burst', 1, Reward(5, 7, 16)), ('jackpot', 1, Reward(14, 4, 8)),
        ]
        with patch('adventure.random.randint', side_effect=[9, 1]):
            for card, n, expected in cases:
                with self.subTest(card=card, n=n):
                    reward = Reward(5, 3, 8)
                    apply_hex(card, n, reward)
                    self.assertEqual(reward, expected)
        reward = Reward(5, 3, 0)
        apply_hex('claw', 2, reward)
        self.assertEqual(reward, Reward(8, 3, 0))
        for key, expected in [('errand', Reward(8, 8, 8)), ('nova', Reward(10, 8, 16))]:
            reward = Reward(7, 5, 8)
            apply_hex(key, 1, reward, quest=True)
            self.assertEqual(reward, expected)

    def test_combo_counts_only_new_rewards_after_choice(self):
        p = self.cat.read()
        p['daily']['offers'] = ['echo', 'combo', 'lunch']
        p['boss']['id'] = 'tide'
        self.update(daily=p['daily'], boss=p['boss'])
        self.cat.toggle(1, self.day, 1)
        self.cat.pick(self.day, 'combo')
        self.cat.toggle(2, self.day, 1)
        # The water boss counts the second task. Combo counts its first.
        self.assertEqual(self.cat.last_reward, Reward(5, 4, 14))
        self.cat.toggle(2, self.day, 0)
        self.cat.toggle(2, self.day, 1)
        cat = Cat(self.db)
        cat.toggle(3, self.day, 1)
        self.assertEqual(cat.last_reward, Reward(11, 4, 18))
        self.assertEqual(cat.read()['daily']['boosted'], 2)

    def test_weekly_difficulty_and_upgrade(self):
        p = self.cat.read()
        self.assertEqual(p['boss']['maximum'], 364)
        p['equipment'] = dict(weapon='star_blade', armor='star_mail', charm='star_bell')
        self.assertGreater(boss_health(p, 7), 4 * 6 * stats(p)['attack'])
        self.assertLess(boss_health(p, 3), boss_health(p, 7))
        boss = p['boss']
        boss.pop('balance')
        boss.update(maximum=112, hp=72)
        self.update(boss=boss)
        migrated = Cat(self.db).read()['boss']
        self.assertEqual(migrated['maximum'] - migrated['hp'], 40)
        self.assertGreater(migrated['hp'], 72)
        self.assertEqual(migrated, Cat(self.db).read()['boss'])
        boss.update(hp=0, loot='star_bell')
        self.update(boss=boss)
        cleared = Cat(self.db).read()['boss']
        self.assertEqual((cleared['hp'],cleared['loot']), (0,'star_bell'))

    def test_sunday_first_visit_can_win_with_three_quests(self):
        sunday = date(2025, 1, 12)
        self.clock.return_value = sunday
        self.update(day=str(sunday), fed=str(sunday))
        cat = Cat(self.db)
        for q in cat.quests(str(sunday)):
            cat.toggle(q['id'], str(sunday), 1)
        p = cat.read()
        self.assertEqual(p['boss']['hp'], 0)
        self.assertEqual(sum(p['trophies'].values()), 1)
        self.assertEqual(len(p['armory']), 1)

    def test_victory_and_duplicate_loot(self):
        for full in (False, True):
            with self.subTest(full=full):
                boss = self.cat.read()['boss']
                boss.update(hp=1, loot='')
                owned = list(ITEMS)
                if not full:
                    owned.remove('star_bell')
                self.update(boss=boss, armory=owned, trophies={})
                key = 3 if full else 1
                self.cat.toggle(key, self.day, 1)
                r = self.cat.last_reward
                self.assertTrue(r.victory)
                self.assertEqual((r.damage, r.coins, r.xp, r.food), (1, 35, 21, 3 if full else 0))
                saved = Cat(self.db).read()
                self.assertCountEqual(saved['armory'], ITEMS.keys())
                self.assertEqual(saved['boss']['loot'], '' if full else 'star_bell')
                self.assertEqual(saved['boss']['hp'], 0)
                self.cat.toggle(key, self.day, 0)
                self.cat.toggle(key, self.day, 1)
                self.assertEqual(self.cat.read(), saved)
                self.cat.toggle(key + 1, self.day, 1)
                self.assertEqual(self.cat.last_reward.damage, 0)
                self.assertEqual(self.cat.last_reward.coins, 5)
                self.assertEqual(self.cat.read()['trophies'], {boss['id']: 1})

    def test_death_and_readoption(self):
        self.update(coins=50, xp=40)
        self.cat.equip('bronze_blade')
        self.clock.return_value += timedelta(days=7)
        dead = self.cat.advance(self.clock.return_value)
        self.assertTrue(dead['dead'])
        self.clock.return_value += timedelta(days=1)
        day = str(self.clock.return_value)
        self.cat.toggle(1, day, 1)
        self.assertEqual(self.cat.last_reward, Reward(5))
        self.assertEqual(self.cat.read()['boss'], dead['boss'])
        self.assertEqual(self.cat.read()['xp'], 40)
        self.cat.act('重新领养')
        adopted = self.cat.read()
        self.assertEqual(adopted['fed'], day)
        self.assertEqual(adopted['xp'], 0)
        self.assertEqual(adopted['equipment'], dead['equipment'])
        self.assertEqual(adopted['coins'], dead['coins'] + 5)
        self.cat.toggle(2, day, 1)
        self.assertGreaterEqual(self.cat.last_reward.damage, 11)


if __name__ == '__main__':
    unittest.main()
