# Verkefni fyrir ChatGPT: samskeyti með BinPackage

**Markmið:** fá samskeytagreiningu Miðeindar (BinPackage, `pip install islenska`) á öll orð verkefnisins, svo Claude geti borið hana saman við eigin samskeytagreiningu og notað hana í fyrra þrepi orðskiptingarinnar.

## Inntak
`verkefni/binpackage-inntak.txt`: eitt orð í línu, lágstafir, UTF-8 (um 350 þúsund orð).

## Úttak
`verkefni/binpackage-samskeyti.tsv`, UTF-8, tab-aðskilið, haus:

```
orð	samskeyti	aðferð	uppflettimynd
```

- **orð:** nákvæmlega eins og í inntakinu.
- **samskeyti:** orðið með bandstriki AÐEINS á mótum orðhluta (stofnamótum), t.d. `strætis-vagna-bílstjóri`, `akranes-kaupstað`. Engin atkvæðaskipting. Ef orðið er ekki samsett: orðið óbreytt.
- **aðferð:** eitt af
  - `bin-samsett`: BinPackage gaf samsetningargreiningu (bandstrik í `ord`/uppflettimynd),
  - `bin-ósamsett`: orðið er í BÍN og BinPackage telur það ekki samsett,
  - `bin-án-greiningar`: orðið er í BÍN sem heild en samsetning þess er ekki greind (algengt fyrir samsett orð sem eru sjálf í BÍN, t.d. `bókahilla`),
  - `óþekkt`: BinPackage finnur orðið ekki.
- **uppflettimynd:** fyrsta uppflettimynd sem BinPackage skilar (með bandstrikum ef samsett), annars autt.

## Mikilvægt
1. Samsett orð sem eru sjálf í BÍN fá ekki bandstrik í BinPackage. Athugaðu hvort pakkinn býður leið til að greina samsetningu þeirra samt (t.d. samsetningargreininguna sem er notuð fyrir orð utan BÍN). Ef svo er: notaðu hana og merktu `bin-samsett`. Skráðu í `verkefni/binpackage-athugasemdir.md` hvaða aðferð var notuð (falla- og útgáfuheiti, `islenska.__version__`).
2. Ef BinPackage gefur fleiri en eina greiningu: veldu þá sem hann skilar fyrst og skráðu fjölda greininga í athugasemdirnar (heildartölur nægja).
3. Engin handvirk leiðrétting. Þetta á að vera hrein úttak BinPackage svo hægt sé að mæla það.
4. Ekki breyta öðrum skrám í repoinu.

## Skil
Grein `binpackage-samskeyti`, pull request á `main`, sameina og láta Tryggva vita.
