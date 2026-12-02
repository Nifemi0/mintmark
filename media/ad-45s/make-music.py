# Time-stretch a real track to the film's tempo and place its drop on a film beat.
# Here: "Over Loaded" 107.666 BPM -> 100 BPM, original drop at 11.889 s -> film 12.0 s, 54 s long.
import subprocess
SRC_BPM, FILM_BPM, DROP_SRC, DROP_FILM, DUR = 107.666, 100.0, 11.889, 12.0, 54
ratio = FILM_BPM / SRC_BPM
off = DROP_SRC / ratio - DROP_FILM          # seconds trimmed from the stretched start
run = lambda a: subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y'] + a, check=True)
run(['-i', 'sounds/music/over-loaded-hiphop-original.ogg', '-af', f'volume=-6dB,rubberband=tempo={ratio:.6f}:transients=crisp:detector=compound:phase=laminar', '-ar', '48000', '-c:a', 'pcm_f32le', '/tmp/stretched.wav'])
run(['-ss', f'{off:.4f}', '-t', str(DUR), '-i', '/tmp/stretched.wav', '-af', f'afade=t=out:st={DUR-2.8}:d=2.8:curve=qsin', '-ar', '48000', '-c:a', 'pcm_f32le', 'music.wav'])
print('music.wav written, trimmed start', round(off, 3))
