# Sound design from REAL recordings (Freesound CC0, see sounds/LICENSES.md).
# Every sound has a visible cause on screen: typed letters (from cues.json),
# odometer ticks (cues.json), cards landing, dots popping, stamps, ring click.
import json, glob, os, sys
import numpy as np, soundfile as sf

SR = 48000; DUR = 54.0; BEAT = 0.6
b = lambda n: n * BEAT
N = int(SR * DUR)
L = np.zeros(N); R = np.zeros(N)
rng = np.random.default_rng(5)
HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.environ.get('SOUNDS', os.path.join(HERE, 'sounds'))
CUES = os.environ.get('CUES', os.path.join(HERE, 'cues.json'))

def lib(prefix): return sorted(glob.glob(os.path.join(LIB, prefix + '*.wav')))
cache = {}
def load(f):
    if f not in cache: cache[f] = sf.read(f)[0].astype(np.float64)
    return cache[f]
last = {}
def pick(group, name=None):
    fs = lib(group + '_' + (name or ''))
    if len(fs) > 1 and last.get(group) in fs: fs = [f for f in fs if f != last[group]]
    f = fs[rng.integers(len(fs))]; last[group] = f; return load(f)

def vary(y, semis=0.35, db=1.5):
    r = 2 ** (rng.uniform(-semis, semis) / 12)              # tiny pitch change per hit
    idx = np.arange(0, len(y) - 1, r)
    y = np.interp(idx, np.arange(len(y)), y)
    return y * 10 ** (rng.uniform(-db, db) / 20)

def add(y, t, g=1.0, pan=0.0):
    i = int(t * SR)
    if i < 0 or i >= N: return
    y = y[:N - i]; pan = max(-1, min(1, pan))
    L[i:i + len(y)] += y * g * np.cos((pan + 1) * np.pi / 4) * 1.414
    R[i:i + len(y)] += y * g * np.sin((pan + 1) * np.pi / 4) * 1.414

# ---------- dynamic events, straight from the film's own scan ----------
cues = json.load(open(CUES))
# Headline text: one wood tap where each word group lands + a light key click on every 3rd letter.
types = [e for e in cues if e['type'] == 'type']
prev = -9; n_in_burst = 0
for e in types:
    t, pan = e['t'], e.get('pan', 0)
    if t - prev > 0.16: n_in_burst = 0                       # a new line of text starts
    if n_in_burst == 0: add(vary(pick('wood'), 0.8, 1.5), t, 0.36, pan * 0.5)
    elif n_in_burst % 3 == 0: add(vary(pick('key'), 0.6, 2), t, 0.13, pan * 0.5)
    n_in_burst += 1; prev = t
for e in cues:
    t, ty, pan = e['t'], e['type'], e.get('pan', 0)
    if ty == 'tick':                                         # an odometer digit steps
        add(vary(pick('tick'), 0.5, 2), t, 0.2, pan * 0.4)
    elif ty == 'marker':                                     # a marker stroke starts being painted
        big = e.get('w', 20) >= 100
        add(vary(pick('marker', 'whiteboard' if big else None), 0.8, 1.5), t, 0.2 if big else 0.17, pan * 0.5)

# ---------- placed events: (beat, kind, gain, pan)  # cause on screen ----------
E = []
def ev(beat, kind, g=0.5, pan=0.0, name=None): E.append((beat, kind, g, pan, name))
ev(2, 'hit', 0.45, 0, 'one-hit'); ev(2, 'thud', 0.5, 0, 'low-thump')                # "1606" slams onto the disc
ev(7.7, 'thud', 0.3, -0.3); ev(8.05, 'thud', 0.3, 0.3)                              # two document tiles land
ev(10.6, 'thud', 0.4, 0.3)                                                          # Edison ticker lands
for k, bt in enumerate([14.1, 14.6, 15.1]): ev(bt, 'thud', 0.28, [-0.4, 0.4, 0][k]) # three words land on the photo
ev(17.95, 'click', 0.4, 0, 'ui-button')                                             # dots snap into the address
ev(20.05, 'hit', 0.55, 0, 'bright-hit'); ev(20.25, 'pop', 0.5, 0)                    # lime wipe, NVDA tile pops in
for k, bt in enumerate([22.3, 22.8, 23.3]): ev(bt, 'thud', 0.42, [0, -0.6, 0.6][k]) # three issuer cards land
for k, bt in enumerate([29.85, 30.35, 30.85]): ev(bt, 'pop', 0.42, -0.3 + 0.3 * k)   # three provider bars appear
ev(31.6, 'click', 0.35, 0)                                                          # bars collapse to dots
ev(32.4, 'thud', 0.35, -0.6); ev(32.9, 'thud', 0.35, 0.6)                           # the two address cards land
for k in range(22): ev(34 + k * (1 / 22), 'tick', 0.18, -0.5 + k * 0.045)           # scan cursor steps along the address
ev(35.15, 'click', 0.4, -0.5, 'mouse-fast'); ev(35.4, 'click', 0.4, 0.5, 'mouse-fast')  # check mark, then X drawn
ev(35.6, 'stamp', 0.85, 0.4, 'traditional-stamp'); ev(35.6, 'thud', 0.4, 0.4, 'low-thump')  # LOOK-ALIKE stamp
ev(37.95, 'thud', 0.38, 0)                                                          # both cards merge to one point
for k, bt in enumerate([38.0, 38.15, 38.3]): ev(bt, 'pop', 0.35, (k - 1) * 0.5)      # three provider dots appear
ev(39.9, 'click', 0.35, 0, 'ui-button')                                             # dots collapse
ev(40.05, 'hit', 0.5, 0, 'one-hit')                                                 # dot bursts into ribbons
ev(44.7, 'thud', 0.36, 0)                                                           # registry panel lands
for k in range(4): ev(44.5 + 0.25 * k, 'key', 0.4, -0.3)                           # N-V-D-A typed in the search box
for k, bt in enumerate([46.1, 46.6, 47.1]): ev(bt, 'pop', 0.38, 0)                  # three result rows appear
ev(49.1, 'stamp', 0.85, 0.4, 'traditional-stamp'); ev(49.1, 'thud', 0.4, 0.4, 'low-thump')  # verified seal lands
for k, bt in enumerate([52, 54, 56, 58]): ev(bt, 'thud', 0.24, 0.3)                 # each feature card arrives
ev(52.15, 'pop', 0.4, 0.4); ev(52.6, 'click', 0.38, 0.5, 'mouse-vlog'); ev(52.85, 'click', 0.38, 0.6, 'mouse-vlog')  # coins, check, X
ev(54.15, 'pop', 0.4, 0.4)
for k, bt in enumerate([54.45, 54.7, 54.95]): ev(bt, 'pop', 0.34, 0.5)              # three tokens pop out of the wallet
ev(56.15, 'pop', 0.4, 0.4)
for k, bt in enumerate([56.65, 56.9, 57.15]): ev(bt, 'tick', 0.3, 0.5)              # report bars fill
ev(58.15, 'thud', 0.34, 0.4)                                                        # { } open
cmd = '$ curl mintmark.nuvixes.studio/v1/companies/NVDA'
for i, ch in enumerate(cmd):                                                        # the curl command types out
    if ch != ' ': ev(60 + 1.2 * i / len(cmd), 'key', 0.2, -0.2 + 0.4 * i / len(cmd))
ev(64.0, 'click', 0.35, 0, 'ui-button')                                             # terminal collapses to a dot
for k, bt in enumerate([64.05, 64.3, 64.55]): ev(bt, 'pop', 0.4, (k - 1) * 0.6)     # three provider dots
ev(66.05, 'pop', 0.5, 0, 'cartoon-pop'); ev(66.05, 'click', 0.3, 0, 'ui-button')    # dots merge into one
for k, bt in enumerate([68.1, 68.6, 69.1, 69.6, 70.1, 70.6, 71.1]): ev(bt, 'thud', 0.3, [-0.5, 0.5, -0.3, 0.4, -0.5, 0.5, 0][k])  # archive photos land
ev(77.6, 'click', 0.45, 0, 'ui-button')                                             # rosette resolves to one ring
ev(78.05, 'hit', 0.6, 0, 'one-hit'); ev(78.05, 'thud', 0.5, 0, 'low-thump')          # the mark lands
ev(78.1, 'hit', 0.4, 0, 'sub-drop')

# --- more visible causes, each with its own real sound ---
for k in range(8): ev(11.4 + 0.25 * k, 'typewriter', 0.22, 0.3)                    # ticker machine prints as tape unspools
ev(13.0, 'shutter', 0.4, 0)                                                         # exchange-floor photo is revealed
for k, bt in enumerate([14.1, 14.6, 15.1]): ev(bt, 'wood', 0.3, [-0.4, 0.4, 0][k])  # words land on the photo
ev(7.0, 'paper', 0.34, 0, 'flip-card'); ev(7.7, 'paper', 0.3, -0.3, 'paper'); ev(8.05, 'paper', 0.3, 0.3, 'page-flip')  # documents slide in
ev(10.55, 'paper', 0.3, 0.3, 'page-flip')                                           # Edison photo placed
ev(17.95, 'glass', 0.4, 0)                                                          # address resolves
ev(20.3, 'glass', 0.4, 0); ev(20.5, 'chime', 0.22, 0, 'soft-ding')                  # NVDA tile and its first ding
for k, bt in enumerate([22.3, 22.8, 23.3]): ev(bt, 'paper', 0.28, [0, -0.6, 0.6][k], 'flip-card')  # cards flip down
for k in range(9): ev(26.0 + 0.16 * k, 'glass', 0.15 - 0.01 * k, -0.7 + 0.18 * k)    # logo wall tiles pop in
ev(26.6, 'btn', 0.35, 0); ev(28.0, 'wood', 0.3, 0)                                  # counter slab, caption band
for k, bt in enumerate([29.85, 30.35, 30.85]): ev(bt, 'wood', 0.26, -0.3 + 0.3 * k) # bars appear (with the pops)
ev(35.2, 'chime', 0.3, -0.5, 'correct-ding')                                        # check mark: "real"
ev(37.0, 'paper', 0.3, 0, 'paper')                                                  # cards pulled together
for k in range(3): ev(46.1 + 0.5 * k, 'glass', 0.3, 0)                              # result rows appear
ev(49.15, 'chime', 0.34, 0.4, 'soft-ding')                                          # verified: ding with the stamp
for k, bt in enumerate([52, 54, 56, 58]): ev(bt, 'paper', 0.26, 0.3, 'flip-card')   # each feature card flips in
for k, bt in enumerate([54.45, 54.7, 54.95]): ev(bt, 'coin', 0.34, 0.5)             # tokens come out of the wallet
for k, bt in enumerate([56.65, 56.9, 57.15]): ev(bt, 'glass', 0.26, 0.5)            # report bars fill
ev(58.3, 'wood', 0.34, 0.4); ev(58.9, 'wood', 0.3, 0.6)                             # braces and "v1" appear
for k in range(8): ev(61.4 + 0.25 * k, 'typewriter', 0.2, -0.3)                     # JSON lines print
for k, bt in enumerate([68.1, 68.6, 69.1, 69.6, 70.1, 70.6, 71.1]): ev(bt, 'shutter', 0.3, [-0.5, 0.5, -0.3, 0.4, -0.5, 0.5, 0][k])  # each archive photo "snaps" in
ev(78.2, 'chime', 0.34, 0, 'soft-ding')                                             # mark lands: final ding

for beat, kind, g, pan, name in E:
    if kind == 'key':   y = vary(pick('key'), 0.6, 2)
    elif kind == 'tick': y = vary(pick('tick'), 0.5, 2)
    elif kind == 'click': y = vary(pick('click', name), 0.3, 1.5)
    elif kind == 'pop':  y = vary(pick('pop', name), 1.5, 1.5)
    elif kind == 'thud': y = vary(pick('thud', name), 1.0, 1.5)
    elif kind == 'hit':  y = vary(pick('hit', name), 0.2, 1)
    elif kind == 'stamp': y = vary(pick('stamp', name), 0.3, 1)
    elif kind in ('typewriter', 'shutter', 'paper', 'glass', 'wood', 'chime', 'coin', 'btn'): y = vary(pick(kind, name), 0.5, 1.5)
    if name and kind in ('key',): y = vary(pick('key', name), 0.3, 1.5)
    add(y, b(beat), g, pan)

out = np.stack([L, R], 1)
sf.write(os.path.join(HERE, 'sfx.wav'), out / (np.abs(out).max() + 1e-9) * 0.9, SR, subtype='PCM_16')
print('events', len(cues) + len(E), 'peak', round(float(np.abs(out).max()), 2))
