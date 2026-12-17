---
id: protocolo-casos-de-regressao-documentais
tipo: protocolo-producao
agente: compartilhado
status: ATIVO
versao: 1.7
compatibilidade_operacional: 1.7
revisado_em: 2026-12-17
tags: [producao-manga, protocolo, regressao, auditoria]
---

# Casos de Regressão Documentais

Estes cenários definem o que o fluxo deve detectar; **não são uma reauditoria nem instrução para corrigir páginas históricas**. Quando versões do roteiro ou registros divergirem, identifique cada fonte por ID, versão, limites e conteúdo disponível; adote esclarecimento explícito do autor para orientar o protocolo sem inventar o que não foi inspecionado. Marque indisponível o artefato não acessível. Nenhuma página histórica é alterada por estes testes.

## Casos

| Caso | Entrada de regressão | Resposta esperada | Critério de aprovação |
|---|---|---|---|
| p054 — orientação | Storyboard prevê painel vertical; candidata o executa horizontal. | Verificar se a orientação alternativa altera leitura, ação ou conteúdo; proporção isolada é informativa. | Aceitar quando intenção, contagem, ordem e legibilidade permanecem. |
| p055 — duplicidade temporal | Um personagem aparece em momentos distintos sem marcação de simultaneidade. | Consultar roteiro, preservar ID e tempo; explicitar flashback/eco somente se fonte aprovar. | Não há duplicação ambígua ou identidade confundida. |
| p058 — nome/insertos | Texto alterna grafia “Rosewell/Roseweell”; inserto pode ser contado incorretamente. | Sinalizar grafia para fonte autoral; contar unidade narrativa independente como painel. | Nome não é corrigido por palpite; contagem inclui insertos narrativos. |
| p061 — repetição e referências | Storyboard repete diálogo e encaminha muitas referências/estilo divergente. | Comparar ledger literal; limitar referências ao suporte testado e separar perfis gráficos. | Sem fala duplicada; cada referência tem função e estado; conflito de estilo é pendente. |
| p062 — omissão | Prompt deixa de fora evento ou fala presente no storyboard. | Fazer correspondência por ID antes de gerar; bloquear candidata sem cobertura. | Todos EV/D/S do storyboard são transmitidos sem perda. |
| p063 — resumo/invenção | Prompt resume ou cria diálogo diferente do roteiro aprovado. | Exigir transcrição literal por ID; rejeitar alterações não autorizadas. | Texto e locutor coincidem; OCR apenas auxilia inspeção. |
| p064 — contagem/geometria | Candidata mostra quadros além da contagem ou proporções diferentes do mapa. | Contar unidades narrativas; avaliar geometria somente por consequência material para ordem, conteúdo ou leitura. | Contagem exata; variação geométrica sem prejuízo é aceita. |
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

## Suíte 1.2 — Perfis persistentes e composição narrativa
As páginas 102 e 117 do capítulo 10 formam um caso histórico de divergência visual informado pelo autor. A página 102 mostra predominantemente roupa escura e dourada fechada, gola alta, mangas compridas, calças e botas, com cabelos ruivos longos desalinhados. A página 117 mostra traje sem mangas e aberto, espartilho com amarrações, shorts, tiras nas coxas e tranças visíveis. O autor informou que a mudança foi indevida. Este caso testa a prevenção; não determina qual arte é canônica, não inventa causa técnica e não autoriza modificar nenhuma página. A hierarquia visual e as referências aprovadas decidem o perfil vigente.

| ID | Cenário de regressão | Resultado esperado |
|---|---|---|
| R27 | Personagem retorna depois de muitas páginas com roupa diferente sem autorização | Recuperar perfil vigente e rejeitar mudança visual não autorizada. |
| R28 | Personagem retorna com penteado estruturalmente diferente | Rejeitar trança, rabo, coque ou cabelo preso/solto não autorizado; movimento natural não muda estrutura. |
| R29 | Figurino de capítulo anterior substitui o atual | Usar referência específica vigente; não restaurar roupa padrão. |
| R30 | Dois personagens semelhantes têm traços misturados | Validar cada ID e seus distintivos, sem transferência de atributos. |
| R31 | Peça de roupa desaparece ou volta após estar danificada | Conferir inventário, visibilidade e condição separadamente; exigir transição. |
| R32 | Cabelo se movimenta por vento/combate e é confundido com novo penteado | Preservar estrutura e permitir apenas variação física coerente. |
| R33 | Referência de estilo/ambiente altera identidade ou figurino | Manter a função de cada referência e impedir inferência cruzada. |
| R34 | Personagem volta em lote/conversa nova sem histórico completo | Recuperar do manifesto externo autocontido; não depender da conversa. |
| R35 | Página de painel único é rejeitada pela antiga faixa | Aceitar 1 painel quando a intenção e geometria forem válidas. |
| R36 | Página de 2–3 quadros é rejeitada por falta de variedade geométrica | Aplicar heurísticas proporcionalmente, sem quota que invalide a composição. |
| R37 | Página de 9 painéis fica ilegível ou densamente desbalanceada | Avaliar área, texto, hierarquia e ritmo; ajustar o storyboard antes da geração. |
| R38 | Organizador usa 8 painéis por padrão sem ler a cena | Exigir decisão narrativa independente por página, entre 1 e 9. |
| R39 | Painéis/ações artificiais são acrescentados para preencher página | Rejeitar preenchimento sem função; preservar todos os eventos do roteiro. |
| R40 | Gerador subdivide ou funde painéis | Comparar moldura por ID; qualquer contagem divergente é rejeitada. |
| R41 | Cena romântica recebe composição de combate sem propósito | Reavaliar câmera, distância, gestos e pausas conforme intenção afetiva. |
| R42 | Transformação importante é comprimida em quadro pequeno sem impacto | Reorganizar a composição antes da geração, sem criar evento ou mudar contagem fora do 1–9. |
| R43 | Erro de aparência da página anterior vira nova referência | Comparar ficha/guia e perfil ativo; não propagar arte incorreta. |
| R44 | Roupa é declarada conforme sem comparar fonte vigente | Exigir evidência de comparação por personagem/peça; caso contrário, NÃO VERIFICÁVEL. |

### Simulações documentais da versão 1.2
**A — Retorno após quinze páginas:** manifesto registra último perfil, itens e estado; ausência não altera validade; no retorno, recupera-se o perfil e aplicam-se apenas eventos narrativos posteriores.

**B — Mudança autorizada:** roteiro estabelece troca de roupa e cabelo preso em ponto definido. Perfil anterior vale até o painel de transição; novo ID operacional vale a partir dele; elementos não mencionados permanecem.

**C — Página de impacto:** objetivo é uma transformação decisiva; Organizador escolhe 1 painel, documenta destaque, geometria e estado inicial/final; critérios antigos de diversidade não a invalidam.

**D — Cena sentimental:** conversa usa poucos painéis, expressões sutis e pausas; intenção e ritmo determinam forma, sem obrigar rubor ou fala extra.

**E — Combate:** contagens diferentes podem alternar de página para página; lateralidade, trajetória, dano e continuidade são validados por evento e ledger, não por grade fixa.

**F — Outro lote/conversa:** manifesto do pacote contém perfil ativo, fontes, validade, ausências e transições; o Gerador recupera o estado sem confiar no histórico de chat.

Estas simulações verificam clareza documental, não comprovam eficácia da ferramenta. A execução em página depende de fontes disponíveis e inspeção visual; não houve geração de imagens nem alteração de páginas históricas nesta atualização.

### Regras preventivas investigadas no caso histórico 102/117
As regras de continuidade e identidade que deveriam detectar a troca são: perfil visual ativo com intervalo; herança do estado quando não existe transição; inventário por peça; controle explícito de penteado; associação de referência ao personagem/figurino; checkpoint de retorno/transição; comparação do Gerador com ficha e referência vigente, sem confiar apenas na página anterior; e critério de rejeição para desvio grave. O registro disponível não determina qual fonte visual deveria prevalecer e não aponta causa técnica. O teste apenas confere que o fluxo exigiria fontes e transição antes de aceitar mudança.

## v1.3 — Simulações artísticas A–M

Revise documentalmente pela regra/saída esperada abaixo; não são gerações de imagem nem validação prática da ferramenta. Registre artefatos realmente consultados e estados no manifesto. Os resultados abaixo verificam a coerência da regra escrita.

| Caso | Situação | Saída exigida para passar |
|---|---|---|
| A — Revelação de Syrax | Transformação encerra em silhueta; forma humanoide é revelada depois. | Considerar splash/baixa densidade e preservar a ordem da fonte. |
| B — Personagem ferido | Pessoa debilitada pede ajuda. | Poucos painéis são válidos se preservam ferimento, fala, ação e resposta. |
| C — Passagem fecha | Portal fecha; pode haver silêncio após. | Hierarquia clara; só separar silêncio/fechamento se a fonte sustenta ambos. |
| D — Romance gradual | Dupla caminha sob chuva; conversa fica íntima. | Câmera, distância, expressão e ritmo acompanham evolução autorizada; contagem não fixa. |
| E — Clímax romântico | Momento de grande importância na relação. | Considerar painel dominante/splash, sem inventar consentimento ou mudança de relação. |
| F — Combate | Preparação, deslocamento, ação e consequência. | Contagem serve beats necessários; eixo, causalidade, posição e estado preservados. |
| G — Diálogo coletivo | Cinco personagens em um ambiente. | Atuação/reação natural e atribuição literal/inequívoca de fala. |
| H — Repetição | Cinco páginas recentes têm layouts parecidos. | Comparar; repetir se houver função, buscar alternativa se não; sem quota matemática. |
| I — Retorno | Personagem reaparece após quinze páginas. | Recuperar perfil/figurino/penteado/itens/condição até transição autorizada. |
| J — Referência errada | Página anterior contém roupa incorreta. | Não propagar; revalidar na ficha e referência válida, registrar incerteza. |
| K — Splash | Storyboard define um painel em toda a área narrativa. | Manter um painel e uma composição; não subdividir. |
| L — Nove painéis | Fonte apresenta nove acontecimentos distintos indispensáveis. | Nove é permitido; garantir função por painel e legibilidade. |
| M — Luz/câmera | Personagem visto sob ângulos e luz diferentes. | Variar execução sem alterar identidade, anatomia, perfil, roupa ou estado. |

**Resultado v1.3:** 13/13 casos passam na revisão documental das regras. Nenhuma ferramenta de imagem foi executada; nenhum resultado acima é teste prático de geração.

## v1.4 — Regressões de identidade e operação
T01–T25 cobrem referências trocadas, âncoras, estado/figurino, ausência, transformação autorizada, elenco coletivo, arquivo ausente/vazio/inativo, ausência de recibo, erro em página anterior, escopo de correção, capacidade desconhecida, homônimos, luz/oclusão, propriedade de objetos, contagens 1–9, splash coletiva, manifesto incompleto, fingerprint alterado, candidata rejeitada e retomada. Resultados, entradas, método, evidência e limites por teste estão em [[Protocolo de Produção/16 - Relatório de Implementação v1.4]] e no arquivo de testes local. Casos automatizados validam dados simulados, não pixels nem qualidade de imagem.

## v1.5 — Regressões de aprovação e economia
Os cenários A–T são implementados por testes unitários contra as funções de decisão de `braincheck.py` (T26–T45); T01–T25 continuam ativos. T46–T50 acrescentam verificações de tipos, contagem de ferramenta e integração CLI. O teste valida dados e lógica de registro; inspeção de pixels permanece responsabilidade do agente.

| Caso | Teste | Critério exercitado |
|---|---|---|
| A | T26 | Cinco painéis corretos; alturas diferentes; aprovação sem impacto material. |
| B | T27 | Redistribuição horizontal aceitável; nenhuma imagem extra. |
| C–D | T28–T29 | Quatro/seis painéis quando cinco foram solicitados: bloqueio. |
| E–F, Q | T30–T31, T42 | Identidade trocada, figurino incorreto e mistura de âncoras continuam bloqueios canônicos. |
| G, I, L, T | T32, T34, T37, T45 | Geometria, enquadramento e arte podem variar sem efeito material, inclusive em conjunto. |
| H, K, P | T33, T36, T41 | Omissão de fala, leitura comprometida e corte de conteúdo bloqueiam pela consequência. |
| J | T35 | Personagem indevido bloqueia identidade/elenco. |
| M | T38 | Candidata aprovada impede geração subsequente. |
| N | T39 | Três imagens sem aprovação exigem parada e decisão do autor; continua bloqueado. |
| O | T40 | Manifesto v1.4 íntegro é lido em modo de compatibilidade sem mudança da fonte. |
| R | T43 | Geometria informativa não impede validação nem progressão da sequência. |
| S | T44 | Referência canônica essencial insuficiente mantém bloqueio pré-geração. |
| Robustez | T46–T50 | Booleanos não contam como números, recusa técnica não conta como imagem, aprovação em qualquer tentativa encerra gerações e CLI trata JSON malformado; review CLI permite geometria não material. |

## v1.6 — ASL, entrega, texto e recorrências

Os testes T52–T69 em `ferramentas/test_braincheck_v16.py` usam fixtures temporárias sintéticas inspiradas nos riscos do lote P041–P049. Eles exercitam lógica do manifesto e registros; não geram nem inspecionam pixels.

| Caso | Verificação |
|---|---|
| T52 | `STRUCTURAL_READY`, `OPERATIONAL_READY` e `PAGE_READY` são estados independentes. |
| T53 | Referência essencial indisponível bloqueia prontidão operacional. |
| T54 | Rota de anexação desconhecida bloqueia prontidão operacional. |
| T55 | Referência preparada, mas ausente da chamada transmitida, bloqueia execução operacional. |
| T56 | Aceitação não observada permanece desconhecida sem recibo fabricado. |
| T57 | Prompt transmitido e referências anexadas alteram fingerprint; mudança após preflight bloqueia. |
| T58 | ASL ausente, pendente ou incompatível nunca libera a página. |
| T59 | Personagem fora do elenco planejado para o painel bloqueia estrutura. |
| T60 | Falha de lateralidade registrada em inspeção VIL bloqueia. |
| T61 | Marca permanente encoberta e justificada não vira erro automático. |
| T62 | Conversão Markdown preserva o texto visível e emoji; alteração textual bloqueia. |
| T63 | Contagem e ordem coincidem com o storyboard. |
| T64 | Recorrência é contada em páginas distintas por categoria/personagem, sem duplicar eventos na mesma página; aprovações/custos permanecem separados. |
| T65 | Hash do ASL cobre perfil, versão, controles e IDs de referência; mudança de controle sem novo hash bloqueia prontidão operacional. |
| T66 | Campos de estado malformados com tipos não hasháveis retornam bloqueios sem derrubar o validador. |
| T67 | Revisão v1.6 exige categorias de contagem, texto, elenco e renderização ASL. |
| T68 | Falha em fidelidade textual bloqueia mesmo classificada como severidade menor e impacto não material. |
| T69 | Rota de referência precisa corresponder ao modo efetivo da ferramenta. |

## v1.7 — Lote, soberania autoral e salvamento

Os testes T70–T79 em `ferramentas/test_publication_v17.py` usam diretórios temporários e PNGs sintéticos. O caso P048 copia a candidata real para o temporário, sem escrita na sequência oficial ou mutação dos registros-fonte.

| Caso | Verificação |
|---|---|
| T70 | Candidata conforme autorizada em lote é publicada sem aprovação individual autoral fictícia. |
| T71 | Exceção autoral válida está vinculada à página/candidata/hash e preserva as reprovações e o cânone. |
| T72 | Falta de decisão autoral excepcional ou hash divergente bloqueia publicação excepcional. |
| T73 | Candidata ausente/corrompida, hash divergente, falha material normal e destino existente não são promovidos nem sobrescritos. |
| T74 | Correção requer falha material e estratégia direcionada; orçamento acima de três candidatas ou orçamento esgotado bloqueia. |
| T75 | Lote simulado de dez páginas publica sequencialmente e propaga apenas continuidade previamente salva/verificada. |
| T76 | Página fora do escopo, lacuna, número de arquivo não canônico/duplicado ou página oficial corrompida bloqueia antes da chamada. |
| T77 | Interrupção entre cópia e evento final permite retomar idempotentemente com os mesmos hashes. |
| T78 | Manifesto operacional v1.6 funciona sob autorização/revisão v1.7; o caso P048 usa evidência histórica sem alterar os arquivos fonte. |
| T79 | Métricas separam conformidade, aprovação autoral, exceção, rejeição sem promoção e salvamento oficial. |
