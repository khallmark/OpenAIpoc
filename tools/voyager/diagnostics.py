"""Judge only. No actions, policy imports or writes to the campaign folder."""
import os
import xml.etree.ElementTree as ET
from zipfile import BadZipFile, ZipFile

from observer import RUN, monitor


def entries(node):
    return {item.findtext('key'): item.find('value') for item in node.findall('entry')}


def checkpoint(path):
    with ZipFile(path, 'r') as archive:
        def table(name):
            return entries(ET.fromstring(archive.read(f'gamestate/{name}.xml')))

        root = ET.fromstring(archive.read('gamestate.xml'))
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
        costs = table('facility_types')
        upkeep = sum(int(costs[f.findtext('type')].findtext('weeklyCost', '0'))
                     for base in table('player_bases').values()
                     for f in base.findall('facilities/entry') if int(f.findtext('buildTime', '0')) == 0)
        orgs = table('organisations')
        player = orgs['ORG_X-COM']
        cash = int(player.findtext('balance', '0'))
        income = int(player.findtext('income', '0'))
        burn = payroll + upkeep - income
        topics = entries(ET.fromstring(archive.read('gamestate/research.xml')).find('topics'))
        requirements = {}
        for topic in ('RESEARCH_DIMENSION_PROBE', 'RESEARCH_BIO-TRANSPORT', 'RESEARCH_THE_ALIEN_DIMENSION'):
            groups = []
            for group in topics[topic].findall('dependencies/research/entry'):
                status = {}
                for ref in group.findall('topics/entry'):
                    t = topics[ref.text]
                    status[ref.text] = int(t.findtext('man_hours_progress', '0')) >= int(t.findtext('man_hours', '0'))
                groups.append({'rule': group.findtext('type'), 'completed': status})
            requirements[topic] = groups
        fleet = table('vehicle_types')
        ufos = {}
        for key, vehicle in table('vehicles').items():
            if vehicle.findtext('owner') != 'ORG_ALIEN' or vehicle.findtext('city') != 'CITYMAP_HUMAN':
                continue
            model = fleet[vehicle.findtext('type')]
            ufos[key] = {'type': model.findtext('name'),
                         'position': [vehicle.findtext('position/' + axis, '0') for axis in 'xyz'],
                         'deposit_capacity': sum(int(v.text) for v in model.findall('crew_deposit/entry/value'))}
        return {'file': path.name, 'ticks': root.findtext('gameTime/ticks'),
                'payroll': payroll, 'upkeep': upkeep, 'weekly_net_at_current_income': -burn,
                'cash_after_one_week_static': cash - burn,
                'full_weeks_static': cash // burn if burn > 0 else None,
                'injuries': injuries, 'research_requirements': requirements, 'human_city_ufos': ufos,
                'government_taken_over': orgs['ORG_GOVERNMENT'].findtext('takenOver', 'false') == 'true',
                'infiltration_by_org': {k: v.findtext('infiltrationValue') for k, v in orgs.items()
                                        if v.findtext('infiltrationValue') is not None}}


def diagnostic_reader():
    saved = {}

    def read(h, stage):
        nonlocal saved
        newest = max(RUN.glob('city-*.save'), key=lambda p: p.stat().st_mtime_ns, default=None)
        if newest and newest.name != saved.get('file'):
            try:
                saved = checkpoint(newest)
            except (BadZipFile, ET.ParseError, FileNotFoundError):
                # The city supervisor may still be writing the zip. Keep the prior timestamp.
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
    folder = RUN.parent / 'private-novice-901'
    folder.mkdir(mode=0o700, exist_ok=True)
    monitor(diagnostic_reader(), folder)
