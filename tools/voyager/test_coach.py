"""Coach rules on synthetic logs. Run: PYTHONPATH=tools:tools/voyager python3 -m unittest tools/voyager/test_coach.py"""
import json
import tempfile
import unittest
from pathlib import Path

import coach
from coach import HOUR

NOON = 6220800  # day 1, 12:00


def city(tick, fit=10, home=10, transport=None, at=0.0):
    return {'observed': at or tick, 'ticks': str(tick), 'stage': 'CityView', 'fit': fit,
            'at_base_including_docked': home, 'transport': transport or {}}


def alert(tick, name):
    return {'observed': tick, 'ticks': str(tick), 'stage': 'AlertScreen', 'alert_building': name}


def truth(tick, crew, relation=60, listed=None):
    detail = '|'.join(f'{b}:crew={n}' for b, n in crew.items()) or '-'
    return {'observed': tick, 'ticks': str(tick), 'stage': 'CityView', 'checkpoint': {},
            'buildings': str(len(crew) if listed is None else listed), 'crew_first_12': detail,
            'government_relation': str(relation)}


def rules(c):
    return [f['rule'] for f in c.findings]


class Rules(unittest.TestCase):
    def test_alert_judged_against_ground_truth(self):
        c = coach.Coach()
        c.private(truth(NOON, {'BUILDING_EDEN_MANSIONS': 2}))
        c.public(alert(NOON + 10, 'Eden_Mansions'))
        c.public(alert(NOON + 20, 'Acropolis_Apartments'))
        self.assertEqual(rules(c), ['drop', 'real_alert', 'stale_alert'])
        self.assertIn('BUILDING_ACROPOLIS_APARTMENTS', c.findings[2]['text'])
        self.assertEqual((c.findings[0]['day'], c.findings[0]['hour']), (1, 12))

    def test_unlisted_building_is_unknown_not_stale(self):
        # Thirteen infested buildings: the engine lists twelve, so an absent one may hold aliens.
        crew = {f'BUILDING_B{i}': 1 for i in range(12)}
        c = coach.Coach()
        c.private(truth(NOON, crew, listed=13))
        c.public(alert(NOON + 10, 'Elsewhere'))
        self.assertNotIn('stale_alert', rules(c))
        self.assertNotIn('real_alert', rules(c))

    def test_lingering_only_without_a_fight(self):
        c = coach.Coach()
        c.private(truth(NOON, {'BUILDING_A': 3, 'BUILDING_B': 1}))
        c.public(alert(NOON + 1, 'B'))
        c.public({'observed': NOON + 2, 'ticks': str(NOON + 2), 'stage': 'BattleView'})
        c.private(truth(NOON + 5 * HOUR, {'BUILDING_A': 3, 'BUILDING_B': 1}))
        self.assertNotIn('lingering', rules(c))
        c.private(truth(NOON + 6 * HOUR, {'BUILDING_A': 3, 'BUILDING_B': 1}))
        lingering = [f for f in c.findings if f['rule'] == 'lingering']
        self.assertEqual([f['evidence']['since'] for f in lingering], [NOON])
        self.assertIn('BUILDING_A', lingering[0]['text'])

    def test_cleared_building_resets_its_clock(self):
        c = coach.Coach()
        c.private(truth(NOON, {'BUILDING_A': 3}))
        c.private(truth(NOON + 4 * HOUR, {}))
        c.private(truth(NOON + 5 * HOUR, {'BUILDING_A': 1}))
        c.private(truth(NOON + 9 * HOUR, {'BUILDING_A': 1}))
        self.assertNotIn('lingering', rules(c))
        self.assertEqual(rules(c).count('drop'), 2)

    def test_oversized_squad(self):
        for aboard, expected in [(4, []), (5, ['oversized_squad'])]:
            c = coach.Coach()
            c.private(truth(NOON, {'BUILDING_A': 2}))
            c.public(alert(NOON + 1, 'A'))
            c.public(city(NOON + 2, transport={'V1': {'aboard': aboard, 'at': None, 'home': False}}))
            self.assertEqual([r for r in rules(c) if r == 'oversized_squad'], expected, aboard)

    def test_relation_marks_reported_per_crossing(self):
        # 30 -> -1 crosses 25 and 0; recovering to 5 and falling to -2 crosses 0 again.
        c = coach.Coach()
        for i, relation in enumerate([30, -1, 5, -2, -3]):
            c.private(truth(NOON + i, {}, relation=relation))
        found = [(f['evidence']['from'], f['evidence']['to']) for f in c.findings if f['rule'] == 'relation']
        self.assertEqual(found, [(30, -1), (30, -1), (5, -2)])

    def test_runway_and_drop_craft_from_checkpoint(self):
        c = coach.Coach()
        point = {'file': 'city-1.save', 'full_weeks_static': 3, 'payroll': 1, 'upkeep': 1,
                 'weekly_net_at_current_income': -1, 'human_city_ufos': {
                     'V1': {'type': 'Transporter', 'deposit_capacity': 6},
                     'V2': {'type': 'Probe', 'deposit_capacity': 0}}}
        c.private({**truth(NOON, {}), 'checkpoint': point})
        c.private(truth(NOON + 1, {'BUILDING_A': 2}))
        self.assertEqual(rules(c), ['runway', 'drop'])
        self.assertEqual(c.drops, {'Transporter': 1})


class Replay(unittest.TestCase):
    def test_logs_merged_in_observed_order(self):
        # The alert is logged publicly after the privileged sample that shows the aliens; read
        # in file order (public first) it would be judged stale.
        with tempfile.TemporaryDirectory() as tmp:
            pub, priv = Path(tmp) / 'pub.jsonl', Path(tmp) / 'priv.jsonl'
            pub.write_text(json.dumps(alert(NOON + 10, 'A')) + '\n')
            later = json.dumps(truth(NOON + 20, {'BUILDING_A': 1}))
            priv.write_text(json.dumps(truth(NOON, {'BUILDING_A': 1})) + '\n' + later[:15])
            c = coach.Coach()
            sources = [('public', coach.Follow(pub)), ('private', coach.Follow(priv))]
            self.assertEqual(coach.step(c, sources), 2)
            self.assertEqual(rules(c), ['drop', 'real_alert'])
            with priv.open('a') as f:
                f.write(later[15:] + '\n')
            self.assertEqual(coach.step(c, sources), 1)
            self.assertEqual(rules(c), ['drop', 'real_alert'])


if __name__ == '__main__':
    unittest.main()
