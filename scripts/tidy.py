"""Typographic clean-up of names, places and quoted biographies. It changes how text is shown, never what it says."""
import re
NAMES=[(r'\bSIde','Side'),(r'\bWI(?=lliam)','Wi'),(r'^\d+\. ',''),(r'\b\d+gg[fm]\b',''),(r'\bGgm\d+\b',''),(r'\bG\.m\. Gm\b','G.M.'),(r'\b1c12r\b',''),(r'\bSpouse of\b',''),(r'\(End of Line\)',''),(r'\(\w*GMother\)',''),(r'(?<=[a-z])\d\b',''),(r' \?+Datter\b',''),(r'\bPierre Gendreau 1 dit','Pierre Gendreau dit'),(r'\bBasttiaansd','Bastiaansd'),(r'\bLandry 4th','Landry'),(r' twin\?',''),(r'\bJohann\?','Johann'),(r'(Mother|Father) not known by name \(UNKNOWN\)',r'\1 not known by name'),(r'Unknown Sister of','Sister of'),(r' ?\(?\bUNKNOWN\b\)?',''),(r'\(surname unknown\)|\(Maiden Name Unknown\)','(maiden name not known)')]
def name(s):
    for a,b in NAMES:s=re.sub(a,b,s)
    return re.sub(r'\s+',' ',s).strip(' ,;')
def spot(s):
    if not s:return s
    t=re.sub(r'\(\s*\)','',s);t=re.sub(r'\s*;\s*',', ',t)
    t=re.sub(r'(^|,)\s*(\d{4,7})\s*(?=,|$)','',t)                    # film numbers and postcodes
    t=re.sub(r'\s*,(?:\s*,)+\s*',', ',t);t=re.sub(r',(?=\S)',', ',t)   # empty steps, missing spaces
    t=re.sub(r'\s+,',',',t);t=re.sub(r'\(\s+','(',t);t=re.sub(r'\s+\)',')',t)
    t=re.sub(r'\s+',' ',t).strip(' ,');t=re.sub(r'^of,? ','',t)
    return t+')' if t.count('(')==t.count(')')+1 else t
def text(t):
    t=re.sub(r'\{\{\w+\|([^{}]*)\}\}?',r'\1',t);t=re.sub(r'\[{1,2}[^\[\]|]+-\d+\|([^\[\]]+)\]{1,2}',r'\1',t)
    t=t.replace('&nbsp;',' ').replace('\ufffd','').replace('[[','').replace(']]','')
    t=re.sub(r'\b(and|in|the|of|à|et|de|to|a|at|on|was) \1\b(?!-)',r'\1',t)
    t=re.sub(r'(?<=[a-zé]{3})\.(?=[A-ZÉ][a-zé]+ )','. ',t);t=re.sub(r' +([,.])(?=\s|$)(?!\.)',r'\1',t)
    t=re.sub(r',(?:\s*,)+',',',t);t=re.sub(r'\.,(?= (?:au|le) )',',',t);t=re.sub(r'(?<!\.)\. ?\.(?= [A-ZÉ])','.',t)
    return re.sub(r'  +',' ',t).strip()
