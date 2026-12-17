from pathlib import Path
import csv, sys, statistics
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor,white
root=Path(sys.argv[1])
fig=root/'figures';fig.mkdir(exist_ok=True)
def rows(name):
 with (root/name).open(newline='',encoding='utf8') as f:return list(csv.DictReader(f))
results=rows('ITEM3_RESULTS.csv'); ablation=rows('ITEM3_ABLATION.csv'); bench=rows('ITEM3_BENCHMARK.csv')
models=['M0','M1','M2','E4'];sites=['BRACOL','PeruPhyto']
colors=[HexColor(x) for x in ['#315874','#967032','#297766','#79588A']]
ink=HexColor('#18323D')
def start(name,title,sub,w=620,h=370):
 c=Canvas(str(fig/(name+'.pdf')),pagesize=(w,h));c.setTitle(title);c.setFillColor(ink);c.setFont('Helvetica-Bold',17);c.drawString(24,h-28,title);c.setFont('Helvetica',9);c.drawString(24,h-45,sub);return c
def label(c,x,y,t,size=10):
 c.setFillColor(ink);c.setFont('Helvetica',size);c.drawString(x,y,str(t))
def axes(c,l,b,w,h,ymax,ticks):
 for t in ticks:
  y=b+h*t/ymax;c.setStrokeColor(HexColor('#dae3e8'));c.line(l,y,l+w,y);label(c,l-27,y-3,t,8)
 c.setStrokeColor(ink);c.line(l,b,l+w,b);c.line(l,b,l,b+h)
def err(c,x,b,v,sd,scale):
 c.setStrokeColor(ink);y=b+v*scale;r=sd*scale;c.line(x,y-r,x,y+r)
 for z in [y-r,y+r]:c.line(x-4,z,x+4,z)
def point(m,co):
 return next(x for x in results if x['model']==m and x['cohort']==co)
c=start('accuracy_latency','Accuracy and CPU inference latency','Markers show seed means. Vertical bars show sample SD. Horizontal bars show Q1 to Q3.')
for j,co in enumerate(sites):
 l=55+j*300;b=75;w=225;h=205
 axes(c,l,b,w,h,100,[0,20,40,60,80,100]);label(c,l,b+h+12,co);label(c,l,b-38,'CPU latency (ms)')
 for t in [1.5,1.75,2,2.25,2.5]:
  xx=l+(t-1.5)*w;label(c,xx-5,b-13,t,8)
 for i,m in enumerate(models):
  x=point(m,co);v=float(x['accuracy_mean_pct']);xx=l+(float(x['median_ms'])-1.5)*w;yy=b+h*v/100
  c.setStrokeColor(colors[i]); c.line(l+(float(x['q1_ms'])-1.5)*w,yy,l+(float(x['q3_ms'])-1.5)*w,yy)
  err(c,xx,b,v,float(x['accuracy_sd_pp']),h/100);c.setFillColor(colors[i]);c.circle(xx,yy,4,fill=1,stroke=0)
 for i,m in enumerate(models):
  c.setFillColor(colors[i]);c.circle(l+47*i,b-57,3,fill=1,stroke=0);label(c,l+47*i+6,b-60,m)
label(c,24,304,'Accuracy (%)');c.save()
c=start('ablation','Ablation across matched seeds','M0 baseline, E4 channel attention, M1 channel and spatial attention.')
for j,co in enumerate(sites):
 l=54+300*j;b=65;w=225;h=210;axes(c,l,b,w,h,100,[0,20,40,60,80,100]);label(c,l,b+h+14,co);label(c,l,b-34,'Ordered configurations, paired by seed')
 for i,row in enumerate(x for x in ablation if x['cohort']==co):
  pts=[(l+24+a*85,b+h*float(row[m])/100) for a,m in enumerate(['M0','E4','M1'])]
  c.setStrokeColor(colors[i]);c.setFillColor(colors[i])
  for a,z in zip(pts,pts[1:]):c.line(*a,*z)
  for xx,yy in pts:c.circle(xx,yy,4,fill=1,stroke=0)
 for a,k in enumerate(['M0','E4','M1']):label(c,l+18+a*85,b-13,k)
 for i,seed in enumerate([1407,1408,1409]):
  c.setFillColor(colors[i]);c.circle(l+65*i,b-50,3,fill=1,stroke=0);label(c,l+65*i+7,b-53,seed,8)
label(c,24,310,'Macro-F1 (%)');c.save()
c=start('macro_f1','Development Macro-F1','Bars show the mean over seeds 1407, 1408 and 1409. Error bars show sample SD.')
for j,co in enumerate(sites):
 l=55+j*300;b=66;w=224;h=209
 axes(c,l,b,w,h,100,[0,20,40,60,80,100]);label(c,l,b+h+13,co)
 for i,m in enumerate(models):
  x=point(m,co);v=float(x['macro_f1_mean_pct']);xx=l+29+i*55
  c.setFillColor(colors[i]);c.rect(xx-16,b,32,h*v/100,stroke=0,fill=1);err(c,xx,b,v,float(x['macro_f1_sd_pp']),h/100);label(c,xx-8,b-16,m)
label(c,24,305,'Macro-F1 (%)');c.save()
c=start('size','ONNX model size','Exact bytes of the seed-1407 deployment comparison graphs, converted to decimal MB.')
l=65;b=65;h=212;axes(c,l,b,500,h,7,[0,1,2,3,4,5,6,7]);label(c,24,307,'Size (MB)')
for i,x in enumerate(bench):
 v=float(x['size_MB']);xx=110+i*120;c.setFillColor(colors[i]);c.rect(xx-25,b,50,h*v/7,stroke=0,fill=1);label(c,xx-11,b-16,x['model']);label(c,xx-12,b+h*v/7+7,f'{v:.2f}')
c.save()
curves=rows('data/training_curves.csv')
c=start('training','Checkpoint selection by epoch','BRACOL validation macro-F1. Separate traces for the three training seeds.',620,555)
for j,m in enumerate(['M0','M1','E4']):
 l=63;b=356-145*j;w=500;h=107
 axes(c,l,b,w,h,100,[0,25,50,75,100]);label(c,l+4,b+h+2,m)
 for i,seed in enumerate(['1407','1408','1409']):
  q=sorted([x for x in curves if x['model']==m and x['seed']==seed],key=lambda x:int(x['epoch']))
  assert q,m
  pts=[(l+(int(x['epoch'])-1)*w/9,b+h*float(x['selection_macro_f1'])) for x in q]
  c.setStrokeColor(colors[i]);c.setFillColor(colors[i])
  for a,z in zip(pts,pts[1:]):c.line(*a,*z)
  for xx,yy in pts:c.circle(xx,yy,2,fill=1,stroke=0)
 for i in range(10):label(c,l+w*i/9,b-12,i+1,8)
label(c,27,484,'Validation Macro-F1 (%)')
label(c,60,35,'Epoch')
for i,seed in enumerate(['1407','1408','1409']):
 c.setFillColor(colors[i]);c.circle(295+90*i,39,3,fill=1,stroke=0);label(c,302+90*i,35,seed)
c.save()
conf=rows('data/confusion_counts.csv')
for co in sites:
 c=start('confusion_'+co.lower(),co+' development confusion matrices','Seed 1407. Rows show actual labels. Columns show predictions. Cells show counts.',620,555)
 labs=['H','M','R','C','P'];spec=['Healthy','Miner','Rust','Cercospora','Phoma']
 for n,m in enumerate(models):
  l=80+(n%2)*290;b=300-(n//2)*205
  label(c,l,b+171,m,12)
  q=[x for x in conf if x['seed']=='1407' and x['cohort']==co and x['model']==m]
  mx=max(int(x['count']) for x in q)
  for x in q:
   i=spec.index(x['actual']);j=spec.index(x['prediction']);v=int(x['count']);xx=l+28*j;yy=b+28*(4-i)
   c.setFillColor(HexColor('#26776c') if v>=mx*.55 else HexColor('#d0e6e1') if v else HexColor('#f1f4f5'))
   c.rect(xx,yy,27,27,fill=1,stroke=0)
   c.setFillColor(white if v>=mx*.55 else ink);c.setFont('Helvetica',9);c.drawCentredString(xx+13,yy+10,str(v))
  for i,k in enumerate(labs):label(c,l-15,b+(4-i)*28+10,k,9);label(c,l+i*28+10,b-14,k,9)
  label(c,l+41,b-27,'Predicted',8)
 label(c,24,49,'Actual labels: H Healthy, M Miner, R Rust, C Cercospora, P Phoma.')
 c.save()
c=start('architecture','Model architecture comparison','Common backbone and five output logits. Only the classifier precision changes in M2.',620,300)
for i,x in enumerate(rows('data/architecture.csv')):
 y=219-i*48;label(c,23,y+9,x['model'],12)
 for j,box in enumerate(['MobileNetV3-Small',('Channel + spatial' if x['spatial']=='1' else 'Channel only' if x['channel']=='1' else 'Baseline path'),('Two linear layers: INT8 QDQ' if x['model']=='M2' else 'Two linear layers: FP32'),'5 logits']):
  l=[66,206,350,551][j];w=[125,129,186,51][j]
  c.setFillColor(colors[i]);c.roundRect(l,y,w,27,5,fill=1,stroke=0);c.setFillColor(white);c.setFont('Helvetica',9);c.drawCentredString(l+w/2,y+10,box)
  if j<3:c.setStrokeColor(ink);c.line(l+w,y+13,l+w+15,y+13)
c.save()
