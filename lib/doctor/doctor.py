#!/usr/bin/env python3
"""Bounded, read-only local diagnostics; uncertain observations stay unknown."""
import json
import os
import re
import signal
import selectors
import time
import shutil
import stat
import subprocess
import sys

TIMEOUT = 1.5


def run(argv, env=None):
    """Bound execution and captured output, including subprocess descendants."""
    process = None
    selector = None
    completed = False
    try:
        process = subprocess.Popen(argv, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                   stderr=subprocess.DEVNULL, start_new_session=True, env=env)
        selector = selectors.DefaultSelector()
        selector.register(process.stdout, selectors.EVENT_READ)
        deadline = time.monotonic() + TIMEOUT
        chunks, size = [], 0
        while True:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                return None
            events = selector.select(remaining)
            if not events:
                return None
            data = os.read(process.stdout.fileno(), 8192)
            if not data:
                break
            size += len(data)
            if size > 1024 * 1024:
                return None
            chunks.append(data)
        remaining = max(0, deadline - time.monotonic())
        if process.wait(timeout=remaining) != 0:
            return None
        result = b''.join(chunks).decode('utf-8')
        completed = True
        return result
    except (OSError, UnicodeError, subprocess.TimeoutExpired):
        return None
    finally:
        if selector:
            selector.close()
        if process:
            if not completed:
                try:
                    os.killpg(process.pid, signal.SIGKILL)
                except OSError:
                    pass
            if process.stdout:
                process.stdout.close()
            try:
                process.wait(timeout=0.2)
            except subprocess.TimeoutExpired:
                pass


def registration(box, agent):
    if not re.fullmatch(r'[a-z][a-z0-9-]*', agent or ''):
        return 'unknown (set LETTERBOX_AGENT)'
    if os.environ.get('HERDR_ENV') != '1' or not os.environ.get('HERDR_PANE_ID') or not os.environ.get('HERDR_SOCKET_PATH'):
        return 'unknown (caller unavailable)'
    path = os.environ.get('LETTERBOX_HERDR_REGISTRY') or os.path.join(box, 'herdr-agents.tsv')
    try:
        fd = os.open(path, os.O_RDONLY | os.O_NONBLOCK | getattr(os, 'O_NOFOLLOW', 0))
        with os.fdopen(fd, 'rb') as f:
            info = os.fstat(f.fileno())
            if not stat.S_ISREG(info.st_mode) or info.st_size > 1024 * 1024:
                return 'unknown (invalid registration file)'
            data = f.read(1024 * 1024 + 1)
        if len(data) > 1024 * 1024:
            return 'unknown (registration too large)'
        rows = [line.split('\t') for line in data.decode('utf-8').splitlines()]
        matches = [r for r in rows if r and r[0] == agent]
        if not matches:
            return 'not registered (run letterbox herdr register %s)' % agent
        if len(matches) != 1 or len(matches[0]) < 3:
            return 'unknown (invalid registration)'
        pane, socket = matches[0][1:3]
        if not pane or not socket or any(c in pane + socket for c in '\n\r\t'):
            return 'unknown (invalid registration)'
    except FileNotFoundError:
        return 'not registered (run letterbox herdr register %s)' % agent
    except (OSError, UnicodeError):
        return 'unknown (registration unreadable)'
    current, current_socket = os.environ.get('HERDR_PANE_ID', ''), os.environ.get('HERDR_SOCKET_PATH', '')
    if os.environ.get('HERDR_ENV') != '1' or not current or not current_socket:
        return 'unknown (caller unavailable)'
    env = dict(os.environ, HERDR_SOCKET_PATH=socket)
    raw = run([os.environ.get('HERDR_BIN_PATH', 'herdr'), 'pane', 'list'], env=env)
    try:
        panes = json.loads(raw)['result']['panes']
        if not isinstance(panes, list) or any(not isinstance(p, dict) or not isinstance(p.get('pane_id'), str) for p in panes):
            raise ValueError()
    except (TypeError, ValueError, KeyError):
        return 'unknown (herdr tree unavailable)'
    if pane not in [p['pane_id'] for p in panes]:
        return 'stale (run letterbox herdr register %s from its pane)' % agent
    if current != pane or current_socket != socket:
        return 'mismatch (registered pane live; caller differs)'
    return 'ok'


def desk():
    launcher = shutil.which('letterbox-desk')
    if not launcher:
        return 'not found on PATH (installation unknown)'
    raw = run([launcher, 'health', '--json'])
    try:
        data = json.loads(raw)
        if data.get('schema') != 'letterbox-desk.health.v1':
            raise ValueError()
        listener, ring, pin = (data[k] for k in ('listener', 'ring', 'pin'))
        if listener not in ('running', 'down', 'unknown') or ring not in ('ok', 'cannot_ring', 'unknown', 'not_configured') or pin not in ('ok', 'helper_changed', 'doorbell_changed', 'no_doorbell', 'unknown'):
            raise ValueError()
        return 'listener %s; ring %s; pin %s' % (listener, ring, pin)
    except (TypeError, KeyError, ValueError, AttributeError):
        return 'unknown (health unavailable)'


def bridge():
    binary, root = os.environ.get('ALB_BINARY', ''), os.environ.get('ALB_ROOT', '')
    if not (os.path.isabs(binary) and os.path.isabs(root)):
        return 'unknown (set absolute ALB_BINARY and ALB_ROOT)'
    if not os.path.isfile(binary) or not os.access(binary, os.X_OK):
        return 'unknown (configured bridge executable unavailable)'
    raw = run([binary, '--health', '--json', '--root', root])
    try:
        data = json.loads(raw)
        if not isinstance(data, dict) or data.get('schema') != 'alb.health.v1':
            raise ValueError()
        state, age = data['state'], data['heartbeat_age_seconds']
        if state not in ('running', 'down', 'not_installed', 'unknown'):
            raise ValueError()
        if age is not None and (type(age) is not int or age < 0):
            raise ValueError()
        if (state in ('running', 'down') and age is None) or (state == 'not_installed' and age is not None):
            raise ValueError()
        suffix = '; heartbeat %ss ago' % age if age is not None else '; heartbeat age unknown'
        return state + suffix
    except (TypeError, ValueError, KeyError, AttributeError):
        return 'unknown (bridge health unavailable)'


def main():
    mode, box, agent = sys.argv[1:]
    reg = registration(box, agent)
    if mode == 'check':
        if reg != 'ok' and not reg.startswith('unknown'):
            print('registration: ' + reg)
        return
    print('registration: ' + reg, flush=True)
    print('phone relay: ' + bridge(), flush=True)
    print('Desk: ' + desk(), flush=True)


if __name__ == '__main__':
    main()
