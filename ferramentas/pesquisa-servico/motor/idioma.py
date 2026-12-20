"""O idioma de uma VSL enviada como texto (sem a transcrição, não há o idioma do Whisper): contagem de palavras funcionais.

Sem chamada paga. Só decide se a VSL precisa de tradução; na dúvida (nenhuma palavra conhecida), devolve '' e o preparo não traduz.
"""
import re
from collections import Counter

PALAVRAS = {
    'pt': 'não você é isso uma um do da dos das no na nos nas muito ele ela eles foi eu meu minha seu sua também então porque já até quando aqui agora tem vai',
    'en': 'the and you to of is that it in this your for with was but not are have be what my she he we they just so on at',
    'es': 'y el los las usted pero yo del muy lo también porque es está ella ellos fue mi su aquí ahora tiene va hay',
    'fr': 'le les des est vous pas une pour avec mais je il elle ce qui dans sur au du et',
    'de': 'der die das und ist nicht sie ich du mit für auf ein eine zu den dem es wir',
    'it': 'il che non di per una sono con ma questo lei gli della anche più come io mi ti',
}
_CONJ = {k: set(v.split()) for k, v in PALAVRAS.items()}
_COMUNS = {w for k, s in _CONJ.items() for w in s if sum(w in t for t in _CONJ.values()) > 1}
DISTINTAS = {k: s - _COMUNS for k, s in _CONJ.items()}


def detectar(texto, amostra=200_000):
    palavras = Counter(re.findall(r"[a-zà-ÿ']+", texto[:amostra].lower()))
    pontos = {k: sum(palavras[w] for w in s) for k, s in DISTINTAS.items()}
    melhor = max(pontos, key=pontos.get)
    return melhor if pontos[melhor] > 0 else ''
