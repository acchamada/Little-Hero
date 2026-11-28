"""Adds full Arabic diacritics to spoken Arabic phrases so the neural voice pronounces them correctly.
Writes field 'ts' (speech text) into phrases.json; on-screen text is unchanged and clip keys stay the same."""
import json, re, sys, warnings, os
warnings.filterwarnings('ignore')
from mishkal import tashkeel
from pyarabic import araby

ROOT = os.path.join(os.path.dirname(__file__), '..')
PATH = os.path.join(ROOT, 'phrases.json')
vt = tashkeel.TashkeelClass()

# Words the automatic tool gets wrong, keyed by their bare letters (no diacritics).
FIX = {
    'احسنت': 'أَحْسَنْتِ',      # praise addressed to a girl
    'احسنتي': 'أَحْسَنْتِ',
    'بطلة': 'بَطَلَةُ',
    'يا بطلة': 'يَا بَطَلَةُ',
    'بطل': 'بَطَلُ',
    'صليت': 'صَلَّيْتُ',
    'الله': 'اللَّهُ',
    'صلاة': 'صَلَاة',
    'الصلاة': 'الصَّلَاة',
    'واختر': 'وَاخْتَرْ',
    'واختره': 'وَاخْتَرْهُ',
    'عليه': 'عَلَيْهِ',
    'صلى': 'صَلَّى',
    'وسلم': 'وَسَلَّمَ',
    'النبي': 'النَّبِيُّ',
    'اختبأ': 'اخْتَبَأَ',
}

def bare(w):
    return araby.strip_tashkeel(w)

HARAKAT = '\u064b\u064c\u064d\u064e\u064f\u0650\u0651\u0652'

def end_clean(tok):
    # Drop case endings (i'rab) at the end of words: wrong case endings sound stilted, and most
    # spoken Arabic reads nouns with a pause vowel. Keep the vowel on a final ت (verb suffix).
    m = re.match(r'^(.*?)([\u064b-\u064e\u064f\u0650]*)$', tok)  # shadda and sukun are kept
    if not m:
        return tok
    core, end = m.group(1), m.group(2)
    if core.endswith('ت') or core.endswith('ي') and end.endswith('ِ'):
        return tok
    return core

def fix_tokens(text):
    out = []
    for tok in text.split(' '):
        b = bare(tok)
        t = FIX.get(b, tok)
        out.append(end_clean(t))
    return ' '.join(out)

def vocalize(text):
    # keep punctuation separated so the tool does not merge neighbouring words
    spaced = re.sub(r'([،؟:!.])', r' \1 ', text)
    spaced = re.sub(r'\s+', ' ', spaced).strip()
    v = vt.tashkeel(spaced)
    v = re.sub(r'\s+([،؟:!.])', r'\1', v)
    v = re.sub(r'([،؟:!.])(?=\S)', r'\1 ', v)
    return fix_tokens(v.strip())

phrases = json.load(open(PATH, encoding='utf-8'))
for p in phrases:
    p['ts'] = vocalize(p['t']) if p['L'] == 'ar' else p['t']
json.dump(phrases, open(PATH, 'w', encoding='utf-8'), ensure_ascii=False)
print('vocalized', sum(1 for p in phrases if p['L'] == 'ar'))
