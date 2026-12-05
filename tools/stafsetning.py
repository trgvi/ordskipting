import sys, os, unicodedata
out=sys.argv[1]
chars=[chr(c) for c in range(0x30,0x250) if chr(c).isalpha() or chr(c).isdigit()]
chars+=["'", "’", "."]
chars=sorted(set(chars), key=ord)
aff="""# Íslenska fyrir InDesign: stafsetningarhluti sem samþykkir öll orð.
# Tilgangur: InDesign skráir íslensku sem fullbúið tungumál (án sviga),
# en engin orð eru merkt sem villur og engar tillögur gefnar.
# Hvert tákn er stakt „orð“ og leyfilegt er að setja hvaða tákn sem er saman.
SET UTF-8
WORDCHARS 0123456789'’-
COMPOUNDFLAG X
COMPOUNDMIN 1
ONLYMAXDIFF
MAXDIFF 0
NOSPLITSUGS
MAXNGRAMSUGS 0
"""
open(os.path.join(out,'is_IS.aff'),'w',encoding='utf-8').write(aff)
with open(os.path.join(out,'is_IS.dic'),'w',encoding='utf-8') as f:
    f.write(f"{len(chars)}\n")
    for ch in chars: f.write(f"{ch}/X\n")
print(len(chars))
