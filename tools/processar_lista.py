# Leilão da Caixa: lê a lista de imóveis de PE (CSV da Caixa) e separa os apartamentos com desconto.
# Uso: python3 processar_lista.py LISTA.csv vistos.json saida.json --lista-id ID --lista-nome NOME --lista-data AAAA-MM-DD
import argparse, csv, io, json, re, sys, unicodedata, datetime

CIDADES = ["RECIFE", "JABOATAO DOS GUARARAPES", "OLINDA"]
DESCONTO_MINIMO = 40.0
TIPO = "APARTAMENTO"


def norm(s):
    s = unicodedata.normalize("NFD", s or "")
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"\s+", " ", s).strip().upper()


def numero(s):
    t = re.sub(r"[^\d,.\-]", "", s or "")
    if not t:
        return None
    if "," in t:
        t = t.replace(".", "").replace(",", ".")
    elif re.fullmatch(r"\d{1,3}(\.\d{3})+", t):
        t = t.replace(".", "")
    try:
        return float(t)
    except ValueError:
        return None



def detalhes(descricao):
    """Separa a descrição da Caixa em características legíveis."""
    partes = [x.strip().rstrip('.') for x in (descricao or '').split(',')]
    d = dict(tipo=partes[0] if partes else '', area_total=None, area_terreno=None, salas=None,
             vagas=0, banheiros=0, cozinha=False, area_servico=False, varanda=False, terraco=False,
             wc_empregada=False, dce=False, lavabos=0)
    for p in partes[1:]:
        n = norm(p)
        m = re.match(r"([\d.,]+) DE AREA TOTAL", n)
        if m: d['area_total'] = numero(m.group(1)) or None; continue
        m = re.match(r"([\d.,]+) DE AREA DO TERRENO", n)
        if m: d['area_terreno'] = numero(m.group(1)) or None; continue
        m = re.match(r"(\d+) SALA", n)
        if m: d['salas'] = int(m.group(1)); continue
        m = re.match(r"(\d+) VAGA", n)
        if m: d['vagas'] = int(m.group(1)); continue
        m = re.match(r"(\d+) LAVABO", n)
        if m: d['lavabos'] = int(m.group(1)); continue
        if n == 'WC EMP': d['wc_empregada'] = True; continue
        m = re.match(r"(\d+)?\s*WC$", n)
        if m: d['banheiros'] += int(m.group(1) or 1); continue
        if n == 'COZINHA': d['cozinha'] = True; continue
        if n in ('A.SERV', 'A. SERV', 'AREA DE SERVICO'): d['area_servico'] = True; continue
        if n == 'VARANDA': d['varanda'] = True; continue
        if n == 'TERRACO': d['terraco'] = True; continue
        if n == 'DCE': d['dce'] = True; continue
    return d

def ler_texto(caminho):
    b = open(caminho, "rb").read()
    try:
        t = b.decode("utf-8")
    except UnicodeDecodeError:
        t = b.decode("cp1252", errors="replace")
    return t.lstrip("﻿")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("csv"); ap.add_argument("vistos"); ap.add_argument("saida")
    ap.add_argument("--lista-id", default=""); ap.add_argument("--lista-nome", default="")
    ap.add_argument("--lista-data", default="")
    a = ap.parse_args()
    hoje = datetime.date.today().isoformat()

    linhas = ler_texto(a.csv).splitlines()
    ini = next((i for i, l in enumerate(linhas) if "CIDADE" in norm(l) and "DESCONTO" in norm(l)), -1)
    if ini < 0:
        print(json.dumps({"erro": "formato não reconhecido"}, ensure_ascii=False)); sys.exit(2)
    cab = [norm(c) for c in next(csv.reader([linhas[ini]], delimiter=";"))]

    def col(chave):
        return next((i for i, c in enumerate(cab) if chave in c), None)

    C = {k: col(v) for k, v in dict(id="IMOVEL", cidade="CIDADE", bairro="BAIRRO", endereco="ENDERECO",
                                    preco="PRECO", avaliacao="AVALIACAO", desconto="DESCONTO",
                                    descricao="DESCRICAO", modalidade="MODALIDADE", link="LINK",
                                    financiamento="FINANCIAMENTO").items()}

    def v(r, k):
        i = C[k]
        return (r[i].strip() if i is not None and i < len(r) else "")

    try:
        vistos = json.load(open(a.vistos, encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError):
        vistos = {}
    ids_vistos = vistos.get("ids", {})

    alvo = set(CIDADES)
    registros, rows = 0, []
    for r in csv.reader(linhas[ini + 1:], delimiter=";"):
        if not any(x.strip() for x in r):
            continue
        registros += 1
        if norm(v(r, "cidade")) not in alvo:
            continue
        d = norm(v(r, "descricao"))
        if TIPO not in d:
            continue
        preco, aval, desc = numero(v(r, "preco")), numero(v(r, "avaliacao")), numero(v(r, "desconto"))
        if desc is None and preco and aval:
            desc = (1 - preco / aval) * 100
        if desc is None or desc < DESCONTO_MINIMO:
            continue
        m = re.search(r"([\d.,]+) DE AREA PRIVATIVA", d); area = numero(m.group(1)) if m else None
        m = re.search(r"(\d+) QTO", d); qtos = int(m.group(1)) if m else None
        iid = v(r, "id")
        link = v(r, "link")
        if not link.startswith("https://") and iid:
            link = f"https://venda-imoveis.caixa.gov.br/sistema/detalhe-imovel.asp?hdnimovel={iid}"
        novo = iid not in ids_vistos
        dt = detalhes(v(r, "descricao"))
        rows.append(dict(descricao=v(r, "descricao"), tipo=dt['tipo'], area_total=dt['area_total'],
            area_terreno=dt['area_terreno'], salas=dt['salas'], vagas=dt['vagas'], banheiros=dt['banheiros'],
            cozinha=dt['cozinha'], area_servico=dt['area_servico'], varanda=dt['varanda'], terraco=dt['terraco'],
            wc_empregada=dt['wc_empregada'], dce=dt['dce'], lavabos=dt['lavabos'],
            imovel=iid, cidade=v(r, "cidade").title(), bairro=v(r, "bairro").title(),
            endereco=v(r, "endereco"), preco=preco, avaliacao=aval, desconto=round(desc, 2),
            area_privativa=area, quartos=qtos,
            preco_m2=round(preco / area, 2) if preco and area else None,
            modalidade=v(r, "modalidade"), aceita_financiamento=v(r, "financiamento").capitalize() or None,
            link=link, novo=novo,
            visto_desde=hoje if novo else ids_vistos[iid]))
    rows.sort(key=lambda x: -x["desconto"])

    for x in rows:
        ids_vistos.setdefault(x["imovel"], hoje)
    vistos.update(ids=ids_vistos, ultima_lista_id=a.lista_id, ultima_lista_nome=a.lista_nome,
                  ultima_lista_data=a.lista_data, processado_em=hoje)
    json.dump(vistos, open(a.vistos, "w", encoding="utf-8"), ensure_ascii=False)

    codigo = open(__file__, encoding="utf-8").read()
    saida = {"rows": rows, "meta": [
        {"label": "Lista", "value": a.lista_nome or a.csv},
        {"label": "Data da lista", "value": a.lista_data},
        {"label": "ID da lista no Drive", "value": a.lista_id},
        {"label": "Registros na lista", "value": registros},
        {"label": "Filtro", "value": f"Apartamentos em {', '.join(CIDADES)} com {DESCONTO_MINIMO:g}% ou mais de desconto"},
        {"label": "processar_lista.py", "value": codigo, "type": "code", "lang": "python"}]}
    json.dump(saida, open(a.saida, "w", encoding="utf-8"), ensure_ascii=False)

    novos = [x for x in rows if x["novo"]]
    print(json.dumps({"registros": registros, "apartamentos": len(rows), "novos": len(novos),
                      "top_novo": novos[0] if novos else None}, ensure_ascii=False))


if __name__ == "__main__":
    main()
