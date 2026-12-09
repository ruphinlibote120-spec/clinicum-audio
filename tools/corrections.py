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
 '4AT': 'test des quatre a', 'Rota1': 'rota un', 'Rota2': 'rota deux', '0by25': 'zéro d’ici vingt-cinq',
 # schémas antituberculeux (chiffre = mois ; R rifampicine, H isoniazide, Z pyrazinamide, E éthambutol, P rifapentine, M moxifloxacine)
 '1HP': 'un mois d’isoniazide et de rifapentine', '3HP': 'trois mois d’isoniazide et de rifapentine',
 '2HPM': 'deux mois d’isoniazide, de rifapentine et de moxifloxacine',
 '2HPMZ': 'deux mois d’isoniazide, de rifapentine, de moxifloxacine et de pyrazinamide',
 '2HR': 'deux mois d’isoniazide et de rifampicine', '2HRZ': 'deux mois d’isoniazide, de rifampicine et de pyrazinamide',
 '2RHZ': 'deux mois de rifampicine, d’isoniazide et de pyrazinamide',
 '2RHZE': 'deux mois de rifampicine, d’isoniazide, de pyrazinamide et d’éthambutol',
 '4RH': 'quatre mois de rifampicine et d’isoniazide',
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

def pre(t):
    """Avant les règles d'unités : les codes lettres-chiffres sont lus selon leur sens."""
    return _CODES_RX.sub(lambda m: CODES[m.group(1)], t)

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
