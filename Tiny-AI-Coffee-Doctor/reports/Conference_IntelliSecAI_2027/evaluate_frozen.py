
"""Fail-closed runner for a future, supervisor-approved immutable classification split."""
from pathlib import Path, PurePosixPath
from collections import Counter
import argparse,csv,hashlib,io,json,zipfile
import numpy as np
import onnxruntime as ort
from PIL import Image,ImageOps
CLASSES=('Healthy','Miner','Rust','Cercospora','Phoma')
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def verify(path,want):
    if sha(path)!=want:raise ValueError(f'SHA-256 mismatch for {path.name}')
def normalize(raw):
    with Image.open(io.BytesIO(raw)) as im:
        pic=ImageOps.pad(ImageOps.exif_transpose(im).convert('RGB'),(224,224),Image.Resampling.BILINEAR,color=(124,116,104))
    a=np.asarray(pic,dtype=np.float32)/255.0
    a=(a-np.array([.485,.456,.406],dtype=np.float32))/np.array([.229,.224,.225],dtype=np.float32)
    return np.ascontiguousarray(a.transpose(2,0,1)[None])
def metrics(c):
    n=int(c.sum());tp=c.diagonal()
    support=c.sum(1);predicted=c.sum(0)
    precision=tp/np.maximum(predicted,1)
    recall=tp/np.maximum(support,1)
    f1=2*tp/np.maximum(support+predicted,1)
    return {'n':n,'accuracy':int(tp.sum())/n,'macro_f1_supported':float(f1[support>0].mean()),
            'confusion_matrix':c.tolist(),'per_class':[dict(label=l,support=int(support[i]),precision=float(precision[i]) if predicted[i] else None,
                      recall=float(recall[i]) if support[i] else None,f1=float(f1[i]) if support[i] else None) for i,l in enumerate(CLASSES)]}
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('approval',type=Path);ap.add_argument('approval_sha256');ap.add_argument('output',type=Path)
    a=ap.parse_args()
    verify(a.approval,a.approval_sha256)
    cfg=json.loads(a.approval.read_bytes())
    if cfg['scope']!='supervisor-approved-reserved-classification-only' or cfg['leakage_gate']!='approved-before-scoring' or not cfg['decision_reference']:
        raise ValueError('A dated supervisor decision and completed leakage review are required')
    manifest=Path(cfg['manifest']);archive=Path(cfg['archive']);seal=Path(cfg['protocol'])
    verify(manifest,cfg['manifest_sha256']);verify(archive,cfg['archive_sha256']);verify(seal,cfg['protocol_sha256'])
    verify(Path(__file__),cfg['evaluator_sha256'])
    with manifest.open(encoding='utf-8-sig',newline='') as f:rows=list(csv.DictReader(f))
    if not rows or len({r['member'] for r in rows})!=len(rows):raise ValueError('Manifest is empty or contains duplicate members')
    for row in rows:
        member=PurePosixPath(row['member'])
        if member.is_absolute() or '..' in member.parts or '\\' in row['member'] or row['label'] not in CLASSES:
            raise ValueError('Unsafe or unsupported manifest row')
    seeds=(1407,1408,1409)
    models=cfg['models']
    required={(m,s) for m in ['MobileNetV3-Small FP32','MobileNetV3-Small + CBAM FP32','MobileNetV3-Small + CBAM selective INT8 QDQ'] for s in seeds}
    found={(m['name'],int(m['seed'])) for m in models}
    if not required<=found or len(found)!=len(models):raise ValueError('Model matrix incomplete or duplicates present')
    sessions={}
    for m in models:
        key=(m['name'],int(m['seed']))
        model=Path(m['file']);verify(model,m['sha256'])
        opt=ort.SessionOptions();opt.intra_op_num_threads=opt.inter_op_num_threads=1
        opt.execution_mode=ort.ExecutionMode.ORT_SEQUENTIAL
        sess=ort.InferenceSession(str(model),opt,providers=['CPUExecutionProvider'])
        if tuple(json.loads(sess.get_modelmeta().custom_metadata_map['class_order']))!=CLASSES:
            raise ValueError('Class order mismatch')
        if sess.get_inputs()[0].name!='image' or sess.get_inputs()[0].shape!=[1,3,224,224] or sess.get_outputs()[0].shape!=[1,5]:
            raise ValueError('Unexpected input/output contract')
        sessions[key]=sess
    if cfg['majority_from_frozen_training_only'] not in CLASSES:raise ValueError('Majority class missing')
    majority=CLASSES.index(cfg['majority_from_frozen_training_only'])
    totals={k:np.zeros((5,5),dtype=int) for k in sessions}
    totals[('Training-only majority',0)]=np.zeros((5,5),dtype=int)
    # Verify admissibility and identity before the scored run.
    with zipfile.ZipFile(archive) as z:
        for r in rows:
            raw=z.read(r['member'])
            if hashlib.sha256(raw).hexdigest()!=r['sha256']:raise ValueError('Incorrect image content')
    a.output.mkdir(exist_ok=False,parents=True)
    with (a.output/'attempt.json').open('x',encoding='utf8') as f:json.dump({'approval_sha256':a.approval_sha256,'protocol_sha256':cfg['protocol_sha256'],'manifest_sha256':cfg['manifest_sha256']},f)
    with zipfile.ZipFile(archive) as z:
        for r in rows:
            tensor=normalize(z.read(r['member']))
            y=CLASSES.index(r['label'])
            for key,s in sessions.items():
                logits=s.run(['logits'],{'image':tensor})[0]
                if not np.isfinite(logits).all():raise ValueError('Nonfinite logits. Preserve the attempted run and seek guidance.')
                totals[key][y,int(logits.argmax())]+=1
            totals[('Training-only majority',0)][y,majority]+=1
    with (a.output/'aggregate_results.json').open('x',encoding='utf8') as f:
        json.dump([{'model':m,'seed':s,**metrics(cm)} for (m,s),cm in totals.items()],f,indent=2,allow_nan=False)
if __name__=='__main__':main()
