/* Botões "Baixar os dados": CSV, JSON e texto para IA, a partir da análise já calculada. */
(function(){
  const nomeCid=c=>c==="Jaboatao Dos Guararapes"?"Jaboatão dos Guararapes":c;
  const dataLista=()=>window.LISTA_DATA||"";
  const arq=(ext)=>"leilao-caixa-"+dataLista().split("/").reverse().join("-")+"."+ext;
  function baixar(nome,tipo,conteudo){const b=new Blob([conteudo],{type:tipo+";charset=utf-8"});const a=document.createElement("a");a.href=URL.createObjectURL(b);a.download=nome;document.body.append(a);a.click();setTimeout(()=>{URL.revokeObjectURL(a.href);a.remove()},500)}
  const linhas=()=>(dash.data("analise").data||[]);
  const cols=[["nota","Nota"],["cidade","Cidade"],["bairro","Bairro"],["endereco","Endereço"],["area","Área privativa (m²)"],["quartos","Quartos"],["vagas","Vagas"],["modalidade","Modalidade"],["aceita_financiamento","Aceita financiamento"],["preco","Preço Caixa (R$)"],["avaliacao","Avaliação Caixa (R$)"],["desconto","Desconto (%)"],["valor_mercado","Valor de mercado estimado (R$)"],["custo_total","Custo total (R$)"],["margem","Margem de revenda (%)"],["aluguel","Aluguel estimado (R$/mês)"],["aluguel_liquido","Aluguel líquido (R$/mês)"],["yield","Rende ao ano sobre o custo (%)"],["parcela_sac","1ª parcela SAC 20%/30a (R$)"],["proposta","Proposta sugerida (R$)"],["proposta_max","Proposta máxima (R$)"],["proposta_texto","Como negociar"],["novo","Novo nesta lista"],["imovel","Nº do imóvel"],["link","Link da Caixa"]];
  const pctKeys={margem:1,yield:1};
  const val=(r,k)=>{let v=r[k];if(v==null)return"";if(pctKeys[k])return(Math.round(v*1000)/10);if(k==="cidade")return nomeCid(v);if(typeof v==="boolean")return v?"Sim":"Não";return v};
  function csv(){const esc=s=>{s=String(s);return /[";\n]/.test(s)?'"'+s.replace(/"/g,'""')+'"':s};const num=s=>typeof s==="number"?String(s).replace(".",","):s;
    return "\ufeff"+[cols.map(c=>c[1]).join(";")].concat(linhas().map(r=>cols.map(c=>esc(num(val(r,c[0])))).join(";"))).join("\n")}
  function json(){return JSON.stringify({fonte:"Lista pública de imóveis da Caixa (PE), análise do painel Leilão da Caixa",lista_da_caixa:dataLista(),reforma_por_m2:dash.params().reforma,imoveis:linhas().map(r=>Object.fromEntries(cols.map(c=>[c[0],val(r,c[0])])))},null,2)}
  function texto(){const R=v=>v==null?"—":"R$ "+Math.round(v).toLocaleString("pt-BR");const P=v=>v==null?"—":(Math.round(v*1000)/10).toLocaleString("pt-BR")+"%";const L=linhas();
    let t="# Leilão da Caixa · apartamentos com 40% ou mais de desconto\n\n";
    t+="Lista da Caixa de "+dataLista()+". Cidades: Recife, Jaboatão dos Guararapes e Olinda (PE). "+L.length+" apartamentos.\n\n";
    t+="## Como os números foram calculados\n\n- Custo total = preço da Caixa + ITBI (Recife 3%, Jaboatão 2%, Olinda 2%) + cartório (2,5%, mínimo R$ 2.000) + reforma (R$ "+dash.params().reforma+"/m²) + 5% do leiloeiro em Licitação e Leilão. Não inclui dívidas de condomínio e IPTU.\n- Valor de mercado = preço por m² pedido em anúncios no bairro, menos 10% de negociação.\n- Aluguel líquido = aluguel estimado menos 10% de administração e 1,5 mês vazio por ano.\n- Nota de 0 a 100: 40% margem de revenda, 35% retorno do aluguel, 25% risco e liquidez.\n- São estimativas, não avaliação oficial. Confira edital, matrícula e dívidas antes de qualquer proposta.\n\n";
    t+="## Imóveis (ordem da nota)\n\n";
    L.forEach((r,i)=>{t+="### "+(i+1)+". "+r.bairro+", "+nomeCid(r.cidade)+" · nota "+r.nota+(r.novo?" · NOVO":"")+"\n";
      t+="- "+(r.area?Math.round(r.area)+" m²":"")+(r.quartos?", "+r.quartos+" quarto(s)":"")+(r.vagas!=null?", "+(r.vagas?r.vagas+" vaga(s)":"sem vaga"):"")+" · "+r.modalidade+" · financiamento: "+(r.aceita_financiamento||"—")+"\n";
      t+="- Preço Caixa "+R(r.preco)+" (avaliação "+R(r.avaliacao)+", desconto "+(r.desconto!=null?r.desconto.toLocaleString("pt-BR")+"%":"—")+")\n";
      t+="- Mercado estimado "+R(r.valor_mercado)+" · custo total "+R(r.custo_total)+" · margem "+P(r.margem)+"\n";
      t+="- Aluguel líquido "+R(r.aluguel_liquido)+"/mês · rende "+P(r.yield)+" ao ano · 1ª parcela SAC "+R(r.parcela_sac)+"\n";
      t+="- Proposta: "+(r.proposta!=null?R(r.proposta)+(r.proposta_max&&r.proposta_max>r.proposta+1?" (máximo "+R(r.proposta_max)+")":""):"não recomendada")+". "+r.proposta_texto+"\n";
      t+="- Endereço: "+(r.endereco||"—")+" · imóvel nº "+r.imovel+" · "+(r.link||"")+"\n\n"});
    return t}
  document.addEventListener("click",e=>{const b=e.target.closest("[data-baixar]");if(!b)return;const k=b.getAttribute("data-baixar");
    if(k==="csv")baixar(arq("csv"),"text/csv",csv());else if(k==="json")baixar(arq("json"),"application/json",json());else if(k==="ia")baixar(arq("md"),"text/markdown",texto());
    else if(k==="copiar"){const t=texto();(navigator.clipboard?navigator.clipboard.writeText(t):Promise.reject()).then(()=>{const o=b.textContent;b.textContent="Copiado!";setTimeout(()=>b.textContent=o,1800)}).catch(()=>baixar(arq("md"),"text/markdown",t))}});
})();
document.addEventListener("click",e=>{const d=document.getElementById("lc-dl");if(!d||!d.open)return;if(!d.contains(e.target)||e.target.closest("[data-baixar],a"))setTimeout(()=>{if(!e.target.closest('[data-baixar="copiar"]'))d.open=false},50)});
