# Post-production plan generator (decision 763). Usage: python3 -I tools/pp/plan.py <out.json>. Writes nothing to Notion.
import sys,json,datetime as dt;sys.path.insert(0,'/home/user/business-os/tools');import bos
D=dt.date;dd=dt.timedelta
TODAY=D(2026,12,8);END=TODAY+dd(60);WRAP=D(2026,12,24);WRAP_REL=D(2027,1,5)
PP={'Ajab':'41019a30-1a7f-81cb-bc6e-cbdc1cdabad4','Francis':'41019a30-1a7f-814a-99d1-f72745a9391f','Sarika':'3ee19a30-1a7f-818a-989a-f9ecb090d680',
 'Ranjita':'3f119a30-1a7f-81e5-a8c8-d907e62035d2','Vinayak':'41019a30-1a7f-81b6-ae20-cb145e674e44','Chaandini':'3f119a30-1a7f-81d0-bba2-cc99680ce306'}
LEAVE={'Ranjita':(D(2026,12,23),D(2027,1,1),'Chaandini'),'Francis':(D(2026,12,28),D(2027,1,4),'Vinayak')}
CLIENT={'un#','B2S','HBD','PF'}
SHOW={'FT':'Founder Thesis','SL':'Spotlight','un#':'un#','B2S':'Built to Share','HBD':'Human by Design','PF':'Pathfinders'}
# team call 8 Dec: (key, title, type, offset, owner, what)
STEPS=[
 ("rough","Rough cut up on Frame","Rough cut",-10,"Ajab","Multicam rough cut uploaded to Frame."),
 ("review","Sarika's feedback on the rough cut","QC",-7,"Sarika","Sarika watches the rough cut and leaves edit notes on Frame (backup reviewer if she can't)."),
 ("guide","Editing guide: explainers, intro script, motion, thumbnail and VO notes","Ideation",-7,"Ranjita","Editing guide ready for the editors."),
 ("copy","Copy finalised (Akshay signs off)","Copy",-7,"Ranjita","Titles, description and post copy final; Akshay gives the yes."),
 ("vo","Intro VO recorded","Intro",-6,"Ranjita","Get the host's intro voiceover recorded and shared with the intro editor."),
 ("final","Main edit","Main Epi",-5,"Ajab","Main episode edit done from Sarika's notes and the editing guide."),
 ("thumbs","Thumbnails","Thumbnail",-4,"Vinayak","Main episode thumbnails."),
 ("shortscript","Shorts script","Short",-4,"Ranjita","Shorts picks and script for the editors."),
 ("intro","Intro","Intro",-3,"Francis","Intro cut from the script and VO."),
 ("package","Final package: episode, intro, thumbnails","Video",-2,"Ranjita","Everything assembled and checked for release."),
 ("shorts","Shorts","Short",0,"Vinayak","Shorts for release day."),
]
def workday(d):
    while d.weekday()>=5: d-=dd(1)
    return d
def owner_on(name,d):
    l=LEAVE.get(name)
    return l[2] if l and l[0]<=d<=l[1] else name
rows=[];cur=None;eps=[]
while True:
    b={'filter':{'and':[{'property':'Planned release','date':{'on_or_after':str(TODAY)}},{'property':'Planned release','date':{'on_or_before':str(END+dd(12))}}]},'page_size':100}
    if cur:b['start_cursor']=cur
    r=bos.notion('POST','/data_sources/5d250752-6db8-4ab6-8467-c68f5838278a/query',b);eps+=r['results']
    if not r.get('has_more'):break
    cur=r['next_cursor']
OPEN_PAST={('review','Rohit Manglik'),('review','Hari Kiran')}  # call 8 Dec: feedback still owed
for p in eps:
    pr=p['properties'];st=(pr['Status']['select'] or {}).get('name')
    if st in('Published','Not releasing','Archived','Hold'):continue
    code=pr['Show code']['formula'].get('string');title=bos.plain(pr['Episode']['title'])
    if not code or not title: continue
    R=D.fromisoformat(pr['Planned release']['date']['start'][:10]);client=code in CLIENT;guest=title.split(' - ')[0]
    for k,t,typ,off,own,what in STEPS:
        if k=='vo' and code=='un#':continue
        o=off
        if k=='shorts' and client:o=-2
        wrap=R<=WRAP_REL and k!='shorts'
        shift=max(0,((R-dd(2))-WRAP).days) if wrap else 0
        d=workday(R+dd(o-shift))
        if wrap: d=min(d,WRAP)
        if d<TODAY:
            if any(k==a and n in guest for a,n in OPEN_PAST): d=TODAY
            else: continue
        if d>END:continue
        who=own
        if code=='B2S' and own=='Ranjita' and k in('guide','shortscript'): who='Chaandini'
        if who=='Ranjita' and wrap and LEAVE['Ranjita'][0]<=d: d=D(2026,12,22)
        who=owner_on(who,d)
        tt=('Shorts and clips' if (k=='shorts' and client) else t)
        rows.append(dict(ep=p['id'],k=k,title=f"{tt}: {guest} ({SHOW.get(code,code)})",typ=typ,due=str(d),release=str(R),owner=who,
            desc=f"{what} Release {R.strftime('%a %d %b')}. Timeline agreed on the team call, 8 Dec."))
# dependency-aware levelling (8 Dec): walk each episode from the last step back, never later than the base date,
# before every successor (a full day after for review and main edit), and within daily caps; extra work moves earlier.
SUCC={'rough':['review'],'review':['final'],'guide':['final','intro'],'copy':['package'],'vo':['intro'],
      'final':['package'],'thumbs':['package'],'intro':['package'],'shortscript':['shorts'],'package':[],'shorts':[]}
GAP={('rough','review'):1,('review','final'):1}
def cap(owner,k):
    if owner=='Ajab': return {'final':1,'rough':2}.get(k,2)
    if owner in('Francis','Vinayak') and k=='intro': return 1
    if owner=='Sarika': return 2
    if owner in('Ranjita','Chaandini'): return 4
    return 3
def group(owner,k): return k if owner=='Ajab' or k=='intro' else '*'
load={}
ORDER=['shorts','package','intro','thumbs','shortscript','final','vo','copy','guide','review','rough']
byep={}
for r in rows: byep.setdefault(r['ep'],{})[r['k']]=r
for ep,steps in sorted(byep.items(),key=lambda x:min(v['release'] for v in x[1].values())):
    for k in ORDER:
        r=steps.get(k)
        if not r: continue
        d=D.fromisoformat(r['due'])
        for s2 in SUCC[k]:
            if s2 in steps: d=min(d,D.fromisoformat(steps[s2]['due'])-dd(GAP.get((k,s2),0)))
        d=workday(d) if d>=TODAY else TODAY
        while d>TODAY and load.get((r['owner'],group(r['owner'],k),d),0)>=cap(r['owner'],k): d=workday(d-dd(1))
        if d<TODAY: d=TODAY
        load[(r['owner'],group(r['owner'],k),d)]=load.get((r['owner'],group(r['owner'],k),d),0)+1
        r['due']=str(d)
rows.sort(key=lambda r:(r['due'],r['release']))
json.dump(rows,open(sys.argv[1],'w'))
import collections
print(len(rows));print(collections.Counter(r['owner'] for r in rows))
c=collections.Counter((r['due'],r['owner']) for r in rows)
print(sorted([(k,v) for k,v in c.items() if v>=3]))
