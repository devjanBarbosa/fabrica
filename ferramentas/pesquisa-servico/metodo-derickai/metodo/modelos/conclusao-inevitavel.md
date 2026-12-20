# Modelo: Conclusão Inevitável (ficha da VSL, seção 3.2)

Modelo definido pelo Derick em 08/10/2026, na ficha da VSL da LipoGummies. Toda ficha da VSL segue esta forma.

## Forma

```
### 3.2. Conclusão Inevitável:
- **Desejo Primário:** 
	- [o desejo, com as condições que a copy promete]
- **Desejo Necessário:** 
	- [o núcleo do Mecanismo da Função]
- **Premissa 1:** 
	- Para [Desejo Primário], eu preciso [Desejo Necessário].
- **Premissa 2:** 
	- Isso só é possível através de [núcleo do Mecanismo da Solução].
- **Conclusão:** 
	- [Premissa 1] E [Premissa 2].
```

## Regras

1. **O nome chiclete nunca entra na Conclusão Inevitável.** A Premissa 2 usa o núcleo do Mecanismo da Solução, que é a descrição do que a solução É. O nome chiclete é só como a copy se refere à solução, e fica no campo "Nome" da seção 3.1.
2. **O Desejo Primário leva as condições que a copy promete**, e não só o desejo genérico ("emagrecer naturalmente, sem efeitos colaterais e sem efeito iô-iô", e não só "emagrecer").
3. **O Desejo Necessário é o núcleo do Mecanismo da Função**, escrito como ação ("fortalecer a resistência celular").
4. **As premissas repetem os campos ao pé da letra:** a Premissa 1 usa o Desejo Primário e o Desejo Necessário exatamente como estão escritos acima; a Premissa 2 usa o núcleo do Mecanismo da Solução exatamente como está na seção 3.1.
5. **A Premissa 2 é de unicidade** ("só é possível através de"), e não de superioridade (R-THESIS-05).
6. **A Conclusão é a Premissa 1 e a Premissa 2 juntas**, ligadas por "E", sem acrescentar nada.
7. **Sem notas extras:** cada campo tem só o rótulo e o valor no item de baixo, inclusive a Conclusão (como o Derick deixou na ficha da LipoGummies).

## Exemplo (LipoGummies)

```
### 3.2. Conclusão Inevitável:
- **Desejo Primário:** 
	- Emagrecer naturalmente, sem efeitos colaterais e sem efeito iô-iô.
- **Desejo Necessário:** 
	- Fortalecer a resistência celular.
- **Premissa 1:** 
	- Para emagrecer naturalmente, sem efeitos colaterais e sem efeito iô-iô, eu preciso fortalecer a minha resistência celular.
- **Premissa 2:** 
	- Isso só é possível através de uma combinação de 3 ingredientes brasileiros que estimula a produção natural de GLP-1, desinflama as células de gordura e fortalece a resistência celular.
- **Conclusão:** 
	- Para emagrecer naturalmente, sem efeitos colaterais e sem efeito iô-iô, eu preciso fortalecer a minha resistência celular. E isso só é possível através de uma combinação de 3 ingredientes brasileiros que estimula a produção natural de GLP-1, desinflama as células de gordura e fortalece a resistência celular.
```

## O que cada rótulo vira

| Rótulo | Objeto · campo |
| --- | --- |
| Desejo Primário | objeto `primary-desire` (`statement`), ligado em `marketing-thesis.primary_desire` |
| Desejo Necessário | não vira campo: o leitor confere se ele é a ação do mecanismo da função (3.1) e avisa no relatório quando não é |
| Premissa 1 | `marketing-thesis.premise_1` |
| Premissa 2 | `marketing-thesis.premise_2` |
| Conclusão | `marketing-thesis.inevitable_conclusion` |
