"""Child-sounding samples: raises pitch and speed of adult neural voices (Edge has no Arabic child voices)."""
import asyncio, edge_tts
AR = 'أهلاً يا بطلة! أحسنتِ، إجابة رائعة. هيا ننتقل إلى السؤال التالي: كم صلاة نصلي في اليوم؟'
EN = 'Hello, superstar! Great job, that is correct. Let us go to the next question: how many days are in a week?'
OUT = '/home/claude/child_samples'
J = [
 ('ar','ar-SA-ZariyahNeural','+5%','+40Hz'),
 ('ar','ar-SA-ZariyahNeural','+8%','+70Hz'),
 ('ar','ar-SA-ZariyahNeural','+12%','+100Hz'),
 ('ar','ar-EG-SalmaNeural','+8%','+70Hz'),
 ('ar','ar-AE-FatimaNeural','+8%','+70Hz'),
 ('en','en-US-AnaNeural','+5%','+0Hz'),
 ('en','en-US-AnaNeural','+8%','+60Hz'),
]
async def one(i,L,v,r,p):
    await edge_tts.Communicate(AR if L=='ar' else EN, v, rate=r, pitch=p).save(f'{OUT}/{i:02d}-{L}-{v}-{r}-{p}.mp3')
async def main():
    await asyncio.gather(*(one(i,*j) for i,j in enumerate(J,1)))
asyncio.run(main())
