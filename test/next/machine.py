"""Runs the NEX in MAME from an SD card image, for the tests of this folder.

PINESY                 the emulator, MAME's tbblue with -- before its options
PINESY_HARNESS         the folder of pinesy-harness, which makes the card
PINESY_HARNESS_IMAGES  a folder for the card images, outside the project
MOLEY_NEX              the NEX. Default: the release build
"""
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
TOP = os.path.dirname(os.path.dirname(HERE))
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(TOP, 'test'))
from state import State                                             # noqa: E402

NAME, TAPE = 'MoleyChristmas', 'Moley Christmas.tap'


def need(name, what):
    v = os.environ.get(name)
    if not v:
        raise SystemExit('set %s: %s' % (name, what))
    return v


def nex():
    return os.path.abspath(os.environ.get('MOLEY_NEX', os.path.join(TOP, 'build', 'release', NAME + '.nex')))


def run(script, seconds, wall=100, original=True, real=False, extra=(), **env):
    """Starts the NEX like a player, from NextZXOS, with a Lua script that has the values of
    env as MOLEY_*. real: at the speed of a Next, for the network. Returns the output of MAME."""
    sys.path.insert(0, need('PINESY_HARNESS', 'the folder of pinesy-harness'))
    import mkimage
    e = dict(os.environ, SDL_VIDEODRIVER='dummy', SDL_AUDIODRIVER='dummy')
    e.update({'MOLEY_' + k: str(v) for k, v in env.items()})
    e['MOLEY_MAP'] = os.path.join(os.path.dirname(nex()), 'tmp', NAME + '.map')
    e['MOLEY_OFFSETS'] = ' '.join('%s=%d' % (n, getattr(State, n).offset) for n, _ in State._fields_)
    e['MOLEY_LIB'] = os.path.join(HERE, 'lib.lua')
    with tempfile.TemporaryDirectory(dir=need('PINESY_HARNESS_IMAGES', 'a folder for card images')) as d:
        card = os.path.join(d, 'sd.img')
        files = [(nex(), '/moley/%s.nex' % NAME)]
        if original:
            files.append((os.path.join(TOP, 'original', TAPE), '/moley/' + TAPE))
        mkimage.make_image(card, ['.cd "/moley"', '.nexload %s.nex' % NAME], files)
        cmd = [need('PINESY', 'the emulator')] + ['--'] * ('pinesy' in os.path.basename(os.environ['PINESY']).lower())
        cmd += ['tbblue', '-hard1', card, '-video', 'none', '-sound', 'none', '-skip_gameinfo', '-noplugins',
                '-seconds_to_run', str(seconds), '-autoboot_script', os.path.join(HERE, script), '-autoboot_delay', '0', '-cfg_directory', d,
                '-nvram_directory', d, '-snapshot_directory', e.get('MOLEY_SNAPS', d)] + list(extra)
        cmd += [] if real else ['-nothrottle']
        try:
            return subprocess.run(cmd, env=e, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=wall, text=True).stdout
        except subprocess.TimeoutExpired:
            return 'took over %d s' % wall
