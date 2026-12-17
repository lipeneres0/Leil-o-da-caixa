# Gera o HTML independente e o site a partir de um apartamentos.json novo.
# Uso: python3 tools/gerar.py apartamentos.json DD/MM/AAAA(gerado) saida_html_dir
import json,re,sys,subprocess,os
aj,gerado,outdir=sys.argv[1],sys.argv[2],sys.argv[3]
base=os.path.dirname(os.path.abspath(__file__)); root=os.path.dirname(base)
s=open(os.path.join(base,'modelo.html')).read()
i=s.find('RAW=')+4
raw,end=json.JSONDecoder().raw_decode(s,i)
raw['apartamentos']=json.load(open(aj))
dl=next(m['value'] for m in raw['apartamentos']['meta'] if m['label']=='Data da lista')
dd='/'.join(reversed(dl.split('-')))
s=s[:i]+json.dumps(raw,ensure_ascii=False)+s[end:]
s=re.sub(r'oportunidades \(\d\d/\d\d/\d{4}\)','oportunidades ('+dd+')',s)
s=re.sub(r'Arquivo gerado em [\d/]+ com a lista da Caixa de [\d/]+','Arquivo gerado em '+gerado+' com a lista da Caixa de '+dd,s)
open(os.path.join(base,'modelo.html'),'w').write(s)
os.makedirs(outdir,exist_ok=True)
html=os.path.join(outdir,'Leilao_Caixa_Oportunidades_'+dd.replace('/','-')+'.html')
open(html,'w').write(s)
subprocess.run([sys.executable,os.path.join(base,'build_site.py'),html,os.path.join(root,'site'),gerado],check=True)
print(html)
