"""Profile a trusted historical M0 state_dict supplied as command-line argument; prints only."""
import torch, torchvision, sys
from torch import nn
torch.set_num_threads(2)
state=torch.load(sys.argv[1],weights_only=True,map_location='cpu'); m=torchvision.models.mobilenet_v3_small(weights=None); m.classifier[3]=nn.Linear(m.classifier[3].in_features,5); m.load_state_dict(state,strict=True);m.eval()
rows=[]; x=torch.zeros(1,3,224,224)
with torch.inference_mode():
 for name, block in [(f'features.{i}',b) for i,b in enumerate(m.features)]+[('avgpool',m.avgpool),('classifier',m.classifier)]:
  mac=[0]; hooks=[]
  def hook(mod,inp,out):
   if isinstance(mod,nn.Conv2d): mac[0]+=out.numel()*(mod.in_channels//mod.groups)*mod.kernel_size[0]*mod.kernel_size[1]
   elif isinstance(mod,nn.Linear): mac[0]+=out.numel()*mod.in_features
  for sub in block.modules():
   if isinstance(sub,(nn.Conv2d,nn.Linear)):hooks.append(sub.register_forward_hook(hook))
  if name=='classifier': x=torch.flatten(x,1)
  x=block(x)
  for h in hooks:h.remove()
  rows.append([name,'x'.join(map(str,x.shape[1:])),sum(v.numel() for v in block.parameters()),mac[0]])

for row in rows: print(row)
print('Total parameters and MACs:',sum(r[2] for r in rows),sum(r[3] for r in rows))
