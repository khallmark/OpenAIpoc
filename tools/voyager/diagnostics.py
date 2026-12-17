"""Judge only. No actions, policy imports or writes to the campaign folder."""
import os
import zlib
import xml.etree.ElementTree as ET
from pathlib import Path
from zipfile import BadZipFile, ZipFile

from observer import RUN, monitor

# Privileged telemetry. Kept beside the campaign folder, never inside it.
PRIVATE = Path(os.environ.get('VOYAGER_PRIVATE') or RUN.parent / f'private-{RUN.name}').resolve()


def entries(node):
    return {item.findtext('key'): item.find('value') for item in node.findall('entry')}


# A save from another engine version can drop or rename a table, topic or field. Each part of
# the report is read on its own, so one mismatch costs that part, not the observer.
SHAPE_ERRORS = (KeyError, AttributeError, TypeError, ValueError, ET.ParseError)
WATCHED_TOPICS = ('RESEARCH_DIMENSION_PROBE', 'RESEARCH_BIO-TRANSPORT', 'RESEARCH_THE_ALIEN_DIMENSION')


def staff(root, table):
    wages = entries(root.find('agent_salary'))
    types = table('agent_types')
    payroll = 0
    injuries = {}
    for key, agent in table('agents').items():
        if agent.findtext('owner') != 'ORG_X-COM':
            continue
        role = types[agent.findtext('type')].findtext('role', 'Soldier')
        if role in wages:
            payroll += int(wages[role].text)
        hp = int(agent.findtext('modified_stats/health', '0'))
        full = int(agent.findtext('current_stats/health', '0'))
        if hp < full:
            injuries[key] = [hp, full]
    return {'payroll': payroll, 'injuries': injuries}


def upkeep(table):
    costs = table('facility_types')
    return {'upkeep': sum(int(costs[f.findtext('type')].findtext('weeklyCost', '0'))
                          for base in table('player_bases').values()
                          for f in base.findall('facilities/entry') if int(f.findtext('buildTime', '0')) == 0)}


def runway(report, orgs):
    player = orgs['ORG_X-COM']
    cash = int(player.findtext('balance', '0'))
    burn = report['payroll'] + report['upkeep'] - int(player.findtext('income', '0'))
    return {'weekly_net_at_current_income': -burn, 'cash_after_one_week_static': cash - burn,
            'full_weeks_static': cash // burn if burn > 0 else None}


def requirements(topics, topic):
    groups = []
    for group in topics[topic].findall('dependencies/research/entry'):
        status = {}
        for ref in group.findall('topics/entry'):
            t = topics[ref.text]
            status[ref.text] = int(t.findtext('man_hours_progress', '0')) >= int(t.findtext('man_hours', '0'))
        groups.append({'rule': group.findtext('type'), 'completed': status})
    return groups


def alien_craft(table):
    fleet = table('vehicle_types')
    ufos = {}
    for key, vehicle in table('vehicles').items():
        if vehicle.findtext('owner') != 'ORG_ALIEN' or vehicle.findtext('city') != 'CITYMAP_HUMAN':
            continue
        model = fleet[vehicle.findtext('type')]
        ufos[key] = {'type': model.findtext('name'),
                     'position': [vehicle.findtext('position/' + axis, '0') for axis in 'xyz'],
                     'deposit_capacity': sum(int(v.text) for v in model.findall('crew_deposit/entry/value'))}
    return {'human_city_ufos': ufos}


def politics(orgs):
    return {'government_taken_over': orgs['ORG_GOVERNMENT'].findtext('takenOver', 'false') == 'true',
            'infiltration_by_org': {k: v.findtext('infiltrationValue') for k, v in orgs.items()
                                    if v.findtext('infiltrationValue') is not None}}


def checkpoint(path):
    """Summarise one save. Parts the save's shape does not support are listed in `unreadable`."""
    with ZipFile(path, 'r') as archive:
        def table(name):
            return entries(ET.fromstring(archive.read(f'gamestate/{name}.xml')))

        root = ET.fromstring(archive.read('gamestate.xml'))
        report = {'file': path.name, 'ticks': root.findtext('gameTime/ticks'), 'unreadable': {}}

        def part(name, read):
            try:
                return read()
            except SHAPE_ERRORS as error:
                report['unreadable'][name] = f'{type(error).__name__}: {error}'
                return None

        report.update(part('staff', lambda: staff(root, table)) or {})
        report.update(part('upkeep', lambda: upkeep(table)) or {})
        orgs = part('organisations', lambda: table('organisations'))
        if orgs is not None:
            if 'payroll' in report and 'upkeep' in report:
                report.update(part('runway', lambda: runway(report, orgs)) or {})
            else:
                report['unreadable']['runway'] = 'needs staff and upkeep'
            report.update(part('politics', lambda: politics(orgs)) or {})
        topics = part('research', lambda: entries(
            ET.fromstring(archive.read('gamestate/research.xml')).find('topics')))
        if topics is not None:
            report['research_requirements'] = {
                topic: part(topic, lambda: requirements(topics, topic)) for topic in WATCHED_TOPICS}
        report.update(part('alien_craft', lambda: alien_craft(table)) or {})
        return report


def inside(path, folder):
    """True when path is folder or lies under it. Compares files, not names, so a case-insensitive
    volume or a symlink cannot hide the overlap."""
    return folder.exists() and any(p.exists() and p.samefile(folder) for p in (path, *path.parents))


def diagnostic_reader():
    saved = {}

    def read(h, stage):
        nonlocal saved
        try:
            newest = max(RUN.glob('city-*.save'), key=lambda p: p.stat().st_mtime_ns, default=None)
            if newest and newest.name != saved.get('file'):
                saved = checkpoint(newest)
        except (BadZipFile, KeyError, ET.ParseError, OSError, zlib.error, EOFError,
                NotImplementedError, RuntimeError):
            # The city supervisor may still be writing the zip, may have just replaced it, or it is
            # not a save at all. Keep the prior snapshot.
            pass
        record = {'checkpoint': saved, 'scope': 'diagnostics_only'}
        if stage == 'CityView':
            stats = h.gs('infiltrated')
            record.update(city=h.gs('stage')['city'], buildings=stats['infiltrated'],
                          crew_first_12=stats['detail'], government_relation=stats['gov_relation'],
                          infiltration_sum=h.gs('orgs')['infiltration_sum'],
                          vehicles=h.gs('vehicles'), wrecks=h.gs('crashes'))
        elif stage == 'BattleView':
            record['battle'] = h.gs('battle')
        return record

    return read


if __name__ == '__main__':
    os.umask(0o077)
    print('private telemetry:', PRIVATE, flush=True)
    # Both folders must exist for the check below to compare them; the run folder comes first.
    if not RUN.is_dir():
        raise SystemExit(f'Campaign folder {RUN} does not exist')
    if inside(PRIVATE, RUN) or inside(RUN, PRIVATE):
        raise SystemExit(f'Private telemetry {PRIVATE} must be outside the campaign folder {RUN}')
    PRIVATE.mkdir(mode=0o700, exist_ok=True)
    monitor(diagnostic_reader(), PRIVATE)
