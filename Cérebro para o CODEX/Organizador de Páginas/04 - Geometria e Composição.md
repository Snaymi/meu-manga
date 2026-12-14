---
id: protocolo-04-geometria-e-composicao
tipo: protocolo-producao
agente: organizador-de-paginas
status: ATIVO
versao: 1.2
revisado_em: 2026-12-11
tags: [producao-manga, protocolo, organizador]
---

# Geometria e Composição

Todo storyboard dá mapa mensurável. Declare proporção, área útil, margens, gutters e áreas reservadas. Coordenadas X/Y/W/H normalizadas 0–1000 da área útil, origem no alto à esquerda; retângulos ou lista ordenada de vértices para polígonos. Por painel: ID, ordem, posição, dimensões, formato, função e sobreposições autorizadas. Gerador não redesenha o layout.

Indique espaço de fala e mantenha rostos, mãos, pistas e ação livres. Teste leitura, colisão, lacuna, escala física e acesso ao cabeçalho/rodapé. Ordem assimétrica exige sequência explícita. Use métricas de variedade apenas como heurísticas para melhorar a leitura quando a quantidade e a cena permitirem. Não imponha quantidade mínima de painéis verticais/não horizontais nem variedade interna como critério de aprovação. Uma página de um painel não precisa de diversidade; dois painéis horizontais grandes podem ser corretos. Não rejeite composições válidas de 1–3 quadros.

## Versão 1.1 — Escolha e validação
Escolha dimensões após definir a hierarquia narrativa. Registre X/Y/W/H em coordenadas normalizadas da página com origem no alto à esquerda, área útil, proporção física, margens, gutters, áreas de texto e ordem explícita. Valide limites, polígonos, sobreposições, vazios acidentais, leitura e compatibilidade entre forma descrita e coordenadas. Coordenadas textuais não garantem que a ferramenta as respeite; compare a saída real por painel.

Exemplo é referência, não molde. O mapa precisa comunicar a importância relativa de revelação, reação, impacto e consequência. Se o Gerador recomendar adaptação por limitação visual, avalie antes da geração; preservam-se quantidade, ordem, acontecimentos, fala e intenção. Não “corrija” uma divergência após a geração apenas para fazê-la parecer conforme.
### Escala relativa
Quando roteiro estabelecer dimensões/peso, mantenha progressão e consequências na ordem indicada. Compare objeto com personagem, terreno, sombra e perspectiva; não antecipe rachaduras, afundamento ou impacto. Se não houver medidas canônicas, use proporção visual sem inventar números. Geometria deve ser validada na área útil física, não apenas pela razão de coordenadas normalizadas.