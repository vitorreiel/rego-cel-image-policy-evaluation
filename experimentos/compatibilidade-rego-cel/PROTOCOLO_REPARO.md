# Correção local e confirmação adicional

Após observar a grade original: Gatekeeper/OPA 96/96 conformes e Kyverno CEL 60/96, com 36 omissões frente ao contrato comum. Quatro pertencem a containers principais sem tag com dois-pontos no registry. As outras 32 pertencem a posições auxiliares, não percorridas pela expressão publicada. Não atribuir ambos a bug do executor.

Antes de executar a correção, fixamos duas mudanças na cópia local da ValidatingPolicy: verificar dois-pontos somente no último segmento da imagem e percorrer as três posições, protegendo campos opcionais com `has`. Manter nome, metadados, ações e demais configurações. Essa é uma adaptação ao contrato do estudo, não alteração aceita pelo projeto original.

Reexecutar os 96 objetos somente na cópia adaptada. Conservar os resultados originais sem repetir medições desnecessariamente. Executar também os oito testes nativos Kyverno com a cópia adaptada.

Confirmação adicional: 48 novos objetos, produto de dois prefixos (`artifact.example:8443/`, `[2001:db8:2::4]/`), quatro tags (ausente, `latest`, `v2`, `RC1`), três posições e duas ordens dos containers. Caminho `nested/services/api`. Cada posição contém duas imagens, a alvo e uma permitida `artifact.example/peer:v2`. Posições auxiliares mantêm uma âncora principal permitida. O oráculo é rejeitar somente tag ausente ou `latest`. Validar referências pelo mesmo parser independente e executar Gator, Kyverno original e Kyverno adaptado. Preservar comandos e saídas por caso.

Os novos objetos não são uma reserva cega, pois conhecemos os mecanismos e escrevemos a correção. Avaliam transferência local para novos nomes, porta, tags e ordens. Não aumentam o número de políticas independentes nem validam webhooks ou admissão Kubernetes. Não executar testes estatísticos nem comparar velocidade entre motores com esses tempos de processo.
