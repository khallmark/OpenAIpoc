"""Coach: compares what the sandboxed player saw and did with the privileged ground truth.

Reads the public observer's log (RUN/strategy/events.jsonl) and the privileged diagnostics log
(PRIVATE/events.jsonl) and writes findings to PRIVATE/coach/. It never connects to the game.
Each finding names the evidence, the signal a player could have seen, and a proposal for the
deterministic player. Findings are for people improving the player; they are never its input.

Run beside a campaign:  PYTHONPATH=tools:tools/voyager python3 tools/voyager/coach.py
Replay a finished run:  ... coach.py --once
"""
import json
import os
import sys
import time
from pathlib import Path

from diagnostics import PRIVATE, inside
from observer import RUN

HOUR = 144 * 3600              # game ticks
LINGER_HOURS = 6               # an infested building left this long without a fight is a miss
RUNWAY_WEEKS = 6               # 01-opening-economy-bases.md: keep six weeks of burn
SMALL_SQUAD = 4                # early incidents were won with four soldiers
RELATION_MARKS = (25, 0, -25, -40)   # funding is cut below -50


def crews(detail):
    """'B1:crew=3|B2:crew=1' -> {'B1': 3, 'B2': 1}. The engine lists the first 12 only."""
    out = {}
    for item in (detail or '-').split('|'):
        name, _, crew = item.partition(':crew=')
        if crew.isdigit():
            out[name] = int(crew)
    return out


def building_id(alert_name):
    """The AlertScreen names a building ('Eden_Mansions'); diagnostics use its id."""
    return 'BUILDING_' + alert_name.upper()


class Coach:
    def __init__(self):
        self.findings = []
        self.keys = set()
        self.infested = {}         # building id -> first tick seen infested
        self.crew = {}             # building id -> aliens, latest privileged sample
        self.sampled = False       # a privileged sample has arrived
        self.complete = False      # the crew list covers every infested building
        self.ufos = {}             # drop-capable alien craft in the latest checkpoint
        self.drops = {}            # craft type -> infestations that began while it was in the city
        self.pending = []          # alerts not yet judged: (building id, tick, craft away then)
        self.alert = None          # (building id, tick, aliens, craft already away) once judged
        self.away = set()          # craft away from base at the last city sample
        self.fought = {}           # building id -> tick of the latest fight there
        self.last_private = None   # tick of the latest privileged sample
        self.relation = None
        self.fit = self.home = 0
        self.checkpoint = None

    def add(self, rule, tick, key, text, evidence, signal=None, proposal=None):
        if (rule, key) in self.keys:
            return
        self.keys.add((rule, key))
        self.findings.append({'rule': rule, 'ticks': tick, 'day': tick // HOUR // 24 + 1,
                              'hour': tick // HOUR % 24, 'text': text, 'evidence': evidence,
                              'visible_signal': signal, 'proposal': proposal})

    def public(self, row):
        tick, stage = int(row['ticks']), row['stage']
        if stage == 'CityView':
            self.fit, self.home = row['fit'], row['at_base_including_docked']
            away = {name: v['aboard'] for name, v in row['transport'].items() if not v['home']}
            self.away = set(away)
            if self.alert and tick - self.alert[1] < 2 * HOUR:
                b, t, aliens, before = self.alert
                sent = [n for name, n in away.items() if name not in before]
                if not self.pending and aliens and sent and max(sent) > max(SMALL_SQUAD, 2 * aliens):
                    self.add('oversized_squad', tick, f'{b}@{t}',
                             f'{max(sent)} soldiers flew to {b}, which held {aliens} aliens.',
                             {'aboard': max(sent), 'aliens': aliens},
                             'Early incidents are small; the map centres on the alert building.',
                             f'Cap the incident squad at {SMALL_SQUAD} until incidents grow '
                             '(gene min_squad sets only the floor).')
        elif stage == 'AlertScreen' and row.get('alert_building', 'none') != 'none':
            b = building_id(row['alert_building'])
            if not any(p == b and tick - t < HOUR for p, t, _ in self.pending) and not (
                    self.alert and self.alert[0] == b and tick - self.alert[1] < HOUR):
                # The engine alerts only while aliens are inside (Building::detect), and the
                # privileged sample before the alert may predate the drop. Judge it at the next one.
                self.pending.append((b, tick, set(self.away)))
        elif stage == 'BattleView':
            # The fight is over the newest alert, judged or not.
            latest = self.pending[-1] if self.pending else self.alert
            if latest and tick - latest[1] < 2 * HOUR:
                self.fought[latest[0]] = tick

    def judge(self, tick):
        due = [p for p in self.pending if p[1] <= tick]
        self.pending = [p for p in self.pending if p[1] > tick]
        for b, t, before in due:
            aliens = self.crew.get(b)
            if aliens is None and self.complete:
                self.add('alert_unmatched', tick, f'{b}@{t}',
                         f'Alert for {b}, but it was not infested at the next sample.',
                         {'infested': sorted(self.crew)},
                         proposal='Check the building name mapping; or the aliens moved on.')
            elif aliens:
                self.add('real_alert', t, f'{b}@{t}', f'Alert for {b}: {aliens} aliens inside.',
                         {'aliens': aliens})
            self.alert = (b, t, aliens, before)

    def private(self, row):
        tick = int(row['ticks'])
        point = row.get('checkpoint') or {}
        if point.get('file') and point['file'] != self.checkpoint:
            self.checkpoint = point['file']
            self.ufos = {k: v for k, v in point.get('human_city_ufos', {}).items()
                         if v.get('deposit_capacity')}
            weeks = point.get('full_weeks_static')
            if weeks is not None and weeks < RUNWAY_WEEKS:
                self.add('runway', tick, f'week{tick // (7 * 24 * HOUR)}',
                         f'Cash covers {weeks} weeks of burn at current income.',
                         {k: point.get(k) for k in ('payroll', 'upkeep', 'weekly_net_at_current_income')},
                         'Balance and the weekly funding screen are visible.',
                         f'Hold purchases over $5,000 until {RUNWAY_WEEKS} weeks are covered.')
            if point.get('unreadable'):
                self.add('save_shape', tick, point['file'], 'Parts of the checkpoint could not be read.',
                         point['unreadable'])
        if 'buildings' not in row:
            return
        now = crews(row['crew_first_12'])
        # A building new to the list is a drop only when the previous list was complete; the
        # first sample and samples after a truncated list (12 shown) only set the baseline.
        report = self.sampled and self.complete
        complete = int(row['buildings']) <= 12
        for b in sorted(now.keys() - self.infested.keys()):
            self.infested[b] = tick
            if not report:
                continue
            droppers = sorted({u['type'] for u in self.ufos.values()})
            for kind in droppers:
                self.drops[kind] = self.drops.get(kind, 0) + 1
            self.add('drop', tick, f'{b}@{tick}', f'{b} became infested with {now[b]} aliens.',
                     {'drop_capable_craft_at_last_checkpoint': droppers},
                     'A drop ship hovers over the building and lowers a tube.',
                     'Watch these craft types; mark the building under them as infested.')
        if complete:
            for b in self.infested.keys() - now.keys():
                del self.infested[b]
        self.crew, self.complete, self.sampled = now, complete, True
        self.last_private = tick
        self.judge(tick)
        for b, since in sorted(self.infested.items()):
            # A fight counts from two hours before the infestation was first seen: the battle
            # may come before the sample that shows the building infested.
            fought = self.fought.get(b, -1) >= since - 2 * HOUR
            if b in now and tick - since >= LINGER_HOURS * HOUR and not fought:
                self.add('lingering', tick, f'{b}@{since}',
                         f'{b} has held {now[b]} aliens for {(tick - since) // HOUR} '
                         f'hours with no fight; {self.home} soldiers at base, {self.fit} fit.',
                         {'aliens': now[b], 'since': since},
                         'The drop and its alert were visible when it began.',
                         'Send a small squad to the building a drop was seen over; idle soldiers '
                         'guarding the base do not stop the spread.')
        relation = int(row['government_relation'])
        if self.relation is not None:
            for mark in RELATION_MARKS:
                if self.relation >= mark > relation:
                    self.add('relation', tick, f'{mark}@{tick}',
                             f'Government relation fell to {relation}, below {mark}; funding is '
                             'cut below -50.', {'from': self.relation, 'to': relation},
                             'The Organisations screen shows the relation band.',
                             'Decline alerts whose aliens have left and stop fire over '
                             'Government buildings.')
        self.relation = relation

    def report(self):
        counts = {}
        for f in self.findings:
            counts[f['rule']] = counts.get(f['rule'], 0) + 1
        lines = ['# Coach report', '', f'Findings by rule: {json.dumps(counts, sort_keys=True)}', '',
                 f'Alerts awaiting a privileged sample: {len(self.pending)}; latest sample at tick '
                 f'{self.last_private}', '',
                 '## Craft types present when infestations began', '']
        lines += [f'- {k}: {v}' for k, v in sorted(self.drops.items(), key=lambda x: -x[1])] or ['- none yet']
        lines += ['', '## Infested now', '']
        lines += [f'- {b}: {self.crew[b]} aliens since tick {t}' for b, t in self.infested.items()
                  if b in self.crew] \
            or ['- none']
        lines += ['', '## Latest findings', '']
        lines += [f"- day {f['day']} {f['hour']:02d}h {f['rule']}: {f['text']}"
                  for f in self.findings[-20:]] or ['- none yet']
        return '\n'.join(lines) + '\n'


class Follow:
    """Yields complete JSON lines appended to a file since the last call."""

    def __init__(self, path):
        self.path, self.offset = path, 0

    def rows(self):
        if not self.path.exists():
            return []
        if self.path.stat().st_size < self.offset:
            self.offset = 0            # the log was truncated or replaced: start again
        with self.path.open('rb') as f:
            f.seek(self.offset)
            data = f.read()
        end = data.rfind(b'\n') + 1
        self.offset += end
        rows = []
        for line in data[:end].splitlines():
            try:
                rows.append(json.loads(line))
            except ValueError:
                pass                   # a writer killed mid-line leaves a fragment; skip it
        return [r for r in rows if isinstance(r, dict) and 'observed' in r and 'ticks' in r]


def step(coach, sources):
    """Feed new rows from both logs to the coach in the order they were observed."""
    rows = [(r['observed'], kind, r) for kind, follow in sources for r in follow.rows()]
    for _, kind, row in sorted(rows, key=lambda x: x[0]):
        (coach.public if kind == 'public' else coach.private)(row)
    return len(rows)


def run(once=False):
    folder = PRIVATE / 'coach'
    folder.mkdir(mode=0o700, parents=True, exist_ok=True)
    coach = Coach()
    sources = [('public', Follow(RUN / 'strategy' / 'events.jsonl')),
               ('private', Follow(PRIVATE / 'events.jsonl'))]
    (folder / 'findings.jsonl').write_text('')   # findings are rebuilt from the logs
    written = 0
    while True:
        step(coach, sources)
        if len(coach.findings) > written:
            with (folder / 'findings.jsonl').open('a') as out:
                for f in coach.findings[written:]:
                    out.write(json.dumps(f, sort_keys=True) + '\n')
            written = len(coach.findings)
        temp = folder / 'report.tmp'
        temp.write_text(coach.report())
        temp.replace(folder / 'report.md')
        if once:
            return coach
        time.sleep(5)


if __name__ == '__main__':
    os.umask(0o077)
    if not RUN.is_dir() or inside(PRIVATE, RUN) or inside(RUN, PRIVATE):
        raise SystemExit(f'Need a campaign folder {RUN} with private telemetry {PRIVATE} outside it')
    run(once='--once' in sys.argv[1:])
