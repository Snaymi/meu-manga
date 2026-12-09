---
id: protocolo-17-correcoes-e-regeneracao
tipo: protocolo-producao
agente: gerador-de-paginas
status: ATIVO
versao: 1.1
revisado_em: 2026-12-08
tags: [producao-manga, protocolo, gerador]
---

# Correções e Regeneração

Faça uma correção por vez quando possível; preserve storyboard, IDs e versão. Registre defeito, painel, instrução de correção e resultado. Não remova painel, fala ou evento para melhorar estética. Revalide a página inteira após correção local porque identidade/continuidade podem mudar.

Limite operacional inicial: uma geração candidata e até duas tentativas de correção por página. Não é promessa de qualidade. Se persistir falha crítica/grave, pare, preserve candidata fora da sequência final, relate e proponha alternativa. Correções adicionais, método diferente ou alteração de direção requerem decisão/autorização do autor. Não faça ciclo ilimitado.

## Versão 1.1 — Recuperação no lote
Depois de correção, revalidar a página inteira e o ledger da página seguinte antes de continuar dependências. Se uma página falhar, bloquear páginas que dependem do estado alterado; páginas independentes podem prosseguir dentro do lote autorizado. Checkpoint a cada quatro páginas e em transições importantes. Não exceder duas correções sem autorização diferente; não salvar a melhor tentativa se ainda houver falha crítica/grave.
