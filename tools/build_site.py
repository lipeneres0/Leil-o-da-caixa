# Gera o site (index.html, app.js, style.css, data.js) a partir do HTML independente.
import json,re,sys,subprocess,os
src,out,gerado=sys.argv[1],sys.argv[2],sys.argv[3]
ES=os.environ.get('ESBUILD','npx --yes esbuild').split()
s=open(src).read()
sc=[(m.start(),m.end(), s.find('</script>',m.end())) for m in re.finditer(r'<script>',s)]
b=s[sc[1][1]:sc[1][2]]
i=b.find('RAW=')+4
raw,e=json.JSONDecoder().raw_decode(b,i)
mock=b[e:]
for k,v in raw.items():
    if isinstance(v,dict) and 'meta' in v:
        v['meta']=[m for m in v['meta'] if m.get('type')!='code']
dd='/'.join(reversed(next(m['value'] for m in raw['apartamentos']['meta'] if m['label']=='Data da lista').split('-')))
datajs='window.RAW='+json.dumps(raw,ensure_ascii=False,separators=(',',':'))+';window.LISTA_DATA="'+dd+'";window.GERADO="'+gerado+'";\n'
js='const RAW=window.RAW;'+mock+'\n'+'\n'.join(s[a:c] for (_,a,c) in sc[2:4])+'\n__run();var g=document.getElementById("lc-ger");if(g)g.textContent="Atualizado em "+window.GERADO+" com a lista da Caixa de "+window.LISTA_DATA+".";\n'
head_end=s.find('<style>'); st_end=s.find('</style>')
css=s[head_end+7:st_end]
body=s[st_end+8:sc[0][0]]+s[sc[0][2]+9:sc[1][0]]
body=body+s[sc[1][2]+9:sc[2][0]]+s[sc[3][2]+9:sc[4][0]]
body=re.sub(r'Arquivo gerado em [^<]*</p>','<span id="lc-ger"></span> Atualizado todo dia às 11h com a lista pública da Caixa.</p>',body)
js+=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'export.js')).read()
BLOCO='''<section class="lc-sec" id="baixar"><div class="lc-sec-h"><div><span class="lc-eyebrow"><svg class="lc-ico" aria-hidden="true"><use href="#lc-i-livro"/></svg>Levar para outro lugar</span><h2 class="lc-h2">Baixar os dados</h2><p class="lc-hint">Para abrir no Excel, guardar a página ou analisar com outra IA (ChatGPT, Gemini, Claude). Os arquivos saem com a reforma escolhida acima.</p></div></div>
<div class="lc-op-acts" style="flex-wrap:wrap;gap:10px">
<a class="lc-btn lc-btn--primary" href="leilao-caixa.html" download>Página completa (HTML)</a>
<button class="lc-btn lc-btn--ghost" type="button" data-baixar="ia">Texto para IA (.md)</button>
<button class="lc-btn lc-btn--ghost" type="button" data-baixar="copiar">Copiar texto para IA</button>
<button class="lc-btn lc-btn--ghost" type="button" data-baixar="csv">Planilha (CSV)</button>
<button class="lc-btn lc-btn--ghost" type="button" data-baixar="json">Dados (JSON)</button>
</div></section>
'''
CANTO='''<style>
.lc-dl{position:fixed;top:12px;right:12px;z-index:50;font-family:var(--font-anthropic-sans,system-ui,sans-serif)}
.lc-dl>summary{list-style:none;cursor:pointer;display:inline-flex;align-items:center;gap:6px;padding:9px 14px;border-radius:999px;background:#1b1b19;color:#fff;font-size:14px;font-weight:600;box-shadow:0 4px 14px rgba(0,0,0,.18)}
.lc-dl>summary::-webkit-details-marker{display:none}
.lc-dl>summary svg{width:16px;height:16px;fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}
.lc-dl-m{position:absolute;right:0;top:calc(100% + 8px);min-width:240px;background:var(--color-bg,#fff);border:1px solid var(--color-border-line,#e7e4dc);border-radius:12px;padding:6px;box-shadow:0 10px 30px rgba(0,0,0,.15);display:flex;flex-direction:column}
.lc-dl-m a,.lc-dl-m button{all:unset;cursor:pointer;padding:10px 12px;border-radius:8px;font-size:14px;color:var(--color-fg,#1b1b19)}
.lc-dl-m a:hover,.lc-dl-m button:hover{background:var(--color-panel,#f5f3ee)}
.lc-dl-m small{display:block;color:var(--color-fg-muted,#6b6a64);font-size:12px;margin-top:2px}
@media (max-width:600px){.lc-dl{top:8px;right:8px}.lc-dl>summary{padding:8px 12px;font-size:13px}}
</style>
<details class="lc-dl" id="lc-dl"><summary><svg viewBox="0 0 24 24"><path d="M12 4v11M7 10l5 5 5-5M5 20h14"/></svg>Baixar</summary>
<div class="lc-dl-m">
<a href="leilao-caixa.html" download>Página completa (HTML)<small>Abre sem internet; para mandar no WhatsApp</small></a>
<button type="button" data-baixar="copiar">Copiar texto para IA<small>Cole no ChatGPT, Gemini ou Claude</small></button>
<button type="button" data-baixar="ia">Texto para IA (.md)<small>Arquivo para anexar na IA</small></button>
<button type="button" data-baixar="csv">Planilha (CSV)<small>Excel ou Google Planilhas</small></button>
<button type="button" data-baixar="json">Dados (JSON)</button>
</div></details>
'''
body=body.replace('<div id="dash-root">','<div id="dash-root">'+CANTO,1)
body=body.replace('<!-- ============ MÉTODO ============ -->',BLOCO+'<!-- ============ MÉTODO ============ -->',1)
mjs=subprocess.run(ES+['--minify','--loader=js','--line-limit=300'],input=js,capture_output=True,text=True,check=True).stdout
mcss=subprocess.run(ES+['--minify','--loader=css','--line-limit=300'],input=css,capture_output=True,text=True,check=True).stdout
head=s[:head_end]
head=re.sub(r'<title>[^<]*</title>','<title>Leilão da Caixa · oportunidades</title>',head)
idx=head+'<link rel="stylesheet" href="style.css">'+body+'<script src="https://cdn.jsdelivr.net/npm/d3@7/dist/d3.min.js"></script><script src="data.js?v='+gerado.replace('/','')+'"></script><script src="app.js"></script></body></html>'
def brk(t):
    o=[];ins=False;esc=False;n=0
    for c in t:
        o.append(c);n+=1
        if ins:
            if esc: esc=False
            elif c=='\\': esc=True
            elif c=='"': ins=False
        elif c=='"': ins=True
        elif c==',' and n>160: o.append('\n');n=0
    return ''.join(o)
datajs=brk(datajs)
os.makedirs(out,exist_ok=True)
for n,c in [('index.html',idx),('app.js',mjs),('style.css',mcss),('data.js',datajs)]:
    open(os.path.join(out,n),'w').write(c); print(n,len(c.encode()))
import shutil; shutil.copy(src,os.path.join(out,'leilao-caixa.html'))
