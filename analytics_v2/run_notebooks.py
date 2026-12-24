from pathlib import Path
import nbformat
from nbclient import NotebookClient
root=Path(__file__).resolve().parents[1]
for p in sorted((root/'notebooks/v2').glob('*.ipynb')):
    nb=nbformat.read(p,4)
    NotebookClient(nb,timeout=180,kernel_name='ai-marketing-sales',resources={'metadata':{'path':str(root)}}).execute()
    nbformat.write(nb,p)
    print('PASS:',p.name,flush=True)
