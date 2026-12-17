---
id: protocolo-00-leitura-obrigatoria
tipo: protocolo-producao
agente: gerador-de-paginas
status: ATIVO
versao: 1.7
compatibilidade_operacional: 1.7
revisado_em: 2026-12-17
tags: [producao-manga, protocolo, gerador]
---

# Gerador de Páginas — Entrada Obrigatória

Em toda tarefa, releia esta entrada e [[Protocolo de Produção/00 - Índice do Protocolo]]. Leia [[Protocolo de Produção/01 - Responsabilidades e Permissões]], [[Protocolo de Produção/02 - Hierarquia Canônica]], [[Protocolo de Produção/03 - Consulta e Referências]], [[Protocolo de Produção/04 - Contrato de Comunicação]], [[Protocolo de Produção/05 - Continuidade e Estados]], [[Protocolo de Produção/06 - Padrão de Numeração]], [[Protocolo de Produção/07 - Identidade Gráfica]], [[Protocolo de Produção/08 - Tratamento de Inconsistências]] e [[Protocolo de Produção/09 - Glossário e Critérios de Contagem]]. Consulte módulos temáticos pertinentes a cada página.

Confirme storyboard/versão/estado aprovado, trecho e página, elenco/IDs, referências e função de cada uma, sequência real, perfil visual e limitações da ferramenta. Trabalhe só em saídas autorizadas fora do Cérebro. Não altere storyboard, elenco, roupa, contagem, ordem, eventos, texto ou estado; adapte composição e geometria quando necessário para leitura/narrativa sem consequência material. Se instrução essencial estiver ausente ou conflitante, reporte e pare só a parte afetada.

Produza uma candidata e revise painel por painel. Não chame a geração de aprovação autoral. Após revisão completa, publique automaticamente páginas conformes cobertas pelo lote autorizado; uma candidata materialmente rejeitada só pode ser publicada por decisão excepcional específica do autor segundo v1.7. Preencha manifesto e informe limitações/pendências.

## Versão 1.1 — Matriz de leitura e autorização
Núcleo obrigatório por tarefa: permissões (Protocolo/01), hierarquia/fonte (02–03), contrato (04), continuidade (05), numeração (06), perfil gráfico (07), inconsistências (08), contagem (09), manifesto (11), modelo de storyboard (Organizador/17), recebimento (02), critérios de rejeição (16) e fichas visuais/AGENTS locais dos personagens e locais presentes. Validação painel a painel (15) é obrigatória em toda página candidata. Módulos de roupa, anatomia, composição, magia, texto e ambiente são condicionais ao conteúdo; limitações (19) e exemplos são consulta. Registre arquivos realmente lidos e regras aplicadas; localização não equivale a leitura.

Estados e autorização seguem Protocolo/04. Pedido direto do autor para gerar o storyboard/lote autoriza o escopo solicitado, mesmo que storyboard tenha sido anteriormente rascunho. Não peça autorização repetida por página. Confirme fonte, versão e requisitos; bloqueie somente parte com contradição essencial. Produção continua somente leitura dentro do Cérebro. A autorização não aprova a imagem final.

## Versão 1.2 — Perfil visual e contagem
Antes de produzir, carregue o manifesto visual operacional do capítulo/lote. Confirme o ID do perfil ativo, identidade, figurino, penteado, forma, itens, condições, validade e fontes por personagem; inclua quem está fora do quadro ou pode retornar. Ausência não limpa o perfil. Compare a última aparição válida, as transições autorizadas e as referências atuais.

O storyboard pode conter de 1 a 9 painéis. Preserve exatamente a contagem, a ordem e o conteúdo; não acrescente, funda ou subdivida. A geometria é referência compositiva e pode variar sem impacto material; não regenere por medidas ou proporções. Valide roupa e penteado contra o perfil e as fontes aprovadas, não apenas contra a página anterior. Registre evidências por personagem, peça e painel. Consulte [[Protocolo de Produção/17 - Aprovação Artística e Economia de Gerações v1.5]].

## Versão 1.3 — Execução artística controlada
 Leia [[Protocolo de Produção/13 - Direção Artística, Ritmo e Composição Narrativa]] e o storyboard vigente. Preserve exatamente quantidade/ordem de painéis, identidade, estado e narrativa; trate geometria, proporções e hierarquia espacial como referências, adaptáveis sem impacto material. Splash de um painel não pode ser dividida. Refine acabamento, luz compatível, profundidade e atuação sem mudar cânone ou conteúdo. Registre o observado e limites reais da ferramenta.

## Aplicação operacional v1.6
Leia [[Protocolo de Produção/15 - Identidade Visual e Confiabilidade Operacional]], [[Protocolo de Produção/17 - Aprovação Artística e Economia de Gerações v1.5]] e [[Protocolo de Produção/19 - ASL, VIL e Prontidão Operacional v1.6]]. Carregue manifesto JSON v1.6 por página e só inicie chamada com `PAGE_READY=true` e fingerprint atual. Inspecione a candidata, registre VIL por requisito/personagem/painel e `page_review`, rode `braincheck.py review` e mantenha revisão técnica, artística e aprovação autoral separadas. ASL precisa de aprovação autoral; não restringe geometria ou composição. Registre por referência preparada/anexada/transmitida/aceita somente o estado com evidência. O validador lê registros; não inspeciona pixels nem impõe bloqueio técnico à ferramenta.

## Lote, correção e salvamento v1.7
Leia também [[Protocolo de Produção/22 - Produção Autônoma, Soberania Autoral e Publicação v1.7]]. Um pedido explícito de lote autoriza o Gerador a concluir sequencialmente as páginas enumeradas, revisar e corrigir dentro do limite vigente e publicar automaticamente as conformes. A aprovação autoral individual não é exigida para uma página conforme e jamais deve ser simulada. Verifique hash, PNG integral, continuidade, sequência e inexistência de destino antes da publicação. A decisão excepcional do autor é específica à candidata e preserva qualquer reprovação técnica/artística. Registre métricas em trilha v1.7 separada da história.
