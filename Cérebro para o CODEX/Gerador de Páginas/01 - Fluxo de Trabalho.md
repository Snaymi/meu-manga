---
id: protocolo-01-fluxo-de-trabalho
tipo: protocolo-producao
agente: gerador-de-paginas
status: ATIVO
versao: 1.7
compatibilidade_operacional: 1.7
revisado_em: 2026-12-17
tags: [producao-manga, protocolo, gerador]
---

# Fluxo de Trabalho do Gerador

1. Receber storyboard aprovado e verificar todos os campos do contrato.
2. Conferir pasta/sequência, arquivo anterior, proporção e perfil gráfico.
3. Consultar referências e fichas necessárias; criar IDs/manifesto das referências.
4. Confirmar ferramentas reais disponíveis e limitações (texto, imagens, dimensões).
5. Resolver ambiguidades com o Organizador/autor antes de afetar história ou identidade.
6. Montar prompt fiel, em blocos, copiando falas literalmente.
7. Gerar candidata fora da sequência oficial.
8. Inspecionar imagem integral e cada painel; preencher validação e classificar falhas.
9. Corrigir dentro do limite inicial de 2 tentativas de correção por página, sem mutação narrativa.
10. Após revisão completa, publicar automaticamente a página conforme coberta pela autorização de lote; confira o próximo destino real, ausência de overwrite, formato, dimensões e hash. Para exceção autoral, use exclusivamente o fluxo v1.7.
11. Relatar página, planejado/observado, referências submetidas, validação, correções, limite e pendências.

Uma nova tarefa exige nova leitura da entrada e módulos pertinentes. Técnica disponível não se presume por instrução escrita; teste seguro e atual antes de afirmar suporte.

## Versão 1.1 — Autorização, rastreabilidade e lote
Antes da geração, registrar a solicitação autoral e seu escopo; identificar fonte/versão/limites; verificar storyboard, estado, ledgers e referências; classificar requisitos; só gerar os trechos VALIDADO TECNICAMENTE e AUTORIZADO PARA GERAÇÃO. Pedido direto para produzir um lote concede autorização ao lote descrito sem confirmação repetida por página.

Faça checkpoint a cada quatro páginas e em mudança de local/cena/forma/figurino: reconciliar estado, roupa, identidade, numeração e falhas recorrentes. Continue páginas independentes quando outra estiver bloqueada. Não publique candidata rejeitada, salvo decisão excepcional válida e restrita conforme v1.7. Registre estados e evidências da decisão, não somente “aprovado”.

## Versão 1.2 — Recuperação do estado antes de cada lote
Antes da primeira geração, confirme que o manifesto externo acompanha a fonte, o storyboard e os perfis ativos. Para cada personagem, carregue o último estado válido, inclusive quem não aparece há várias páginas ou retorna em outra conversa. Leia as fontes associadas à identidade, roupa e penteado; anote a condição e os elementos que não mudaram. Se fonte essencial não puder ser recuperada, investigue os registros acessíveis e suspenda somente as páginas dependentes quando a lacuna não for resolvida.

A contagem planejada entre 1 e 9 é exata; a planta geométrica é referência artística, não especificação numérica inflexível. A ferramenta não pode criar/fundir quadros, restaurar visual padrão ou escolher referência mais recente por preferência estética. Aprove variações geométricas sem consequência material; confronte identidade e estado com perfil ativo e referências vigentes.

## Checkpoints da versão 1.2
Mantenha o checkpoint a cada quatro páginas e acrescente: início de capítulo/lote; retorno de personagem ausente; mudança de ambiente, figurino ou penteado; transformação; passagem de tempo; encerramento de combate; e início/retorno de flashback. Reconcilie perfil e transições com o manifesto e a fonte narrativa; não use somente a página imediatamente anterior. Registre o resultado sem pedir nova autorização por página.

## Direção e checkpoint de sequência — v1.3
Antes da geração, reconcilie a intenção/hierarquia, planta e painel dominante com o storyboard. Execute contagem/ordem exatas, inclusive splash page de um painel; refine somente acabamento compatível. A cada quatro páginas e em transição, revise sequência, repetição funcional, continuidade de estado e perfil visual contra as fontes ativas; não use o layout anterior como molde. Anote planejado/observado, desvios e limitações reais no manifesto. Consulte [[Protocolo de Produção/13 - Direção Artística, Ritmo e Composição Narrativa]].

## PGG v1.5 por página
Antes de cada chamada, valide o JSON e o fingerprint do pedido/referências; qualquer edição posterior exige nova execução. BLOQUEADO impede operacionalmente a página. Depois, valide visualmente pessoa, figurino, estado, contagem, texto, leitura e continuidade; registre tentativas e limites observáveis no GTL. Geometria só bloqueia se gerar consequência material. Fonte: [[Protocolo de Produção/15 - Identidade Visual e Confiabilidade Operacional]] e [[Protocolo de Produção/17 - Aprovação Artística e Economia de Gerações v1.5]].

## Gate de três estados v1.6
`STRUCTURAL_READY` confirma o pacote; `OPERATIONAL_READY` confirma ASL aprovado e rota de entrega de referências essenciais; `PAGE_READY` exige ambos e autorização explícita cobrindo a página. Somente `PAGE_READY=true` libera operacionalmente uma chamada. Revalide se prompt, anexo, hash, ferramenta, modo ou escopo mudarem. Depois da geração, registre anexos efetivos, prompt transmitido, recibos disponíveis, inspeção técnica/artística e aprovação autoral em campos separados.

## Execução autônoma de lote v1.7
Leia [[Protocolo de Produção/22 - Produção Autônoma, Soberania Autoral e Publicação v1.7]]. Uma autorização explícita de lote cobre geração, revisão, correções dentro do orçamento e publicação de cada página conforme enumerada; não peça aprovação página a página. Trabalhe sequencialmente a partir do próximo número real, confirme publicação e integridade antes de usar uma página como continuidade e retome somente a partir de eventos/hash correspondentes. Cada correção material precisa de diagnóstico e estratégia específica. Sem plano, após limite ou diante de bloqueio insolúvel, pare a página e relate; não ultrapasse o orçamento.

Depois da inspeção visual completa, mantenha estados estruturais/operacionais, técnicos, artísticos, autorização de lote, decisão autoral, elegibilidade e salvamento oficial separados. Publicação padrão não significa aprovação autoral individual. Uma exceção depende de decisão autoral vinculada à candidata/hash e não altera as revisões nem o cânone. Atualize registros do lote e métricas v1.7 sem reescrever históricos v1.6.
