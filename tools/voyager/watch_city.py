"""Trusted city controller. Run with PYTHONPATH=tools:tools/voyager."""
import json
import os
import re
import select
import subprocess
import sys
import time
from contextlib import contextmanager
from pathlib import Path

from oa_play import Driver, parse_craft_flags, set_speed
from observer import PORT, RUN, Guarded, read_only

POLICY = Path(__file__).resolve().with_name('player.py')
DELIVERY = 'OK TEXT_NOTIFICATION text=Items_from_tactical_combat_zone_have_arrived:_Base_1'
HOUR = 144 * 3600

# Load only standard library modules before sealing the fresh interpreter. Never
# import, compile or execute player code in the process holding the game socket.
# Without OS isolation for this platform the player exits before running any policy.
# Linux: a seccomp allowlist lets the sealed player only read stdin, write stdout,
# manage memory and exit. Every other syscall, including open, socket, kill, ptrace
# and exec, fails with EPERM. Syscall numbers are x86_64; other architectures fail closed.
BOOT = '''
import ctypes, json, os, socket, struct, sys


def seal():
    if sys.platform == 'darwin':
        return not ctypes.CDLL('/usr/lib/libsandbox.dylib').sandbox_init(b'(version 1)(deny default)', 0, None)
    if sys.platform != 'linux' or os.uname().machine != 'x86_64':
        return False
    # read write close mmap mprotect munmap brk rt_sigaction rt_sigprocmask rt_sigreturn
    # mremap madvise exit futex exit_group getrandom
    allow = (0, 1, 3, 9, 10, 11, 12, 13, 14, 15, 25, 28, 60, 202, 231, 318)
    kill, n = 0x80000000, len(allow)
    op = lambda code, k, jt=0, jf=0: struct.pack('HBBI', code, jt, jf, k)
    prog = b''.join([
        op(0x20, 4), op(0x15, 0xC000003E, 1), op(6, kill),  # other ABIs: kill
        op(0x20, 0), op(0x35, 0x40000000, 0, 1), op(6, kill),  # x32 syscalls: kill
        *(op(0x15, nr, n - i) for i, nr in enumerate(allow)),
        op(6, 0x50001), op(6, 0x7FFF0000),  # EPERM, allow
    ])

    class Program(ctypes.Structure):
        _fields_ = [('len', ctypes.c_ushort), ('filter', ctypes.c_char_p)]

    libc = ctypes.CDLL(None)
    # PR_SET_NO_NEW_PRIVS, then PR_SET_SECCOMP with SECCOMP_MODE_FILTER.
    return (not libc.prctl(38, 1, 0, 0, 0)
            and not libc.prctl(22, 2, ctypes.byref(Program(len(prog) // 8, prog)), 0, 0))


if not seal():
    sys.exit(1)
exec(sys.argv[1], {'__name__': '__main__'})
'''


def approved(words):
    """Reads plus the actions watch() takes: resume a delivery, clock speed, checkpoint, screenshot."""
    line = ' '.join(words)
    run = re.escape(str(RUN))
    return (read_only(words) or line == 'control BUTTON_RESUME' or re.fullmatch('key [0-5]', line)
            or re.fullmatch(rf'save {run}/city-\d+\.save|screenshot {run}/watch-\d+\.png', line))


@contextmanager
def player(source):
    with subprocess.Popen([sys.executable, '-ISBu', '-c', BOOT, source], cwd='/', env={},
                          stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                          bufsize=0) as child:
        try:
            yield child
        finally:
            if child.poll() is None:
                child.kill()


def decide(child, frame):
    child.stdin.write(json.dumps(frame).encode() + b'\n')
    # print() can reach the pipe as two writes, the text and then its newline.
    reply, deadline = b'', time.monotonic() + 3
    while not reply.endswith(b'\n') and len(reply) < 64:
        if not select.select([child.stdout], [], [], max(0, deadline - time.monotonic()))[0]:
            raise TimeoutError('City player stopped responding')
        chunk = os.read(child.stdout.fileno(), 64 - len(reply))
        if not chunk:
            break
        reply += chunk
    return reply


def snapshot(h):
    funds = h.gs('funds')
    research = h.gs('research')
    agents = h.gs('agents')
    ships = parse_craft_flags(h.gs('interceptors')['detail'])
    return {
        'balance': funds['balance'], 'income': funds['income'], 'score': funds['score_total'],
        'funding_cut': funds['funding_terminated'], 'labs': research['labs_detail'],
        'busy': research['labs_busy'], 'available_topics': research['startable'],
        'fit': agents['soldiers_fit'], 'home': agents['soldiers_at_base'],
        'crew': {name: [ship['crew'], ship['at']] for _, name, ship in ships if int(ship['crew'])},
    }


def watch(h, d, child):
    saved_hour = previous = None
    sample_at = 0
    started = False
    while True:
        stage = h.status().stage
        if stage == 'NotificationScreen' and started:
            text = h.send('control TEXT_NOTIFICATION get')
            print('notice', text, flush=True)
            if (text == DELIVERY and decide(child, {'stage': stage, 'notice': text.split('=', 1)[1]})
                    == b'ack_delivery\n' and h.status().stage == stage
                    and h.send('control TEXT_NOTIFICATION get') == DELIVERY):
                h.control('BUTTON_RESUME')
                time.sleep(.6)
                saved_hour = None
                continue
        if stage != 'CityView':
            print('review', stage, flush=True)
            return
        clock = h.gs('time')
        ticks = int(clock['ticks'])
        hour = ticks // HOUR
        if time.monotonic() >= sample_at or hour != saved_hour:
            state = snapshot(h)
            if state != previous or hour != saved_hour:
                with (RUN / 'city.jsonl').open('a') as log:
                    print(json.dumps({**clock, **state}), file=log)
                previous = state
            sample_at = time.monotonic() + 5
        contact = bool(h.screen_craft('ufos_screen'))
        action = decide(child, {'stage': stage, 'ufos_on_screen': contact,
                                'busy': int(state['busy']), 'funding_cut': state['funding_cut'] == '1'})
        if contact or action != (b'continue\n' if started else b'advance\n') or h.status().stage != stage:
            print('review city', flush=True)
            return
        if not started:
            set_speed(d, 4)
            started = True
        if hour != saved_hour:
            h.ok(f'save {RUN}/city-{ticks}.save')
            print('checkpoint', clock, flush=True)
            saved_hour = hour
        time.sleep(.5)


if __name__ == '__main__':
    h = Guarded(approved, port=PORT, timeout=4)
    d = Driver(h, POLICY.parents[2] / 'data/forms')
    try:
        with player(POLICY.read_text()) as child:
            watch(h, d, child)
    finally:
        if h.status().stage == 'CityView':
            set_speed(d, 0)
        print(h.status().stage, h.gs('time'), flush=True)
        h.screenshot(str(RUN / f'watch-{time.time_ns()}.png'))
