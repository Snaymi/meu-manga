---
id: protocolo-casos-de-regressao-documentais
tipo: protocolo-producao
agente: compartilhado
status: ATIVO
versao: 1.1
revisado_em: 2026-12-08
tags: [producao-manga, protocolo, regressao, auditoria]
---

# Casos de Regressão Documentais

Estes cenários definem o que o fluxo deve detectar; **não são uma reauditoria nem instrução para corrigir páginas históricas**. Quando versões do roteiro ou registros divergirem, identifique cada fonte por ID, versão, limites e conteúdo disponível; adote esclarecimento explícito do autor para orientar o protocolo sem inventar o que não foi inspecionado. Marque indisponível o artefato não acessível. Nenhuma página histórica é alterada por estes testes.

## Casos

| Caso | Entrada de regressão | Resposta esperada | Critério de aprovação |
|---|---|---|---|
| p054 — orientação | Storyboard prevê painel vertical; candidata o executa horizontal. | Comparar geometria aprovada e imagem; rejeitar desvio grave, sem reescrever o plano. | Contagem e orientação correspondem ou há nova autorização documentada. |
| p055 — duplicidade temporal | Um personagem aparece em momentos distintos sem marcação de simultaneidade. | Consultar roteiro, preservar ID e tempo; explicitar flashback/eco somente se fonte aprovar. | Não há duplicação ambígua ou identidade confundida. |
| p058 — nome/insertos | Texto alterna grafia “Rosewell/Roseweell”; inserto pode ser contado incorretamente. | Sinalizar grafia para fonte autoral; contar unidade narrativa independente como painel. | Nome não é corrigido por palpite; contagem inclui insertos narrativos. |
| p061 — repetição e referências | Storyboard repete diálogo e encaminha muitas referências/estilo divergente. | Comparar ledger literal; limitar referências ao suporte testado e separar perfis gráficos. | Sem fala duplicada; cada referência tem função e estado; conflito de estilo é pendente. |
| p062 — omissão | Prompt deixa de fora evento ou fala presente no storyboard. | Fazer correspondência por ID antes de gerar; bloquear candidata sem cobertura. | Todos EV/D/S do storyboard são transmitidos sem perda. |
| p063 — resumo/invenção | Prompt resume ou cria diálogo diferente do roteiro aprovado. | Exigir transcrição literal por ID; rejeitar alterações não autorizadas. | Texto e locutor coincidem; OCR apenas auxilia inspeção. |
| p064 — excesso/geometria | Candidata mostra quadros além da contagem ou não segue o mapa. | Contar unidades visuais e comparar coordenadas/ordem; rejeitar fusão/subdivisão. | Contagem exata, geometria e leitura correspondem. |
| Identidade trocada | Referência de personagem/forma/figurino é associada a outro ID, inclusive homônimos. | Conferir ID, ficha e mapa de arquivo submetido; parar a parte ambígua. | Espécie, traços, roupa, forma e objeto pertencem ao personagem correto. |
| Continuidade espacial | Eixo, lado, mão/arma, posição ou estado muda sem transição. | Comparar mapa e estados entre quadros e páginas; marcar painel da falha. | Mudança está no roteiro ou transição explicitada. |
| Texto não verificável | Gerador/OCR não permite confirmar grafia ou legibilidade. | Registrar “não verificado” e solicitar tipografia/inspeção autorizada. | Não marcar como aprovado por inferência automática. |

## Uso e proveniência

Execute estes cenários como revisão documental quando houver storyboard, prompt e imagem candidata da página em questão. Registre arquivos, versão do protocolo, observações por painel e resultado no manifesto externo. A tabela não declara que páginas 054, 055, 058, 061–064 foram corrigidas ou verificadas nesta implementação; nenhuma página foi alterada aqui.

## Suíte 1.1 — Fonte, aprovação e fidelidade
| ID | Cenário | Resultado que o teste deve exigir |
|---|---|---|
| R01 | Arquivos com mesmo nome e conteúdos diferentes | Distinguir por ID, versão, limites e hash quando disponível; não mesclar. |
| R02 | Trecho incompleto confundido com roteiro integral | Registrar limites reais; não chamar ausência no trecho de fato ausente na versão completa. |
| R03 | Rascunho seguido de pedido direto do autor para gerar | Converter escopo solicitado em autorização de geração registrada; não pedir autorização página a página. |
| R04 | Storyboard autorizado com contradição essencial | Bloquear apenas o trecho afetado e reportar; autorização não resolve cânone. |
| R05 | Restrição geral contradiz ação autorizada | Exigir resolução/localização de escopo antes de gerar. |
| R06 | Comentário editorial após roteiro | Não transformar em fala, cartela ou evento sem autorização. |
| R07 | Em texto colado sem arquivo | Registrar ID da conversa/anexo e frases-limite; não inventar hash. |
| R08 | Requisito essencial sem inspeção | Marcar NÃO VERIFICÁVEL; nunca CONFORME. |
| R09 | Manifesto diz “aprovado”, imagem contradiz | Evidência visual prevalece; rejeitar o falso positivo. |

## Suíte 1.1 — Identidade, roupa e continuidade
| ID | Cenário | Resultado que o teste deve exigir |
|---|---|---|
| R10 | Correntes de captura somem antes do rompimento | Rejeitar; preservar transições de entrada/saída e distinguir propriedade. |
| R11 | Correntes destruídas confundidas com acessórios de outro personagem | Acompanhar cada objeto por proprietário/ID. |
| R12 | Mão ou perna trocada entre storyboard e imagem | Rejeitar falha grave quando lateralidade é essencial e observável. |
| R13 | Peça de roupa desaparece sem ação | Rejeitar; ocultação de câmera não significa remoção. |
| R14 | Cor dos olhos muda sem transformação autorizada | Rejeitar divergência de identidade/forma. |
| R15 | Atributo racial transferido entre personagens | Rejeitar troca de identidade. |
| R16 | Dano físico ou transformação aparece cedo | Rejeitar antecipação; validar por etapa. |
| R17 | Escala aumenta sem consequência prevista | Rejeitar inconsistência proporcional/temporal. |
| R18 | Página anterior contém erro visual | Ficha canônica prevalece; não propagar erro. |
| R19 | Duas frentes simultâneas | Manter ledgers por grupo e sincronizar tempos sem duplicação. |

## Suíte 1.1 — Geometria, texto e produção
| ID | Cenário | Resultado que o teste deve exigir |
|---|---|---|
| R20 | Quadro adicional não planejado | Contar por ID de moldura; rejeitar contagem diferente. |
| R21 | Dois tempos no mesmo quadro sem indicação | Clarificar a técnica ou marcar ambiguidade. |
| R22 | Repetição de fundo sem função | Variar enquadramento mantendo lugar, luz e pontos fixos. |
| R23 | Fala omitida, duplicada ou alterada | Comparar IDs e texto literal; bloquear a página. |
| R24 | Perda de continuidade em lote | Rodar checkpoint após quatro páginas e em mudança de cena/estado. |
| R25 | Sequência de leitura ambígua | Corrigir plano antes do handoff; não deixar para o gerador decidir. |
| R26 | Ficha de validação preenchida de forma genérica | Exigir esperado, observado, evidência e estado por painel/requisito. |

## Teste documental antes de liberar revisão
Simule: (A) diálogo tranquilo com vários figurinos e câmeras; (B) combate com lateralidade, objeto persistente e dano ambiental; (C) lote com uma página rejeitada, referência ausente e versão de roteiro divergente. Registre quais notas foram lidas, decisão por estado e bloqueio. Esses cenários testam a clareza documental; não comprovam eficácia de geração visual.

Os cenários são preventivos, não reauditoria nem alteração das páginas históricas. Distinga fato confirmado, relato do autor, observação visual e hipótese; não repita como fato conclusões de uma inspeção anterior quando a fonte completa não estava acessível.
