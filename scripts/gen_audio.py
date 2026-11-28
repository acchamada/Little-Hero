"""Generates natural neural voice clips (Microsoft Edge voices) for every phrase in phrases.json."""
import asyncio, json, os, sys
import edge_tts

ROOT = os.path.join(os.path.dirname(__file__), '..')
CFG = json.load(open(os.path.join(ROOT, 'voices.json'), encoding='utf-8'))
VOICES = {s: {L: tuple(v) for L, v in d.items()} for s, d in CFG.items()}
phrases = json.load(open(os.path.join(ROOT, 'phrases.json'), encoding='utf-8'))
sem = asyncio.Semaphore(6)
done = {s: set() for s in VOICES}
fails = 0

async def one(style, p):
    global fails
    voice, rate, pitch = VOICES[style][p['L']]
    out = os.path.join(ROOT, 'www', 'audio', style, p['k'] + '.mp3')
    if os.path.exists(out) and os.path.getsize(out) > 500:
        done[style].add(p['k']); return
    async with sem:
        for attempt in range(4):
            try:
                raw = out + '.raw.mp3'
                await asyncio.wait_for(edge_tts.Communicate(p.get('ts') or p['t'], voice, rate=rate, pitch=pitch).save(raw), 30)
                # trim leading/trailing silence so clips play back to back without gaps
                pr = await asyncio.create_subprocess_exec('ffmpeg', '-nostdin', '-y', '-loglevel', 'error', '-i', raw, '-af',
                    'silenceremove=start_periods=1:start_threshold=-60dB:start_silence=0.04,areverse,silenceremove=start_periods=1:start_threshold=-60dB:start_silence=0.04,areverse,afade=t=in:st=0:d=0.015,apad=pad_dur=0.06',
                    '-ac', '1', '-ar', '24000', '-b:a', '96k', out, stdin=asyncio.subprocess.DEVNULL)
                try:
                    await asyncio.wait_for(pr.wait(), 30)
                except asyncio.TimeoutError:
                    pr.kill()
                if pr.returncode != 0 or not os.path.exists(out) or os.path.getsize(out) < 500:
                    os.replace(raw, out)
                elif os.path.exists(raw):
                    os.remove(raw)
                if os.path.getsize(out) > 500:
                    done[style].add(p['k'])
                    n = sum(len(v) for v in done.values())
                    if n % 200 == 0: print('progress', n, flush=True)
                    return
            except (Exception, asyncio.TimeoutError) as e:
                err = e
            await asyncio.sleep(1.5 * (attempt + 1))
        fails += 1
        if os.path.exists(out): os.remove(out)
        print('FAILED', style, p['k'], p['t'][:40], file=sys.stderr)

async def main():
    for s in VOICES:
        os.makedirs(os.path.join(ROOT, 'www', 'audio', s), exist_ok=True)
    await asyncio.gather(*(one(s, p) for s in VOICES for p in phrases))
    keep = {p['k'] for p in phrases}
    for s in VOICES:  # drop clips no longer used
        d = os.path.join(ROOT, 'www', 'audio', s)
        for f in os.listdir(d):
            if f[:-4] not in keep: os.remove(os.path.join(d, f))
    json.dump({s: sorted(done[s]) for s in VOICES}, open(os.path.join(ROOT, 'www', 'audio', 'manifest.json'), 'w'))
    print({s: len(done[s]) for s in VOICES}, 'failed:', fails)

asyncio.run(main())
