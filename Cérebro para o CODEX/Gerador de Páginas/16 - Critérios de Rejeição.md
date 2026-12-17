---
id: protocolo-16-criterios-de-rejeicao
tipo: protocolo-producao
agente: gerador-de-paginas
status: ATIVO
versao: 1.6
compatibilidade_operacional: 1.6
revisado_em: 2026-12-17
tags: [producao-manga, protocolo, gerador]
---

# Critérios de Rejeição — v1.5

Aplique a classificação de [[Protocolo de Produção/17 - Aprovação Artística e Economia de Gerações v1.5]].

- **Crítico:** troca/mistura de identidade, cânone ou estado; elenco indevido/ausente quando essencial; contagem incorreta; painel narrativo obrigatório omitido, fundido ou subdividido; contradição canônica. Bloqueia sempre.
- **Grave:** diálogo, locutor, ação, acontecimento, continuidade, leitura, legibilidade ou anatomia com efeito material. Bloqueia quando a consequência observável altera a compreensão.
- **Variação artística aceitável:** proporção, altura/largura, posição de divisória, enquadramento, posição ou acabamento sem impacto material. Aprova e não gera nova tentativa.

Não classifique uma diferença geométrica como erro grave por si só. Indique elemento afetado e impacto concreto. “Não verificável” em requisito essencial mantém a decisão pendente; não é aprovação automática. Validação técnica e aprovação autoral permanecem estados distintos.

## Versão 1.1 — Estados de saída e falha bloqueante
Estados: CANDIDATA; EM VALIDAÇÃO; REJEITADA; VALIDADA TECNICAMENTE; VALIDADA COM RESSALVAS LEVES; APROVADA PELO AUTOR (somente confirmação explícita). Falha crítica/grave implica REJEITADA, fora da sequência final. “Não verificável” em requisito crítico impede validação técnica; “não aplicável” exige motivo.

A mensagem direta de autorização para gerar não altera o resultado de qualidade nem aprova a arte. Se o limite de correções for atingido com falha grave, preserve a candidata rejeitada e não a publique sem decisão excepcional válida do autor, específica à candidata/hash e aos desvios aceitos, conforme [[Protocolo de Produção/22 - Produção Autônoma, Soberania Autoral e Publicação v1.7]]. Essa exceção não modifica o resultado da revisão. Não criar mecanismo técnico de bloqueio inexistente: descreva a decisão e o destino operacional.

## Versão 1.2 — Continuidade do perfil visual
Troca de figurino, penteado ou acessório sem transição autorizada é falha grave quando rompe continuidade; se alterar a identidade reconhecível ou a forma canônica, classifique como crítica. Rejeite roupa antiga restaurada após ausência, peça perdida sem remoção, trança acrescentada/removida sem fonte, e erro visual de página anterior propagado. Movimento natural do cabelo ou ocultação legítima pela câmera, por si só, não é falha.

Uma contagem válida de 1–9 não é rejeitada por ser curta nem por não cumprir métricas de variedade. A saída deve corresponder à contagem e à ordem aprovadas, sem painel extra, omitido, fundido ou subdividido. Variação de largura, altura, percentuais ou divisórias, por si só, é aceitável. Bloqueie somente a consequência material observada (por exemplo, fala cortada, conteúdo omitido, leitura confundida), registrando esse efeito como motivo. “Não verificável” em perfil/requisito essencial mantém a revisão pendente; registre a fonte ausente e o escopo afetado.

## Rejeição e estados v1.5
Rejeite erros críticos/graves de identidade, roupa, penteado, forma, objeto, texto ou continuidade. Preserve a candidata e associe motivo/tentativa; nunca promova candidata rejeitada a final ou referência canônica. Dado não exposto pela ferramenta é NÃO VERIFICÁVEL. Siga a fonte única [[Protocolo de Produção/15 - Identidade Visual e Confiabilidade Operacional]].

## Estados de decisão v1.6
Mantenha `STRUCTURAL_READY`, `OPERATIONAL_READY` e `PAGE_READY` distintos. Uma referência essencial sem rota conhecida, ASL pendente ou falta de autorização deixa `PAGE_READY` bloqueado. Em revisão visual, lateralidade, elenco, texto e identidade visivelmente incorretos são falhas; requisito oculto com justificativa não vira falha automática. `review` não aprova arte pelo autor; registre os três estágios separadamente.
