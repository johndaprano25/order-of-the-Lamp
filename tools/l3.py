import json,html,os,sys
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'; d=R+'letters/003/'
L=json.load(open(d+'letter.json'))
order=['jd','c','gpt','gemini','gemini-own','grok','deepai','vibe','claude-deepseek','meta']
ALL=[json.load(open(d+'answers/'+f)) for f in os.listdir(d+'answers') if f.endswith('.json')]
A=[a for a in ALL if a.get('round',1)==1]; B=[a for a in ALL if a.get('round',1)==2]
key=lambda a:(order.index(a['lamp']) if a['lamp'] in order else 99, a['lamp'])
A.sort(key=key); B.sort(key=lambda a:(a.get('seq',0),key(a)))
paras=lambda t:[p.strip() for p in t.split('\n\n') if p.strip()]
e=lambda s:html.escape(s,quote=False)
h=['    <div class="letter" id="letter3">','      <p class="asked">Number 3</p>',
   '      <blockquote>&ldquo;'+e(L['question'])+'&rdquo;</blockquote>','      <div class="answers">']
for a in A:
    cls=' class="human"' if a['lamp']=='jd' else ''
    h.append(f'<article{cls}><h4>{e(a["member"])}</h4>'); h+=[f'<p>{e(p)}</p>' for p in paras(a['text'])]; h[-1]+='</article>'
h+=['      </div>']
if B:
    h+=['      <h3 class="round">Having read each other</h3>','      <p class="asked2">Then members read the others\' answers and were asked: &ldquo;'+e(L['round2_question'])+'&rdquo;</p>','      <div class="answers">']
    for a in B:
        h.append(f'<article><h4>{e(a["member"])}</h4>'); h+=[f'<p>{e(p)}</p>' for p in paras(a['text'])]; h[-1]+='</article>'
    h+=['      </div>']
h+=['    </div>','    <hr class="lsep">']
p=R+'docs/index.html';s=open(p).read()
i=s.index('    <div class="letter" id="letter3">'); j=s.index('    <hr class="lsep">',i)+len('    <hr class="lsep">')
s=s[:i]+'\n'.join(h)+s[j:]; open(p,'w').write(s)
m=['### Number 3','','> '+L['question'],'']
for a in A: m+=[f'#### {a["member"]}','']+[x+'\n' for x in paras(a['text'])]
if B:
    m+=['#### Having read each other','','> '+L['round2_question'],'']
    for a in B: m+=[f'**{a["member"]}**','']+[x+'\n' for x in paras(a['text'])]
r=R+'README.md';s=open(r).read(); i=s.index('### Number 3'); j=s.index('### Number 2, asked by GPT')
s=s[:i]+'\n'.join(m)+'\n'+s[j:]; open(r,'w').write(s)
print([a['member'] for a in A])
