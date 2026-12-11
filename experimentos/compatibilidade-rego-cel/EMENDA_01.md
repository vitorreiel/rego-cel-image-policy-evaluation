# Emenda de localização, antes da campanha

Em 15/10/2026, o destino do guia de migração para `best-practices/disallow-latest-tag/` retornou HTTP 404. Na revisão fixada do repositório Kyverno, a política disponível com esse propósito está em `best-practices-vpol/disallow-latest-tag/`, como ValidatingPolicy CEL. Avaliar essa versão atual, preservando sua implementação e testes. Não afirmar que ela é a implementação histórica apontada pelo link quebrado ou uma tradução certificada de Gatekeeper.

A inspeção dos arquivos ocorreu antes da execução e mostrou o acesso a `spec.containers` e a checagem textual de dois-pontos na versão CEL. A avaliação não é cega para esses mecanismos. A grade de 96 entradas, os oráculos e os três casos de qualificação do protocolo permanecem inalterados. A conclusão deve distinguir escopo de containers auxiliares e interpretação de tags em containers principais.

O material baixado incluiu os tarballs completos dos dois repositórios para localizar dependências dos testes. O artefato distribui somente as políticas, bibliotecas, testes correspondentes e licenças, com SHA de origem.
