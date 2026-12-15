# Kitty 5.8.3 — arquivos de textura e malha nos VFX

## Problema corrigido

Os snapshots VFX preservavam estruturas e IDs, mas os botões manuais não acionavam a aquisição dos arquivos externos de imagem e malha. Uma montagem fora da experiência podia ficar sem essas dependências. A release liga o resolvedor ao fluxo VFX existente, preserva os IDs originais e grava um índice de arquivos associados a cada objeto/propriedade.

## Alterações

- **VFX, ALL e AUTO** usam coleta em duas fases: snapshots verificados primeiro; transferências de mídia depois. Isso evita acrescentar espera de rede entre a captura de efeitos temporários.
- `media_manifest.json` liga bundle, `nodeKey`, propriedade, ID original e caminho relativo. Bundles grandes apontam para o índice real em chunks.
- Imagens suportadas ficam em `assets/images/`. FileMesh bruto e OBJ derivados ficam em `assets/meshes/`. Recibos em `assets/records/` permitem retomar arquivos mais recentes que o último checkpoint.
- Deduplicação por tipo/ID, cache relido antes de HTTP, cópia verificada dentro de cada lote, limites e cancelamento explícitos. O AUTO reutiliza o cache também nas referências independentes, evitando uma segunda transferência do mesmo asset após processar o VFX.
- Acesso opcional pelo endpoint oficial Open Cloud, usando `mediaApiKey` fornecida localmente como argumento da chamada do loader. A chave não entra em UI, arquivos, cache ou relatórios. Um 401 bloqueia novas aquisições de mídia naquela sessão e mantém o uso do cache; 403 continua sendo tratado por asset.
- Uma referência Decal pode ser resolvida para sua imagem por XML estático limitado. O código não executa conteúdo do asset. A origem estrutural é diferenciada de um tipo confirmado pela API.
- FileMesh 1.00, 1.01, 2.00, 3.00, 3.01, 4.00 e 4.01 podem produzir OBJ estático com posições, normais, UVs e triângulos LOD0. O arquivo bruto continua preservado. Versões 5/6/7 não têm conversão nesta release.
- Snapshots parciais conservam a `rootKey` se a raiz já havia sido capturada antes de um limite ou erro posterior.
- O AUTO exige um bundle efetivamente salvo para confirmar a tarefa VFX; salvar somente o manifesto de mídia não conta como sucesso. Os resultados de AUTO/ALL conservam contadores e a razão de pendências.

## Uso

Execute o [loader](loader.lua) e use **EXPORT → VFX** ou **ALL**, mantendo a pasta exportada completa. Os comandos e a configuração de autenticação estão no [README](README.md). AUTO continua desligado inicialmente. Animações, SFX, modelos, place, explorador e controles existentes são preservados.

A autenticação é necessária para grande parte dos downloads externos, conforme o [FAQ oficial do Roblox](https://devforum.roblox.com/t/creator-action-required-new-asset-delivery-api-endpoints-for-community-tools/3574403?page=5). A chave não torna acessível um asset para o qual a conta não tem permissão.

## Como interpretar o resultado

`stored=true` e `readbackVerified=true` indicam bytes gravados e relidos. `assets[].derivative` descreve o OBJ separado do bruto, com contagens, omissões e `engineValidated=false`. `auth_required`, falhas, referências sem arquivo e limites permanecem visíveis; não são convertidos em sucesso por existir um ID.

`summary.complete` no manifesto de mídia indica armazenamento das imagens e malhas solicitadas e indexadas. Não significa que todos os efeitos do jogo foram descobertos nem que o finisher foi reconstruído. Referências de áudio continuam no fluxo SFX independente.

O bruto `.mesh` não é entrada direta do Importer do Studio. O [Importer](https://create.roblox.com/docs/studio/importer) aceita OBJ; imagens WebP podem precisar de conversão. OBJ desta release não conserva bones, skinning, tangentes, cores de vértices ou LODs adicionais. Transforms, tamanho, material e vínculos de textura pertencem ao snapshot; não são deduzidos da geometria.

O cache representa uma captura anterior do ID e não consulta versões mais novas no servidor. Arquivos conflitantes não são sobrescritos. Para buscar uma versão atualizada, remova o cache correspondente antes de iniciar outro lote.

## Validação

**Resultado final: 34 comandos de verificação aprovados, zero falhas.** As suítes novas incluem 44 casos do resolvedor, 36 do coordenador, 52 de conversão, 16 de acesso/loader, 14 de raiz parcial, 8 de integração completa e 10 de AUTO/ALL; 9 OBJ também foram lidos pelo verificador Python independente. Reexecuções não somam novos casos.

O gate da release compila main/loader e executa funções reais extraídas, sem iniciar o script completo. As suítes específicas verificam:

- Resolvedor de imagem/malha: payloads, XML limitado, autenticação, recusa, redirecionamentos, cancelamento e releitura.
- Coordenador: deduplicação, cache, cópia entre lotes, retomada, limites, falha de disco, ausência de segredos e checkpoints limitados.
- Conversor: fixtures binárias independentes e verificação de OBJ por um segundo leitor Python.
- Integração: snapshots concluídos antes do primeiro HTTP, vínculo de imagens/raw/OBJ, chunks com raiz parcial, contadores, falha de bundle, cancelamento, modo sem mídia e cache usado pela fila independente.
- Loader e AUTO/ALL: chave por argumento, limpeza, reentrada, downloads desativados, ausência de duplicação e propagação de falhas/pendências.
- Gates anteriores de animação, áudio, serialização, partes e relatórios continuam no runner.

O número de comandos e seus resultados, os hashes dos arquivos finais e os indicadores `fullProgramExecuted=false` e `robloxRuntimeTested=false` estão em `release.json`. Os comandos incluem extração e compilação; não equivalem a uma contagem de testes dentro do jogo.

**Não houve teste real no Potassium, no motor Roblox, nos endpoints autenticados ou no Studio nesta validação.** HTTP, Instances e filesystem dos testes integrados são simulados. Nenhuma redução de latência no jogo nem completude visual do pacote é afirmada.

## Limites mantidos

A captura continua limitada ao conteúdo observável no cliente e aos limites registrados de descoberta/nós. Assets indisponíveis, modelos removidos antes do snapshot, conteúdo não replicado e formatos sem conversão podem faltar. Bursts de partículas e a lógica original de scripts não são reconstruídos automaticamente. Esta release não acrescenta um remontador automático de materiais ao aplicativo/plugin Local Studio existente.
