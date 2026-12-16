"""City decisions. Input is one visible frame; output is one action."""
import json
import sys

initial = None
for line in sys.stdin:
    frame = json.loads(line)
    action = 'review'
    if frame['stage'] == 'CityView' and not frame['ufos_on_screen']:
        status = frame['busy'], frame['funding_cut']
        if initial is None:
            initial = status
            action = 'advance'
        elif status == initial:
            action = 'continue'
    elif initial is not None and frame.get('notice') == 'Items_from_tactical_combat_zone_have_arrived:_Base_1':
        action = 'ack_delivery'
    print(action, flush=True)
