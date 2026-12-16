# -*- coding: utf-8 -*-
"""Corrections de lecture des audios Clinicum (10 déc. 2026) :
« plus » avec s prononcé (écrit « pluss »), « dose » avec z (« doze »), noms de germes en entier,
« = » lu « signifie » devant un mot, symboles (², ³, µ, %) dits en entier, codes lettres-chiffres lus selon leur sens."""
import re

PLUS = 'pluss'   # variante validée à l'écoute : le s final est prononcé

# --- codes mêlant lettres et chiffres : lecture fondée sur le sens ---
CODES = {
 'LC16m8': 'l c seize m huit', '20WBCT': 'test de coagulation du sang total en vingt minutes',
 '3TC': 'lamivudine', '99mTc': 'technétium quatre-vingt-dix-neuf m', 'hrp3': 'h r p trois',
 'p53': 'p cinquante-trois', 'p16': 'p seize', 'Cw6': 'c w six',
 'Glu6Val': 'substitution du glutamate par la valine en position six', 'IgG4': 'i g g quatre', 'HbA2': 'hémoglobine a deux',
 'iSGLT2': 'inhibiteur du s g l t deux', 'cmH2O': 'centimètres d’eau', 'IMbrave150': 'i m b r a v e cent cinquante',
 'PALM007': 'p a l m zéro zéro sept', 'MBP091': 'm b p zéro neuf un', 'A5263': 'a cinq deux six trois', 'AMC066': 'a m c zéro six six',
 'ChAd3': 'c h a d trois', 'Ty21a': 't y vingt et un a', 'VAR2CSA': 'v a r deux c s a', 'Xq27': 'x q vingt-sept', 'Xq28': 'x q vingt-huit',
 'ZnT8': 'z n t huit', 'cVDPV2': 'poliovirus circulant dérivé d’une souche vaccinale de type deux', 'mAb114': 'ansuvimab',
 'S1Q3T3': 's un q trois t trois', 'SNNOOP10': 's n n o o p dix', 'PARAMEDIC2': 'paramédic deux', 'PLA2R': 'p l a deux r',
 '4AT': 'test des quatre a', 'del(17p)': 'délétion dix-sept p', '17p': 'dix-sept p', '4H/4T': 'les quatre h et les quatre t',
 'βhCG': 'bêta h c g', '2RHZ(E)': 'deux mois de rifampicine, d’isoniazide, de pyrazinamide et éventuellement d’éthambutol', 'Rota1': 'rota un', 'Rota2': 'rota deux', '0by25': 'zéro d’ici vingt-cinq',
 # schémas antituberculeux (chiffre = mois ; R rifampicine, H isoniazide, Z pyrazinamide, E éthambutol, P rifapentine, M moxifloxacine)
 '1HP': 'un mois d’isoniazide et de rifapentine', '3HP': 'trois mois d’isoniazide et de rifapentine',
 '2HPM': 'deux mois d’isoniazide, de rifapentine et de moxifloxacine',
 '2HPMZ': 'deux mois d’isoniazide, de rifapentine, de moxifloxacine et de pyrazinamide',
 '2HR': 'deux mois d’isoniazide et de rifampicine', '2HRZ': 'deux mois d’isoniazide, de rifampicine et de pyrazinamide',
 '2RHZ': 'deux mois de rifampicine, d’isoniazide et de pyrazinamide',
 '2RHZE': 'deux mois de rifampicine, d’isoniazide, de pyrazinamide et d’éthambutol',
 '4RH': 'quatre mois de rifampicine et d’isoniazide',
 # 15 déc. 2026 (audios des fiches enrichies)
 'anti-H2': 'antihistaminique H deux', '5-FU': 'cinq-fluorouracile', 'G-CSF': 'facteur de croissance des granulocytes',
 'GPIIb/IIIa': 'glycoprotéine deux b trois a', 'MIS-C': 'syndrome inflammatoire multisystémique de l’enfant',
 'STRONG-HF': 'strongue h f', 'STEP-HFpEF': 'stèpe h f p e f', 'EMPACT-MI': 'empacte m i', 'DAPA-MI': 'dapa m i', 'CLEAR SYNERGY': 'clire synergie', 'SUMMIT': 'sommite', 'KALUMA': 'kalouma', 'BE-PEOPLE': 'bi pipeul', 'PROGNOSIS': 'prognosisse', 'INTEGRATE': 'intégrate', 'PRONANUT': 'programme national de nutrition', 'vaccin VPOn2': 'nouveau vaccin polio oral de type deux', 'VPOn2': 'nouveau vaccin polio oral de type deux', 'RTS,S/paludisme': 'vaccin antipaludique erre té esse esse', 'RTS,S': 'erre té esse esse', 'EDS-RDC': 'enquête démographique et de santé', 'R21': 'erre vingt-et-un', 'STELLAR': 'stélar', 'G6PD': 'glucose-six-phosphate déshydrogénase', 'ECHELON-1': 'échelon un', 'NELSON': 'nelsonne', 'ADAURA': 'adora', 'FLAURA': 'flora', 'KyberSept': 'kibèrsepte', 'SCARLET': 'scarlette', 'HALT-IT': 'halte itte', 'Lancet': 'lancette',
}
_CODES_RX = re.compile(r'(?<![A-Za-z0-9])(' + '|'.join(sorted(map(re.escape, CODES), key=len, reverse=True)) + r')(?![A-Za-z0-9])')

# --- sigles de scores, essais et sociétés : épelés lettre par lettre (non prononçables) ---
SPELLED = ['IADPSG', 'TOBOGM', 'USPSTF', 'ISCVID', 'PNLTHA', 'IMASOY', 'LRINEC', 'PECARN', 'DUMBELS', 'ASCEPT', 'STARRT', 'THESUS']

# --- noms de germes abrégés -> nom complet ---
_G = {'A':{'albopictus':'Aedes'},
 'B':{'abortus':'Brucella','canis':'Brucella','melitensis':'Brucella','suis':'Brucella','crocidurae':'Borrelia','duttonii':'Borrelia',
      'hispanica':'Borrelia','recurrentis':'Borrelia','timori':'Borrelia'},
 'C':{'dimidiata':'Chrysops','gattii':'Cryptococcus','glabrata':'Candida','trachomatis':'Chlamydia'},
 'E':{'coli':'Escherichia','faecalis':'Enterococcus','histolytica':'Entamoeba'},
 'G':{'fuscipes':'Glossina','morsitans':'Glossina'},
 'H':{'ducreyi':'Haemophilus','influenzae':'Haemophilus','pylori':'Helicobacter'},
 'M':{'catarrhalis':'Moraxella','genitalium':'Mycoplasma','lepromatosis':'Mycobacterium'},
 'N':{'gonorrhoeae':'Neisseria'}, 'P':{'knowlesi':'Plasmodium'},
 'R':{'africae':'Rickettsia','conorii':'Rickettsia','typhi':'Rickettsia'},
 'S':{'aureus':'Staphylococcus','lugdunensis':'Staphylococcus','bovis':'Streptococcus','gallolyticus':'Streptococcus','pneumoniae':'Streptococcus',
      'pyogenes':'Streptococcus','damnosum':'Simulium','guineensis':'Schistosoma','haematobium':'Schistosoma','japonicum':'Schistosoma',
      'mansoni':'Schistosoma','mekongi':'Schistosoma'},
 'T':{'indotineae':'Trichophyton','violaceum':'Trichophyton','pallidum':'Treponema','saginata':'Taenia','solium':'Taenia'},
 'V':{'cholerae':'Vibrio'}, 'W':{'bancrofti':'Wuchereria'}}
_GENUS_RX = re.compile(r'\b([A-Z])\. ([a-z]{3,})\b')

_TB_SEQ = re.compile(r'(?<![A-Za-z0-9])(\d(?:RHZ\(E\)|RHZE|RHZ|HRZ|HR|HPMZ|HPM))\s?/\s?(\d(?:RH|HPM|HR))(?![A-Za-z0-9])')
_EN = [(r'20-minute whole blood clotting test,?\s*', ''), (r'Helping Babies Breathe', 'Aider les bébés à respirer'),
       (r'nodding syndrome', 'syndrome du hochement de tête'), (r'\bmonitoring\b', 'monitorage'), (r'\bMonitoring\b', 'Monitorage'),
       (r'\bcraving\b', 'envie irrépressible'), (r'test and not treat', 'tester sans traiter'), (r'screen and treat', 'dépister et traiter'), (r'watch and wait', 'surveillance simple'), (r'Life for a Child', 'programme d’aide « une vie pour un enfant »')]
def pre(t):
    """Avant les règles d'unités : codes lettres-chiffres lus selon leur sens, lettres grecques et termes anglais en français."""
    t = _TB_SEQ.sub(r'\1 puis \2', t)
    t = _CODES_RX.sub(lambda m: CODES[m.group(1)], t)
    t = t.replace('β', 'bêta').replace('α', 'alpha').replace('γ', 'gamma')
    for rx, r in _EN: t = re.sub(rx, r, t)
    return t

def eq(t):
    """« = » : « signifie » devant un mot (« p s a supérieur à 100 = métastases »), « égale » devant un chiffre."""
    t = re.sub(r'\b(Traitement|Prise en charge|Conduite à tenir)\s?=\s?', r'\1 : ', t)
    t = re.sub(r'\s?=\s?(?=1ère\b)', ' est la ', t).replace('est la 1ère', 'est la première')
    t = re.sub(r'\s?=\s?(?=[A-Za-zÀ-ÿ])', ' signifie ', t)
    return t.replace('=', ' égale ')

_NEG = re.compile(r"\bn[e’']")
def _plus_fin(m):
    t = m.string
    return m.group(0) if _NEG.search(t[max(0, m.start() - 70):m.start()]) else PLUS

def post(t):
    # tirets longs, décimales, abréviations à point
    t = re.sub(r'(?<!\w)[–—](?=\d)', 'moins ', t)
    t = re.sub(r'(?<=\S)[–—](?=\S)', ' et ', t); t = re.sub(r'\s[–—]\s', ', ', t)
    t = re.sub(r'(?<=\d)\.(?=\d)', ' point ', t)
    t = re.sub(r'\bSt\.', 'Saint', t); t = re.sub(r'\béd\.', 'édition', t)
    t = re.sub(r'\bet ou ou\b', 'et ou', t)
    # barres obliques restantes
    t = re.sub(r'\b((?:19|20)\d\d)/((?:19|20)\d\d)\b', r'\1 à \2', t)
    t = re.sub(r'\b((?:19|20)\d\d)/(?=[A-Za-zÀ-ÿ])', r'\1 et ', t)
    t = re.sub(r'\bjour (\d+)/jour (\d+)', r'jour \1 et jour \2', t)
    t = t.replace('oxygène/fraction', 'oxygène sur fraction').replace('trois/t quatre', 'trois et t quatre').replace('c trois/c quatre', 'c trois et c quatre')
    t = re.sub(r'(\d)\s?/\s?patient-année', r'\1 par patient-année', t)
    t = re.sub(r'(?<![\w/])(\d+)/(\d+(?: \d{3})*)(?![\w/])', r'\1 sur \2', t)
    t = re.sub(r'(?<=[\wÀ-ÿ)])\s?/\s?(?=[\wÀ-ÿ(])', ' ou ', t)
    t = t.replace('/', ' ou ')
    t = re.sub(r'\.\s?([;,:])', r'\1', t)
    t = re.sub(r'\bCushing\b', 'Couching', t)
    # symboles dits en entier
    t = t.replace('µW ou cm²/nm', 'microwatts par centimètre carré par nanomètre')
    t = re.sub(r'mètre²\s?/\s?j\b', 'mètre carré par jour', t)
    t = t.replace('mètre²', 'mètre carré').replace('cm²', 'centimètre carré')
    t = re.sub(r'\bou mm³', 'par millimètre cube', t).replace('mm³', 'millimètre cube')
    t = re.sub(r'u effe cé ou (mL|millilitre)', 'u effe cé par millilitre', t)
    t = t.replace('10³', 'dix puissance trois')
    t = re.sub(r'(\d)\s?µm\b', r'\1 micromètres', t)
    t = re.sub(r'kilo\s?/\s?%\s?surface', 'kilo par pour cent de surface', t)
    t = re.sub(r'%', ' pour cent', t)
    # noms de germes en entier
    t = _GENUS_RX.sub(lambda m: (_G.get(m.group(1), {}).get(m.group(2)) + ' ' + m.group(2)) if _G.get(m.group(1), {}).get(m.group(2)) else m.group(0), t)
    # « plus » avec s prononcé : en plus, au plus, ou/et plus, de plus, plus en fin de phrase
    t = re.sub(r'(?<!plus )\b(en|au) plus\b', r'\1 ' + PLUS, t)
    t = re.sub(r'\b(ou|et) plus\b(?!\s+(?:de\b|d[’\']|que\b|ou\b|tard\b|tôt\b|encore\b))', r'\1 ' + PLUS, t)
    t = re.sub(r'\bde plus\b(?! en plus)', 'de ' + PLUS, t)
    t = re.sub(r'\bplus(?=\s*(?:[.;:,)]|$))', _plus_fin, t)
    # « dose » avec z (dose, doses, surdose, acidose, candidose…)
    t = re.sub(r'\b(\w*[dD])ose(s?)\b', r'\1oze\2', t)
    return t


# --- phrases trop longues : coupées aux « ; » (hors parenthèses) en phrases plus courtes ---
def _split_semicolons(s):
    segs, cur, depth = [], '', 0
    for i, ch in enumerate(s):
        if ch == '(': depth += 1
        elif ch == ')': depth = max(0, depth - 1)
        if ch == ';' and depth == 0 and i + 1 < len(s) and s[i + 1] == ' ':
            segs.append(cur.strip()); cur = ''
        else: cur += ch
    segs.append(cur.strip())
    return [x for x in segs if x]

def _split_on(s, sep):
    segs, cur, depth = [], '', 0
    for i, ch in enumerate(s):
        if ch == '(': depth += 1
        elif ch == ')': depth = max(0, depth - 1)
        if ch == sep and depth == 0 and i + 1 < len(s) and s[i + 1] == ' ':
            segs.append(cur.strip() + sep); cur = ''
        else: cur += ch
    segs.append(cur.strip())
    return [x for x in segs if x]

def split_long(t, limit=380, target=230):
    out = []
    for sent in re.split(r'(?<=[.!?])\s+', t):
        if len(sent) <= limit: out.append(sent); continue
        cur = ''
        for sg in _split_semicolons(sent):
            if cur and len(cur) + len(sg) + 2 > target:
                out.append(cur.rstrip(' ;,') + '.'); cur = sg
            else: cur = (cur + '; ' + sg) if cur else sg
        if cur: out.append(cur)
    out2 = []
    for sent in out:   # reste trop long : coupe d'abord aux deux-points (hors parenthèses)
        if len(sent) <= limit: out2.append(sent); continue
        sg = _split_on(sent, ':')
        if len(sg) > 1: out2 += [x.rstrip(':') + '.' if i < len(sg) - 1 else x for i, x in enumerate(sg)]
        else: out2.append(sent)
    res = []
    for sent in out2:   # reste trop long : dernier recours, coupe aux virgules (hors parenthèses)
        if len(sent) <= limit: res.append(sent); continue
        cur = ''
        for sg in _split_on(sent, ','):
            if cur and len(cur) + len(sg) + 1 > 260:
                res.append(cur.rstrip(' ;,') + '.'); cur = sg
            else: cur = (cur + ' ' + sg) if cur else sg
        if cur: res.append(cur)
    return ' '.join(res)
