"""Makes one short sample per candidate voice so the parent can choose."""
import asyncio, os, edge_tts
OUT = 'samples'
AR = 'أهلاً يا بطلة! أحسنتِ، إجابة رائعة. هيا ننتقل إلى السؤال التالي: كم صلاة نصلي في اليوم؟'
EN = 'Hello, superstar! Great job, that is correct. Let us go to the next question: how many days are in a week?'
VOICES = [('ar', v) for v in ['ar-SA-ZariyahNeural','ar-AE-FatimaNeural','ar-KW-NouraNeural','ar-QA-AmalNeural','ar-BH-LailaNeural','ar-OM-AyshaNeural','ar-JO-SanaNeural','ar-EG-SalmaNeural','en-US-AvaMultilingualNeural','en-US-EmmaMultilingualNeural']] + \
         [('en', v) for v in ['en-US-AnaNeural','en-US-JennyNeural','en-US-AriaNeural','en-US-AvaMultilingualNeural']]
async def main():
    os.makedirs(OUT, exist_ok=True)
    for i, (L, v) in enumerate(VOICES, 1):
        try:
            await edge_tts.Communicate(AR if L == 'ar' else EN, v).save(f'{OUT}/{i:02d}-{L}-{v}.mp3')
            print('ok', v)
        except Exception as e:
            print('fail', v, e)
asyncio.run(main())
