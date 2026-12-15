"""Offline boundary tests. Fixtures are created in temporary folders; no game or run data needed.

Run: PYTHONPATH=tools:tools/voyager python3 -m unittest tools/voyager/test_boundary.py
"""
import socket
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

import observer
import watch_city as city

POLICY = city.POLICY.read_text()
# Shaped like a city.jsonl record: the clock plus snapshot(), as harness strings.
STATE = {'ticks': '1175040', 'balance': '612340', 'income': '0', 'score': '38', 'funding_cut': '0',
         'labs': 'skill=24:RESEARCH_ALIEN_GAS(102/300)', 'busy': '2', 'available_topics': '5',
         'fit': '10', 'home': '10', 'crew': {}}


class Boundary(unittest.TestCase):
    def test_private_files_and_network_denied(self):
        with tempfile.TemporaryDirectory() as tmp:
            files = [Path(tmp) / 'private-novice-901' / 'latest.json', Path(tmp) / 'run' / 'delivery.save']
            for path in files:
                path.parent.mkdir(mode=0o700)
                path.write_bytes(b'{"tactical": 1}')
                with path.open('rb') as f:
                    self.assertTrue(f.read(1))
            with socket.socket() as listener:
                listener.bind(('127.0.0.1', 0))
                listener.listen()
                with socket.create_connection(listener.getsockname()):
                    listener.accept()[0].close()
                probe = '''
import socket
for op in [lambda: open(%r), lambda: open(%r), lambda: socket.socket().connect(%r)]:
    try:
        op()
    except PermissionError:
        print('denied')
''' % (str(files[0]), str(files[1]), listener.getsockname())
                with city.player(probe) as child:
                    self.assertEqual(child.communicate(timeout=4)[0], b'denied\n' * 3)
                    self.assertEqual(child.returncode, 0)

    def test_city_decisions(self):
        frame = dict(stage='CityView', ufos_on_screen=False, busy=2, funding_cut=False)
        with city.player(POLICY) as child:
            self.assertEqual(city.decide(child, frame), b'advance\n')
            self.assertEqual(city.decide(child, frame), b'continue\n')
            for change in [dict(busy=1), dict(funding_cut=True), dict(ufos_on_screen=True)]:
                self.assertEqual(city.decide(child, frame | change), b'review\n')
            notice = dict(stage='NotificationScreen', notice=city.DELIVERY.split('=', 1)[1])
            self.assertEqual(city.decide(child, notice), b'ack_delivery\n')
            self.assertEqual(city.decide(child, notice | {'notice': 'Other'}), b'review\n')

    def test_controller(self):
        for source, expected in [(POLICY, 1), ('input(); print("gs infiltrated")', 0)]:
            h = Mock()
            h.status.return_value.stage = 'CityView'
            h.gs.return_value = {'ticks': STATE['ticks']}
            h.screen_craft.side_effect = [[], [(1, 2, False)]]
            with tempfile.TemporaryDirectory() as tmp, patch.object(city, 'RUN', Path(tmp)), \
                    patch.object(city, 'snapshot', return_value=STATE), city.player(source) as child:
                city.watch(h, Mock(h=h), child)
            self.assertEqual(h.key.call_count, expected)
            self.assertEqual(h.ok.call_count, expected)
            self.assertTrue(all(c.args == ('time',) for c in h.gs.call_args_list))
            h.send.assert_not_called()
            h.control.assert_not_called()

    def test_harness_commands_approved(self):
        run = city.RUN
        reads = ['status', 'gs funds', 'control TEXT_NOTIFICATION get']
        actions = ['control BUTTON_RESUME', 'key 4', f'save {run}/city-1175040.save',
                   f'screenshot {run}/watch-1.png']
        refused = ['key 9', 'click 10 10', 'control BUTTON_RESUME set 1', 'action research',
                   f'save {run}/../city-1.save', '/tmp/x.save', 'save /tmp/city-1.save',
                   'gs time\nkey 5', 'gs time key', 'quit', '']
        for approved, allowed in [(observer.read_only, reads), (city.approved, reads + actions)]:
            h = observer.Guarded(approved)
            with patch.object(observer.Harness, 'send', return_value='OK') as sent:
                for line in allowed:
                    self.assertEqual(h.send(line), 'OK')
                for line in refused + [x for x in actions if x not in allowed]:
                    with self.assertRaises(observer.HarnessError, msg=line):
                        h.send(line)
            self.assertEqual([c.args[0] for c in sent.call_args_list], allowed)


if __name__ == '__main__':
    unittest.main()
