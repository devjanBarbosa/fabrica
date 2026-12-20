# -*- coding: utf-8 -*-
"""Ferramentas determinísticas de ESCRITA — o que é medível sai da mão do modelo.

Três serviços, todos leitura-pura (nunca escrevem no acervo):

- medir(texto)                → Leis da Frase Natural 48-52 (mediana, micro-linhas, veredito)
- auditar_lead(texto, ...)    → bateria estrutural da Teoria da Lead (checagens regex/contáveis)
- vocabulario(nicho, ...)     → Lei 55: frequência de termos na FALA do nicho no repertório
                                + banco de vocabulário (termos mais falados do nicho)

Princípio: o modelo DECIDE, o código CONTA. Nenhuma função daqui julga qualidade
semântica — elas devolvem números e evidências pro julgamento (do modelo e do Derick).
"""
import re
import unicodedata
from collections import Counter

# Local adapter: read only the existing single-owner local repertoire.
class _LocalRepertorio:
    @staticmethod
    def listar(pais=None, nicho=None):
        from core import all_items
        return [item for item in all_items('funnels')
                if (not nicho or _normalizar(str(item.get('nicho', ''))) == _normalizar(nicho))
                and (not pais or str(item.get('pais', '')).casefold() == pais.casefold())]
repertorio = _LocalRepertorio()

# ---------------------------------------------------------------------------
# medição — Leis da Frase Natural (48-52)
# ---------------------------------------------------------------------------

_RUBRICA = re.compile(r"^\[.*\]$|^\(.*\)$|^\*\*\[.*\]\*\*$")


def _linhas_de_fala(texto: str) -> list:
    """Só o que seria FALADO: descarta cabeçalhos, tabelas, listas e rubricas."""
    out = []
    for linha in (texto or "").splitlines():
        t = linha.strip()
        if not t:
            continue
        if t.startswith(("#", "|", "```", ">", "- ", "* ", "→", "✓")):
            continue
        if _RUBRICA.fullmatch(t):
            continue
        t = re.sub(r"\*\*|__|(?<!\w)\*(?!\w)", "", t).strip()
        if t:
            out.append(t)
    return out


def _palavras(t: str) -> int:
    return len([w for w in re.split(r"\s+", t) if re.search(r"\w", w, re.UNICODE)])


def medir(texto: str) -> dict:
    """Métricas das Leis 48-52. Régua canônica: mediana < 9 OU micro > 12% = reescrever."""
    linhas = _linhas_de_fala(texto)
    if not linhas:
        return {"erro": "nenhuma linha de fala encontrada no texto"}
    ns = sorted(_palavras(l) for l in linhas)
    n = len(ns)
    mediana = ns[n // 2] if n % 2 else (ns[n // 2 - 1] + ns[n // 2]) / 2
    micro = [l for l in linhas if _palavras(l) <= 3]
    longas = [l for l in linhas if _palavras(l) > 28]
    pct_micro = round(100 * len(micro) / n, 1)
    resultado = {
        "linhas": n,
        "mediana_palavras": mediana,
        "micro_linhas": len(micro),
        "pct_micro": pct_micro,
        "lista_micro": micro,
        "longas_28mais": longas,
    }
    # 1.0.50: com o recurso `skills_alinhadas` ligado, o veredito segue a régua da escrever-anuncios 1.1.0
    # (mediana de 10 a 15 palavras por linha, micro-linhas até 12%, nenhuma linha acima de 28 palavras) e diz o que
    # reprovou. Desligado, ou sem o módulo de recursos, o resultado é exatamente o da 1.0.49.
    try:
        from connectors.recursos import ligado
        alinhada = bool(ligado('skills_alinhadas'))
    except Exception:
        alinhada = False
    if alinhada:
        motivos = []
        if mediana < 10:
            motivos.append(f"mediana {mediana} abaixo de 10: fundir linhas")
        if mediana > 15:
            motivos.append(f"mediana {mediana} acima de 15: quebrar linhas")
        if pct_micro > 12:
            motivos.append(f"micro-linhas {pct_micro}% acima de 12%: fundir")
        if longas:
            motivos.append(f"{len(longas)} linha(s) acima de 28 palavras: quebrar")
        resultado["veredito"] = ("REPROVA: " + "; ".join(motivos) + " (Leis 48-52)" if motivos
                                 else "dentro da régua (mediana 10-15 · micro ≤ 12% · nenhuma linha acima de 28)")
        resultado["motivos"] = motivos
        return resultado
    reprova = mediana < 9 or pct_micro > 12
    resultado["veredito"] = ("REPROVA — reescrever fundindo (Leis 48-52)" if reprova
                             else "dentro da régua (mediana 10-15 · micro ≤ ~12%)")
    return resultado


# ---------------------------------------------------------------------------
# auditoria estrutural de LEAD — Teoria da Lead (checagens determinísticas)
# ---------------------------------------------------------------------------

_RETENCAO = [
    (r"at[ée] o final|at[ée] o fim|fica comigo|fique comigo|fique conosco|n[ãa]o saia|"
     r"n[ãa]o pula|grud[ae]|preste? (bastante |muita )?aten[çc][ãa]o|me prometa|"
     r"posso contar com voc[êe]", "K24a comando / K24e acordo"),
    (r"no final (desse|deste|do) (v[íi]deo|programa)|s[óo] no final|vou (liberar|montar|"
     r"revelar|mostrar)[^.\n]{0,60}(no final|ao final)", "K24b recompensa condicionada"),
    (r"nos pr[óo]ximos \d+|em menos de \d+|daqui a \d+|pr[óo]ximos (minutos|segundos)",
     "K24d contrato de tempo"),
]
_PONTE = (r"deixa eu me apresentar|deixe-me (explicar|apresentar)|quem sou eu|"
          r"me apresentar|convidou [oa]|vamos come[çc]ar|est[áa] pronta")
_FASC = r"vou te mostrar|tamb[ée]m vou te revelar|e por fim|voc[êe] vai descobrir"


def auditar_lead(texto: str, nome_chiclete: str = "") -> dict:
    """Bateria estrutural: U1-U7 no que é contável + Leis 54/55 no que é contável.

    Não substitui o julgamento das cláusulas semânticas (família, causa, absolvição) —
    devolve evidência pro modelo auditar contra o checklist da teoria.
    """
    linhas = _linhas_de_fala(texto)
    if not linhas:
        return {"erro": "nenhuma linha de fala encontrada"}
    corpo = "\n".join(linhas)
    baixo = corpo.lower()
    r = {"medicao": medir(texto)}

    # U1 — abertura
    r["primeira_frase"] = linhas[0]
    r["abertura"] = {
        "palavras": _palavras(linhas[0]),
        "e_pergunta": "?" in linhas[0],
        "e_imperativo_ou_comando": bool(re.match(
            r"(fa[çc]a|pare|para|tome|use|olha|imagine|stop|escuta)\b", linhas[0].lower())),
    }

    # U2 — números
    numeros = re.findall(r"(?:R\$|US\$|\$)\s?[\d.,]+|\b\d+[.,]?\d*\s?(?:%|x|kg|mil|milh)"
                         r"|\b\d{2,}\b", corpo)
    redondos = [x for x in numeros if re.fullmatch(r"(?:R\$|US\$|\$)\s?\d+00", x.replace(".", "").replace(",", ""))]
    r["numeros"] = {"total": len(numeros), "amostra": numeros[:12],
                    "alerta_redondo_com_cara_de_preco": redondos}

    # Lei 54 — chiclete obrigatório (aceita flexão singular/plural: "Arquivos Remunerados"
    # conta como aparição de "Arquivo Remunerado" — o teaser plural cedo é aparição válida)
    # 1.0.50: com o recurso `skills_alinhadas` ligado, a Lei 54 segue a ontologia (017-lead:
    # o nome chiclete é frequente, 0..n, e não obrigatório) e deixa de reprovar, sem nem aviso
    # (Derick, 14/10/2026: "Não é necessário. Geralmente tem, mas não precisa. Se as VSLs
    # principais do nicho não têm, então não precisa."). A posição continua medida, só como dado.
    # Desligado, ou sem o módulo de recursos, o resultado é exatamente o da 1.0.49.
    try:
        from connectors.recursos import ligado
        lei54_alinhada = bool(ligado('skills_alinhadas'))
    except Exception:
        lei54_alinhada = False
    nota_54 = ("o nome chiclete na lead segue o que as VSLs principais do nicho fazem: "
               "geralmente tem, mas não precisa (os primeiros 30% não são régua)")
    if nome_chiclete:
        px = r"\s+".join(re.escape(w.rstrip("s")) + r"s?" for w in nome_chiclete.split())
        rx_ch = re.compile(px, re.IGNORECASE)
        occ = [i for i, l in enumerate(linhas) if rx_ch.search(l)]
        pos = round(100 * occ[0] / len(linhas)) if occ else None
        r["chiclete"] = {
            "nome": nome_chiclete, "ocorrencias": len(occ),
            "primeira_aparicao_pct": pos,
            "ok_primeiros_30pct": (pos is not None and pos <= 30),
            "veredito": ("AUSENTE — Lei 54 REPROVA" if not occ else
                         ("fora dos primeiros 30% da lead" if pos > 30 else "ok")),
        }
        if lei54_alinhada:
            r["chiclete"]["veredito"] = "ok"
            r["chiclete"]["nota"] = nota_54
    elif lei54_alinhada:
        r["chiclete"] = {"veredito": "ok", "nota": "nome chiclete não informado: a lead pode ter ou não"}
    else:
        r["chiclete"] = {"veredito": "nome_chiclete não informado — Lei 54 exige (passe o nome)"}

    # U6 — dispositivos de retenção
    achados = [rot for rx, rot in _RETENCAO if re.search(rx, baixo)]
    r["retencao"] = {"dispositivos": achados,
                     "veredito": "ok" if achados else "NENHUM dispositivo explícito — U6 reprova"}

    # U7 — ponte
    fim = " ".join(linhas[-4:]).lower()
    r["ponte"] = {"presente_no_fim": bool(re.search(_PONTE, fim)),
                  "ultimas_linhas": linhas[-2:]}

    # K23 — pergunta direta
    pergs = [l for l in linhas if "?" in l and re.search(r"\bvoc[êe]\b|\btu\b|\bte\b", l.lower())]
    r["perguntas_diretas"] = {"quantas": len(pergs), "amostra": pergs[:3]}

    # K25 — fascinations
    r["fascinations"] = {"conectores": len(re.findall(_FASC, baixo)),
                         "fecho_canonico": "muito, muito mais" in baixo}

    # vazamentos (o que a lead NÃO pode ter)
    r["vazamentos"] = {
        "menciona_preco_de_oferta": bool(re.search(r"por (apenas|s[óo]) (?:R\$|US\$|\$)", baixo)),
        "passo_a_passo_numerado_completo": bool(re.search(r"passo 1.{0,400}passo 2.{0,400}passo 3", baixo, re.S)),
    }
    return r


# ---------------------------------------------------------------------------
# Lei 55 — vocabulário do espectador (frequência na FALA do nicho)
# ---------------------------------------------------------------------------

_STOP = set("""a o e é de da do das dos em no na nos nas um uma uns umas que se por para pra
pro com como mas mais ou os as ao aos à às esse essa isso este esta isto aquele aquela nem já
não sim eu tu ele ela você voce vocês nós eles elas meu minha seu sua teu tua dele dela ser
ter estar foi era vai vou ia tá ta são está estão tem têm tinha muito muita bem só so então
entao quando onde porque porquê aqui ali lá la agora hoje depois antes sempre nunca também
tambem até ate coisa coisas gente pessoa pessoas dia dias vez vezes tudo nada todo toda todos
todas outro outra fazer faz fez vai ver olha assim mesmo mesma pode podem posso quer quero
sabe saber dizer digo disse falar te me lhe nos vos o'que oque né ne tipo cara ainda cada
qual quais uns duas dois três tres""".split())


def _fala_do_item(f: dict) -> str:
    """SÓ o texto que o espectador OUVE — nunca dissecação/análise (vocabulário nosso)."""
    partes = []
    if f.get("transcricao"):
        partes.append(str(f["transcricao"]))
    for b in f.get("blocos") or []:
        if isinstance(b, dict):
            partes.append(str(b.get("texto") or ""))
    for a in f.get("lista_anuncios") or []:
        for k in ("transcricao", "abertura", "texto_tela"):
            if a.get(k):
                partes.append(str(a[k]))
    return "\n".join(partes)


def _normalizar(t: str) -> str:
    t = unicodedata.normalize("NFD", t.lower())
    return "".join(c for c in t if unicodedata.category(c) != "Mn")


def vocabulario(nicho: str, pais: str = None, termos: list = None,
                top: int = 40) -> dict:
    """Conta `termos` na fala do nicho + devolve o banco dos termos mais falados.

    Fonte: transcrições/blocos de VSL + fala/abertura/texto_tela dos anúncios +
    transcrição de orgânico — de TODOS os itens do nicho no acervo. Dissecações
    ficam de fora (são o NOSSO vocabulário, não o do espectador).
    """
    itens = repertorio.listar(pais=pais, nicho=nicho)
    if not itens:
        return {"erro": f"nenhum item do nicho `{nicho}` no acervo"
                        + (f" ({pais})" if pais else "")}
    falas = [(f.get("nome") or f.get("id") or "?", _fala_do_item(f)) for f in itens]
    falas = [(n, t) for n, t in falas if t.strip()]
    tudo = "\n".join(t for _, t in falas)
    tudo_norm = _normalizar(tudo)

    contagens = []
    for termo in (termos or []):
        tn = _normalizar(termo.strip())
        if not tn:
            continue
        occ = tudo_norm.count(tn)
        exemplos = []
        if occ:
            for m in list(re.finditer(re.escape(tn), tudo_norm))[:3]:
                a, b = max(0, m.start() - 45), min(len(tudo), m.end() + 55)
                exemplos.append("…" + re.sub(r"\s+", " ", tudo[a:b]).strip() + "…")
        contagens.append({"termo": termo, "ocorrencias": occ, "exemplos": exemplos})

    palavras = [w for w in re.findall(r"[a-zà-ú$0-9]{3,}", tudo.lower())
                if _normalizar(w) not in _STOP and not w.isdigit()]
    uni = Counter(palavras).most_common(top)
    tokens = [w for w in re.findall(r"[a-zà-ú$0-9]+", tudo.lower())]
    bigramas = Counter(
        f"{a} {b}" for a, b in zip(tokens, tokens[1:])
        if _normalizar(a) not in _STOP and _normalizar(b) not in _STOP
    ).most_common(top // 2)

    return {
        "nicho": nicho, "pais": pais or "todos",
        "itens_no_acervo": len(itens), "itens_com_fala": len(falas),
        "pecas": [n for n, _ in falas],
        "contagens": contagens,
        "banco_unigramas": [{"termo": w, "ocorrencias": c} for w, c in uni],
        "banco_bigramas": [{"termo": w, "ocorrencias": c} for w, c in bigramas if c >= 2],
    }
