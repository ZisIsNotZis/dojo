"""An independent, deliberately narrow check of positive integer readings."""
import re
D='零一二三四五六七八九'
NUM=re.compile(r'[0-9]+|[零一二三四五六七八九十两]+')
def number(s):
    if s.isascii():return int(s) if len(s)<10 else None
    s=s.replace('两','二')
    if len(s)==1 and s in D:return D.index(s)
    if re.fullmatch('[一二三四五六七八九]?十[一二三四五六七八九]?',s):
        a,b=s.split('十')
        return (D.index(a) if a else 1)*10+(D.index(b) if b else 0)
    return None

def explicit(text):
    text=text.replace('百分之','')
    if re.search(r'撤|未|未知|暂|缺|无记录|没|待|取消|预计|可能|猜|传闻|据说|负|[百千万亿点.\-～~]|至少|不超过|大约|将近|约为|多于|少于',text):return None
    hits=NUM.findall(text)
    return number(hits[0]) if len(hits)==1 else None

def verify(notes,answers):
    out=dict(answers)
    for k,a in answers.items():
        if a is not None and not a[1]:
            value=explicit(notes[k])
            if value is not None:out[k]=(value,())
    return out

def labeled(text):
    parts=re.split('[：:]',text,maxsplit=1)
    if len(parts)!=2:return explicit(text)
    clause=re.split('[，。；]',parts[1],maxsplit=1)[0]
    if not NUM.match(clause) or re.search('撤|未知|无法核实|作废|不准',text):return None
    return explicit(clause)
