"""Generates natural neural voice clips (Microsoft Edge voices) for every phrase in phrases.json."""
import asyncio, json, os, sys
import edge_tts

ROOT = os.path.join(os.path.dirname(__file__), '..')
VOICES = {
    'girl': {'ar': ('ar-SA-ZariyahNeural', '+0%', '+18Hz'), 'en': ('en-US-AnaNeural', '+0%', '+0Hz')},
    'mom':  {'ar': ('ar-SA-ZariyahNeural', '-6%', '+0Hz'),  'en': ('en-US-JennyNeural', '-6%', '+0Hz')},
}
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
                await edge_tts.Communicate(p['t'], voice, rate=rate, pitch=pitch).save(out)
                if os.path.getsize(out) > 500:
                    done[style].add(p['k']); return
            except Exception as e:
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
