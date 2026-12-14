"""Build a self-contained page index from audited publisher headers and local files."""
import hashlib,json,re
from pathlib import Path
root=Path(__file__).resolve().parent
def read(name):
    return json.loads((root/name).read_text(encoding='utf8'))
sources={s['id']:s for s in read('sources.json')['sources']}
status=read('download-status.json')
boards='Dhaka Rajshahi Cumilla Jashore Chattogram Sylhet Barishal Dinajpur Mymensingh'.split()
rows=[]
def add(key,owner,year,page,kind='Board',paper='',part=''):
    s=sources[key]
    assert 1<=page<=s['pages']
    rows.append(dict(level=s['level'],subject=s['subject'],language=s['language'],owner=owner,year=year,kind=kind,paper=paper,part=part,page=page,source=key))
# One-based PDF page references, including combined 2023/24 volumes.
offsets={
'physics':[[1,9,17,25,33,41,48,56,63],[1,8,16,23,31,39,47,55,63],[1,8,14,20,24,31,37,43,48]],
'chemistry':[[1,8,15,22,29,36,43,50,57],[1,9,17,25,34,42,50,58,67],[1,8,15,21,27,34,41,48,55]],
'general_math':[[87,97,106,116,125,134,143,153,162],[1,11,20,30,40,50,58,67,78],[1,9,17,24,32,48,40,56,64]],
'higher_math':[[60,65,71,77,83,90,97,103,110],[1,8,14,21,27,34,40,46,52],[1,9,16,23,30,38,44,54,60]]}
for sub,years in offsets.items():
    for year,pages in enumerate(years,2023):
        bundle='2023-2024' if sub.endswith('math') and year<2025 else year
        for board,page in zip(boards,pages,strict=True):
            add(f'ssc-{sub}-{bundle}',board,year,page)
newton='hsc-higher-math-newton'
colleges=[
'Khulna Govt Women’s College|Cumilla Education Board Govt Model College|BAF Shaheen College Chattogram|Amrita Lal Dey College|Patuakhali Govt Women’s College|Engineering University School and College Dhaka|Hamdard Public College|Gurudayal Govt College|Daud Public School and College Jashore|Cantonment College Cumilla|Cumilla Education Board Govt Model College|BAF Shaheen College Chattogram|Amrita Lal Dey College',
'Govt Tolaram College|Chandpur Govt Women’s College|Amrita Lal Dey College|Satkhira Govt Women’s College|Noakhali Govt College|Feni Govt College|Cox’s Bazar Govt College|Sylhet Govt Women’s College|Govt Barishal College|Govt Begum Rokeya College Rangpur|Gaibandha Govt College|Police Lines School and College Rangpur']
for paper,base in [(1,0),(2,60)]:
    for i,board in enumerate('Dhaka Rajshahi Jashore Cumilla Chattogram Sylhet Barishal Dinajpur Mymensingh'.split()):
        for year,offset in [(2022,0),(2021,9)]:
            for part,start in [('CQ',4),('MCQ',22)]:
                add(newton,board,year,base+start+offset+i,paper=paper,part=part)
    for i,name in enumerate(colleges[paper-1].split('|')):
        add(newton,name,'',base+40+i,'Institute',paper,'CQ' if i<(5 if paper==1 else 3) else 'MCQ')
for key,s in sources.items():
    if s['format']!='pdf':
        rows.append(dict(level=s['level'],subject=s['subject'],language=s['language'],owner=s['publisher'],year=', '.join(map(str,s['years'])),kind='Collection',paper=' & '.join(map(str,s['papers'])),part='',page=None,source=key))
    entry=status.get(key,{})
    if entry.get('status')=='downloaded':
        file=root/entry['path']
        if file.is_file():
            data=file.read_bytes()
            assert hashlib.sha256(data).hexdigest()==entry['sha256']
            assert data.startswith(b'%PDF') and data.rstrip().endswith(b'%%EOF')
            s['local']=entry['path']
assert len({(r['source'],r['page']) for r in rows})==len(rows)
rows=[r for r in rows if r['page'] and sources[r['source']].get('local')]
sources={k:{'local':s['local'],'publisher':s['publisher']} for k,s in sources.items() if s.get('local')}
template=(root/'template.html').read_text(encoding='utf8')
(root/'index.html').write_text(template.replace('/*DATA*/',json.dumps([sources,rows],ensure_ascii=False).replace('</','<\\/')),encoding='utf8')
print(len(rows),'entries',sum('local' in sources[r['source']] for r in rows),'offline')
