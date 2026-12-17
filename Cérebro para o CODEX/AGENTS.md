---
id: protocolo-agents
tipo: protocolo-producao
agente: compartilhado
status: ATIVO
versao: 1.7
compatibilidade_operacional: 1.7
revisado_em: 2026-12-17
tags: [producao-manga, protocolo, governanca]
---

# Roteamento do Cérebro do Mangá

# Aplicação
Encaminha trabalhos de **Organizador de Páginas** e **Gerador de Páginas** ao [[Protocolo de Produção/00 - Índice do Protocolo]] e às respectivas notas [[Organizador de Páginas/00 - LEITURA OBRIGATÓRIA]] e [[Gerador de Páginas/00 - LEITURA OBRIGATÓRIA]].

## Limite por função
Ao atuar como Organizador ou Gerador, consulte o Cérebro em modo somente leitura. Não altere fichas, cronologia, relações, poderes, segredos, estados canônicos ou imagens. Salve storyboards, manifestos, prompts e páginas em destinos externos autorizados pelo autor.

Uma sessão de manutenção do Cérebro, explicitamente autorizada, é uma função diferente. Ela segue a autorização da tarefa e os AGENTS locais; este arquivo não cancela autorização direta nem substitui instruções de personagens.

## Execução
Estas notas estabelecem política, não bloqueio técnico. Não alegue ACL ou proteção de sistema. Se a ferramenta não puder impor somente leitura, cumpra a regra operacionalmente: não grave no Cérebro em trabalho de storyboard/geração. Consulte regras da personagem/local; relate inconsistências sem inventar cânone. Inicie pela porta de entrada da função.
## Protocolo vigente — versão 1.7
A localização vigente do Cérebro é K:\meu-manga\Cérebro para o CODEX. Caminhos históricos em E: são referências desatualizadas; não altere configurações globais nem diretórios de trabalho.

Para produção, comece pelo índice e pela entrada da função. Leia o núcleo obrigatório e prepare, fora do Cérebro, um manifesto autocontido de perfis visuais ativos, ASL, referências, estados, autorização e validação. Cada personagem conserva o último estado narrativamente válido mesmo quando fica ausente; roupa, penteado, forma, acessórios e condições só mudam mediante transição autorizada. Registre arquivo encontrado, aberto/lido, imagem inspecionada, referência preparada/anexada/transmitida/aceita, regra aplicada e resultado validado como estados distintos.

Cada página pode ter de 1 a 9 painéis narrativos. O Organizador escolhe quantidade e composição depois de interpretar a cena; não há quantidade preferida, quota de formatos ou painéis de preenchimento. A contagem exata passa ao Gerador, que não pode subdividir, fundir ou acrescentar painéis. O ASL rege acabamento editorial e visual; não restringe geometria, enquadramento, perspectiva, pose, câmera, hierarquia ou ritmo. Variações sem impacto material são aceitas.

O Organizador e o Gerador permanecem somente leitura no Cérebro. Manutenção autorizada pelo autor é função separada. Um pedido direto do autor para produzir um capítulo/lote autoriza o conjunto de páginas já organizado e operacionalmente utilizável nesse escopo; pedido de intervalo menor autoriza somente esse intervalo. Isso autoriza geração, revisão, correções limitadas e publicação normal de páginas conformes, sem aprovação individual por página; não equivale a aprovação autoral das imagens. Não exija confirmação repetida por página quando o lote já foi autorizado. Estas regras são política operacional, não bloqueio técnico.

Em lote de páginas, o Gerador publica automaticamente cada página integralmente revisada e conforme, desde que a autorização cubra a página e o destino/sequência estejam corretos. Revisão técnica, revisão artística, autorização de produção, decisão autoral e estado de salvamento são independentes. Use [[Protocolo de Produção/22 - Produção Autônoma, Soberania Autoral e Publicação v1.7]]. Uma exceção só pode vir de decisão explícita do autor vinculada à página, candidata, hash e desvios aceitos; preserve os resultados originais e nunca altere o cânone por causa dela.

## Direção artística v1.6, aplicada na v1.7
Antes de storyboard ou geração, os dois fluxos leem [[Protocolo de Produção/13 - Direção Artística, Ritmo e Composição Narrativa]] e [[Protocolo de Produção/19 - ASL, VIL e Prontidão Operacional v1.6]]. O Organizador decide intenção, ritmo, contagem 1–9, hierarquia, geometria de referência e repetição. ASL não padroniza a geometria. Para o diagnóstico da sequência do Capítulo 11, consulte [[Protocolo de Produção/14 - Auditoria Visual do Capítulo 11]].

## Identidade, aprovação e gate v1.6
Antes de cada página, consulte [[Protocolo de Produção/15 - Identidade Visual e Confiabilidade Operacional]], [[Protocolo de Produção/17 - Aprovação Artística e Economia de Gerações v1.5]] e [[Protocolo de Produção/19 - ASL, VIL e Prontidão Operacional v1.6]]. Associe personagem/perfil/referências por ID e use o manifesto JSON externo v1.6. Rode `braincheck.py validate` antes da chamada e só prossiga quando `PAGE_READY=true`; um gate operacional desconhecido ou bloqueado impede a chamada. Registre prompt transmitido e cada referência preparada, anexada, transmitida e aceita somente com evidência. Rode `braincheck.py review` depois de inspecionar visualmente a candidata; revisão técnica, revisão artística e aprovação autoral têm estados separados. A sequência é consultada pelo comando `sequence`; nunca fixe o número seguinte nem sobrescreva arquivos. Relatório: [[Protocolo de Produção/20 - Relatório de Implementação v1.6]].

Para lote e salvamento, aplique [[Protocolo de Produção/22 - Produção Autônoma, Soberania Autoral e Publicação v1.7]]. O CODEX Gerador coordena as etapas com suas ferramentas nativas, utilitários disponíveis e inspeção visual. `batch.py` é um coordenador Python opcional para integrações que forneçam callbacks reais; não existe adaptador MCP implementado nem se deve inventar um. `publication.py` valida e promove sem sobrescrita quando a candidata já está num caminho local comprovado. Antes de iniciar um lote real, confirme por ferramenta/modo/sessão como uma imagem retornada chega a um arquivo local íntegro; não peça ao autor comandos intermediários ou transferência manual. Se a ferramenta não oferecer caminho de persistência suportado, pare e relate a limitação. Uma aprovação padrão do lote não deve ser registrada como aprovação autoral individual. Métricas v1.7 permanecem separadas das históricas: [[Protocolo de Produção/24 - Métricas de Produção v1.7]]. Evidências: [[Protocolo de Produção/23 - Relatório de Implementação v1.7]].
