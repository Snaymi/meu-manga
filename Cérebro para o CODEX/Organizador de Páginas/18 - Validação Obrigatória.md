---
id: protocolo-18-validacao-obrigatoria
tipo: protocolo-producao
agente: organizador-de-paginas
status: ATIVO
versao: 1.6
compatibilidade_operacional: 1.6
revisado_em: 2026-12-17
tags: [producao-manga, protocolo, organizador]
---

# Validação Obrigatória do Storyboard

Antes do handoff, confirme: fonte/intervalo/versão e hierarquia; cobertura de eventos e falas sem omissão, invenção ou duplicação; contagem exata e ordem de leitura; planta geométrica legível como referência, sem transformar medidas em limite de aprovação; espaço para texto; ID/identidade/espécie/forma/roupa/arma/objeto; posição/eixo/estado; câmera e função; cenário/luz; limites de poderes, segredos e conhecimento; estado final/ponte; perfil gráfico; referências e limites registrados.

Compare com páginas anterior/próxima quando disponíveis. Conte quadros narrativos incluindo insertos. Verifique lacunas, sobreposições acidentais, espaço útil e variedade. Toda fala/evento precisa de destino. Falha crítica — cânone conflitante, omissão/invenção, spoiler, identidade trocada, contagem incorreta ou leitura insolúvel — bloqueia o handoff afetado até correção. Não escreva no Cérebro.

## Versão 1.1 — Evidência por painel
Antes do handoff, preencha para cada requisito essencial esperado, observado, evidência e resultado CONFORME/NÃO CONFORME/NÃO VERIFICÁVEL/NÃO APLICÁVEL. Confirme fonte/ID e limites, evento/fala em ordem, autorização, identidade/raça/forma, inventário por peça, lateralidade, entrada/saída, posição, planta legível, fala literal e restrições consistentes. Registre coordenadas como referências compositivas; não exija delas precisão matemática. Na revisão de imagem, classifique geometria pelo impacto material conforme [[Protocolo de Produção/17 - Aprovação Artística e Economia de Gerações v1.5]].

Pedido de produção do autor pode autorizar o lote sem aprovação manual página a página. Não é necessário pedir autorização repetida. Contradição essencial bloqueia a parte dependente; registre opção independente que pode prosseguir. Uma declaração “consultado” sem arquivo e resultado não prova aplicação.

## Versão 1.2 — Conferência de perfil visual e contagem
Verifique a quantidade escolhida (1–9), correspondência um a um entre IDs e planta, e se a escolha serve à intenção da cena. Não rejeite página curta por métricas de diversidade. Confirme no manifesto perfil visual ativo de todos, inclusive personagens ausentes/retornando, e as fontes de roupa e penteado. Revise estrutura do penteado, cada peça, acessórios, condição e validade; ausência ou câmera não altera estado. Toda troca precisa de transição narrativa/autoral identificada. Para caso não verificável, registre isso e pare apenas a parte dependente; não adivinhe.

## Versão 1.3 — Direção e sequência
Além da validação por painel, revise a sequência de até cinco páginas disponíveis: ritmo, distribuição de foco, repetição funcional, orientações, enquadramentos, distância de câmera, atuação e virada. Confirme que contagem decorreu da cena, que não há painel de preenchimento, que a hierarquia está visível e que uma splash de um painel não foi planejada para subdivisão. Sobreposição deve estar declarada, legível e tecnicamente verificável. Não use diversidade como cota. Registre limites e incertezas no storyboard/manifesto.

## Pré-handoff v1.4
Além da revisão narrativa, execute braincheck.py validate no manifesto externo. Corrija IDs, fontes, referências essenciais, âncoras, estado/transição, contagem e hash do pedido; entregue bloqueios e itens NÃO VERIFICÁVEIS ao Gerador. Esta verificação documental não substitui inspeção de imagem posterior. Detalhes: [[Protocolo de Produção/15 - Identidade Visual e Confiabilidade Operacional]].

## Pré-handoff v1.6
Use o template v1.6 e confira contagem exata de 1–9, `reading_order`, `expected_cast_ids` por painel, texto literal e continuidade. Declare ASL aprovado ou `PENDING_AUTHOR_APPROVAL`; não escolha estilo por inferência. Registre consulta/preparação de referências sem marcar envio. Passe pendências ao pacote sem declarar `PAGE_READY` ou autorizar produção.
