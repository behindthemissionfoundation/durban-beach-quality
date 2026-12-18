import sys,math,datetime as dt
sys.argv=[sys.argv[0]]
exec(open('/tmp/claude-0/s/210120478497/scratchpad/spill_explore.py').read().split("def recent")[0])
from swimrisk import model
from swimrisk.evaluation import bench as B
import bisect
pub={z:sorted(v) for z,v in ev.items()}
def count(beach,issue,a,b):  # reports published in [issue-b, issue-a)
    n=0
    for z in beach_zones[beach]:
        L=pub.get(z,[]); n+=bisect.bisect_left(L,issue-dt.timedelta(days=a))-bisect.bisect_left(L,issue-dt.timedelta(days=b))
    return n
k=B.Knowledge(days, B.statuses_from(copies))
last=dt.date(2026,12,16); folds=B.folds(last, s.evaluation.development_start); days=[d for d in days if d.day<=last]
warn=s.decision.warn_above
def score(fs,L=0):
    f=[x for x in fs if x.lead==L]; n=len(f); miss=sum(1 for x in f if x.unsafe and x.chance<warn); fa=sum(1 for x in f if not x.unsafe and x.chance>=warn)
    return f'pen={(5*miss+fa)/n:.3f} miss={miss} fa={fa} brier={sum((x.chance-x.unsafe)**2 for x in f)/n:.4f}'
def mk(windows):
    def f(beach,issue,target,kk):
        return [*model.features(beach,issue,target,kk), *[math.log1p(count(beach,issue,a,b)) for a,b in windows]]
    return f
leads=[int(x) for x in (sys.argv[1:] or ['0'])]
print('v1', score(model.walk_forward(days,k,folds,[0],warn)))
for first in (dt.date(2009,1,1), dt.date(2016,1,1)):
    model.FIRST_TRAINING_DAY=first
    for w in ([(0,7)],[(0,14)],[(0,7),(7,30)],[(0,3),(3,14)]):
        f=mk(w); v=model.Variant('s','s',f,f)
        print('train from',first.year,'windows',w, score(model.walk_forward(days,k,folds,[0],warn,v)))
model.FIRST_TRAINING_DAY=dt.date(2009,1,1)
def novelty(beach,issue,target,kk):
    recent=count(beach,issue,0,7); usual=count(beach,issue,7,372)*7/365
    return [*model.features(beach,issue,target,kk), math.log1p(recent)-math.log1p(usual)]
v=model.Variant('n','n',novelty,novelty)
fs=model.walk_forward(days,k,folds,[0,1],warn,v)
print('novelty lead0',score(fs,0),'| lead1',score(fs,1))
print('v1 lead1',score(model.walk_forward(days,k,folds,[1],warn),1))
