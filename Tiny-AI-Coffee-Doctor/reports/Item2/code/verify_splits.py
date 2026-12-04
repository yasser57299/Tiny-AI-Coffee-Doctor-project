"""Verify and reconstruct the historical effective split from saved manifests; never re-split."""
from pathlib import Path
import pandas as pd
import json
base=Path(__file__).resolve().parents[1]/'evidence'
a=pd.read_csv(base/'provisional_unique_split_manifest.csv')
b=pd.read_csv(base/'shared_clean_train_validation_manifest.csv')
assert set(b.split)=={'train','validation'}
assert set(b.relative_path)<=set(a.relative_path)
c=pd.concat([b,a[a.split=='test']],ignore_index=True)
assert c.split.value_counts().to_dict()=={'train':2607,'test':558,'validation':529}
assert not c.relative_path.duplicated().any()
for k in ['file_sha256','pixel_sha256','group_id']:
    assert not (c.groupby(k).split.nunique()>1).any(),k
print(pd.crosstab(c.label,c.split))
print('Manifest-level checks passed. Original-photo independence is not established.')
