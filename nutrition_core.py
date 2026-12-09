import csv, math, unicodedata
from pathlib import Path
from functools import lru_cache
SOURCE='文部科学省 日本食品標準成分表（八訂）増補2023年（2026年3月27日更新）'
FIELDS={'kcal':'ENERC_KCAL','P(g)':'PROT-','F(g)':'FAT-','C(g)':'CHOCDF-','食物繊維(g)':'FIB-','カルシウム(mg)':'CA','鉄(mg)':'FE','マグネシウム(mg)':'MG','カリウム(mg)':'K','ビタミンA(μg)':'VITA_RAE','ビタミンB1(mg)':'THIA','ビタミンB2(mg)':'RIBF','ビタミンB6(mg)':'VITB6A','ビタミンB12(μg)':'VITB12','葉酸(μg)':'FOL','ビタミンC(mg)':'VITC','ビタミンD(μg)':'VITD','ビタミンE(mg)':'TOCPHA','食塩相当量(g)':'NACL_EQ'}
@lru_cache(maxsize=1)
def foods():
    with (Path(__file__).parent/'data'/'food_composition.csv').open(encoding='utf-8-sig',newline='') as f:
        return {r['code']:r for r in csv.DictReader(f)}
def numeric(v):
    s=unicodedata.normalize('NFKC',str(v)).strip().strip('()')
    if s=='Tr': return 0.0
    try:
        n=float(s); return n if math.isfinite(n) and n>=0 else None
    except ValueError: return None

def calculate(code, grams):
    r=foods()[code]; g=float(grams)
    if not math.isfinite(g) or g<0: raise ValueError('invalid grams')
    return {k:None if (v:=numeric(r.get(c))) is None else v*g/100 for k,c in FIELDS.items()}
ALIASES={'玄米ご飯':'01085','玄米ごはん':'01085','高野豆腐（乾燥）':'04042','高野豆腐(乾燥)':'04042','高野豆腐（煮物）':'04087','無調整豆乳':'04052','豆乳':'04052','きなこ':'04029','きな粉':'04029','蜂蜜':'03022','はちみつ':'03022','クコの実':'07185','なつめ':'07095','ブラックコーヒー':'16045','コーヒー':'16045'}
def norm(s): return unicodedata.normalize('NFKC',str(s)).replace(' ','').replace('　','')
def candidates(name):
    q=norm(name); db=foods(); alias=ALIASES.get(name)
    if alias: return [alias]
    return [k for k,r in db.items() if q and q in norm(r['name'])][:30]
