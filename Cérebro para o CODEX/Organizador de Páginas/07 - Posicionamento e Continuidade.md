---
id: protocolo-07-posicionamento-e-continuidade
tipo: protocolo-producao
agente: organizador-de-paginas
status: ATIVO
versao: 1.6
compatibilidade_operacional: 1.6
revisado_em: 2026-12-17
tags: [producao-manga, protocolo, organizador]
---

# Posicionamento e Continuidade

Mapeie pontos fixos, eixo, lados, distância, profundidade e movimento. Por quadro: localização visual, orientação corporal, direção do movimento, quem vê quem, mãos ocupadas, objetos e quem entra/sai por qual borda. Diferencie lado da imagem de lado anatômico.

Registre estado inicial e deltas autorizados de posição, forma, roupa, objetos, dano, efeitos e ambiente. A ação seguinte parte do estado anterior salvo transição explícita. Verifique eixo de 180°, perspectiva, escala, mão/arma e contatos. Não duplique para indicar simultaneidade sem roteiro e marcação temporal clara. Feche com estados finais e ponte seguinte. Estado de produção não atualiza o Cérebro.

## Versão 1.1 — Estado e lateralidade
Mapa global: pontos fixos; posição física; distância relativa; profundidade; orientação do corpo/rosto/olhos; eixo; direção de câmera e movimento; personagens fora de quadro; objetos e mãos ocupados. Distingua direita/esquerda anatômica de direita/esquerda da imagem. Evite medidas absolutas sem fonte; relações como “ao alcance do braço” são válidas.

Por painel, registre estado de entrada → ação → alteração autorizada → estado de saída → elementos que permanecem/proibidos. Sem transição explícita, o painel herda o estado anterior. Mantenha frentes simultâneas em mapas separados e alinhe o tempo. Feche a página com estado final transferível para a próxima.

## Versão 1.2 — Ausência e retorno
O estado visual e espacial persiste para além da aparição imediatamente anterior. No manifesto externo, marque cada personagem como visível, fora do enquadramento, fora da cena, temporariamente ausente ou retornando. Se ficar ausente por muitas páginas, lotes ou conversas, carregue o último perfil visual válido e aplique somente eventos posteriores confirmados. Ausência não autoriza troca de roupa/penteado, remoção de acessórios, recuperação de ferimento, restauração de roupa danificada ou alteração de forma/arma.

Cada mudança deve identificar evento e fonte, painel/página da transição, estado anterior, mudança autorizada, novo estado e elementos que permanecem. Se não for possível recuperar uma fonte essencial, investigue os registros disponíveis e marque a parte afetada pendente; não use lembrança de conversa como única memória.

## Estados estruturados v1.4
Por painel, registre entrada, posição, ação, estado e saída; objetos têm ID, proprietário, estado e localização. Mudança exige evento narrativo e fonte autorizadora. Ausência não encerra estado. O JSON externo é validado pelo PGG descrito em [[Protocolo de Produção/15 - Identidade Visual e Confiabilidade Operacional]].

## Continuidade v1.6
Declare `expected_cast_ids` em cada painel e `reading_order` igual à sequência aprovada de IDs. Registre lado anatômico e lado projetado na página em campos distintos; ferimento persistente mantém o lado canônico em todos os ângulos. Visibilidade é independente de presença e condição. Característica encoberta recebe justificativa de roupa/enquadramento, sem ser classificada como ausente.
