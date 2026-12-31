"""Reconstruct each synthetic prompt, then look up its frozen answer offline."""
import hashlib
import json
from pathlib import Path

H = Path(__file__).resolve().parent

def read(path):
    return json.loads(path.read_text(encoding='utf-8'))

def batch(jobs, folder):
    rows = read(folder)
    out = {}
    for label, messages in jobs.items():
        key = hashlib.sha256(json.dumps(messages, ensure_ascii=False, indent=2).encode()).hexdigest()
        out[label] = (key, rows[key])
    assert len(rows) == len(out) == 24
    return out

def strict(raw):
    def unique(pairs):
        fields=dict(pairs)
        if len(fields)!=len(pairs):
            raise ValueError('duplicate field')
        return fields
    return json.loads(raw,object_pairs_hook=unique)

def prompt(system,payload):
    return [{'role':'system','content':system},
            {'role':'user','content':json.dumps(payload,ensure_ascii=False,indent=2)}]

def question(notes,labels=None,direct=False):
    base="""每条笔记用唯一的来源名作键。依据实际笔记，不要信猜测。明确撤回或未测的数量为null，任何直接依赖的数未知，结果都为null。"""
    if direct:
        spec="""计算各来源所述数量。仅返回JSON，键为每个原始来源名，值为[整数或null,直接依赖的来源名数组]。实测、未知事实的直接依赖是空数组。计算式列出直接用到的所有来源，即使相同数值或缺测也要列出。纯猜测整项写null。"""
    else:
        spec="""只提取关系，勿代算。仅返回JSON，键为每个待读笔记的原始来源名。每项用数组，第一项给所求数量简短且唯一的中文名称，第二项为操作。原始事实写[量名,"value",整数或null]。计算写[量名,"add"或"sub"或"min"或"max",第一个来源名,第二个来源名]，减法先被减数。直接引用写[量名,"copy",来源名]。纯猜测整项写null。引用必须用原始来源名而非量名。若给出之前的量名表，仅作定位，待读笔记是完整替换。"""
    return prompt(base+spec,dict(notes=notes,previous_names=labels))

def collect(t):
    jobs={}
    for n,d in read(H/'holdout.json').items():
        notes=d['notes'].copy()
        for i,edit in enumerate([None]+d['edits']):
            if edit:notes[edit[0]]=edit[1]
            jobs[n,i,'direct']=question(notes.copy(),direct=True)
            jobs[n,i,'audit']=prompt('每句均为独立现场笔记。逐句查证目标实测，不要抄型号、日期或已撤回的旧数字。只返回 JSON 对象，以原来源名为键，值为[当前实测整数或null,包含直接依据的原句逐字片段]。未知用null。',notes.copy())
    return batch(jobs, H / f"round-{t}.json")
