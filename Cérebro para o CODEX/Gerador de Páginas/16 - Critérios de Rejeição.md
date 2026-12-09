---
id: protocolo-16-criterios-de-rejeicao
tipo: protocolo-producao
agente: gerador-de-paginas
status: ATIVO
versao: 1.1
revisado_em: 2026-12-08
tags: [producao-manga, protocolo, gerador]
---

# Critérios de Rejeição

Classifique defeitos pelo que alteram:
- **Crítico:** personagem/raça/forma trocada, evento inventado/omitido, spoiler, sentido/locutor de fala errado, poder ou cânone contradito.
- **Grave:** contagem/ordem/geométria/read flow errados, duplicação, roupa/arma/posição/continuidade errada, anatomia quebrada, fala ausente/duplicada/ilegível, perfil gráfico incompatível.
- **Moderado:** expressão, enquadramento, profundidade, perspectiva, movimento ou composição que enfraquece intenção.
- **Leve:** acabamento localizado que não muda leitura, identidade nem informação.

Crítico/grave rejeita a candidata. Moderado rejeita quando atrapalha intenção/compreensão; leve pode passar com nota. “Acabamento bonito” não compensa desvio narrativo. Para cada falha indique painel, expectativa, resultado e severidade. Validação técnica não é aprovação do autor.

## Versão 1.1 — Estados de saída e falha bloqueante
Estados: CANDIDATA; EM VALIDAÇÃO; REJEITADA; VALIDADA TECNICAMENTE; VALIDADA COM RESSALVAS LEVES; APROVADA PELO AUTOR (somente confirmação explícita). Falha crítica/grave implica REJEITADA, fora da sequência final. “Não verificável” em requisito crítico impede validação técnica; “não aplicável” exige motivo.

A mensagem direta de autorização para gerar não altera o resultado de qualidade nem aprova a arte. Se o limite de correções for atingido com falha grave, não salvar a candidata no caminho final; preservar fora da sequência e relatar. Não criar mecanismo técnico de bloqueio inexistente: descreva a decisão e o destino operacional.
