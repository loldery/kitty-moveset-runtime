# KittyHub 5.9.1

Exportação de animações, modelos, VFX, SFX e referências disponíveis ao cliente. A coleta automática é opcional e **começa desligada**. Este repositório distribui o runtime completo, o loader e os hashes da release.

## Workspace e abas móveis

Na [5.9.1](RELEASE_5_9_1.md), abra o **Workspace** na borda direita. Use as setas da árvore e selecione um nome para consultar as propriedades. Digitar filtra a lista. **Enter** ou **Buscar** faz a busca na raiz atual. Arraste a divisória para dar espaço à árvore ou à tabela.

Arraste pelo título para mover qualquer janela. Dois cliques ou toques no título restauram a posição. Para reordenar as cinco abas do editor, arraste pelos três pontos à esquerda. Os ajustes valem durante a sessão.

## Kitty Local e Workspace para o Studio

[Baixar o pacote completo para Windows](https://raw.githubusercontent.com/loldery/kitty-moveset-runtime/main/local-studio/Kitty_Local_Studio.zip) · [Baixar só o plugin](https://raw.githubusercontent.com/loldery/kitty-moveset-runtime/main/local-studio/KittyWorkspace.rbxmx) · [Instruções de uso](local-studio/README.md)

O aplicativo organiza arquivos já salvos. O plugin abre o Workspace em um painel à direita no modo de edição do Studio. Ambos funcionam de forma independente do runtime.

## Painel lateral na 5.9.0

O editor tem quatro páginas à esquerda. **Movimentos** reúne os slots e as duas prévias. **Paleta** contém busca e filtros. **Propriedades** mantém a timeline com rolagem. **Mais opções** reúne Capturar, Salvar, Ataques, AUTO, INFO e Importar.

**Export** abre as cinco ações manuais e os grupos de opções, automação, arquivos e resultado. A aba **Workspace** fica na borda direita. O botão KITTY e o Alt direito continuam alternando o editor. A [nota da versão](RELEASE_5_9_0.md) detalha os testes e a adaptação para telas estreitas.

## Histórico da 5.8.4

O Kitty agora gera o JSON de animações em uma chamada por clipe ou em blocos para clipes maiores. A gravação continua conferindo os bytes por releitura. No manifesto manual e na etapa de animações de ALL, `requestToVerifiedSeconds` registra o tempo entre o pedido do clipe e a confirmação do arquivo. Veja as [medições e os limites da comparação](RELEASE_5_8_4.md).

## Histórico da 5.8.3

O botão **VFX**, a etapa VFX de **ALL** e os bundles VFX do AUTO agora tentam salvar as imagens e malhas referenciadas pelos objetos capturados. Primeiro o runtime grava os snapshots; depois transfere a mídia. `media_manifest.json` associa cada arquivo a seu bundle, objeto e propriedade original.

As imagens suportadas são conservadas como PNG, JPEG ou WebP estático. FileMesh reconhecido fica em `.mesh`; bytes de malha confirmados pela API mas sem formato reconhecido ficam em `.mesh.bin`. As versões 1.00, 1.01, 2.00, 3.00, 3.01, 4.00 e 4.01 também têm conversão para **OBJ estático**, quando passam as verificações. O bruto sempre acompanha o derivado; OBJ não conserva skinning, bones, cores de vértices ou LODs adicionais.

IDs repetidos usam um download por tipo/ID no lote. A fila de referências independentes do AUTO usa o mesmo cache dos bundles VFX. Um cache por experiência é relido e validado antes de reutilizar arquivos; a cópia final fica dentro do lote. Contadores separam arquivos obtidos, reutilizados, recusados e pendentes. Uma resposta 401 interrompe novas tentativas de mídia nessa sessão do Kitty, continuando a verificar o cache, em vez de repetir milhares de recusas.

Também foi corrigida a perda de `rootKey` em snapshots que já haviam capturado a raiz antes de atingir um limite. O grupo continua marcado como parcial quando falta conteúdo.

Detalhes e limites estão em [RELEASE_5_8_3.md](RELEASE_5_8_3.md). Não houve execução do runtime no Potassium/Roblox nem teste de importação visual no Studio nesta validação.

## Executar no Potassium

```lua
loadstring(httpget("https://raw.githubusercontent.com/loldery/kitty-moveset-runtime/main/loader.lua"))()
```

### Acesso aos arquivos de textura e malha

O Roblox exige autenticação para a maior parte das requisições externas de Asset Delivery. A sessão do jogo não é automaticamente uma chave Open Cloud. Se o resultado indicar `auth_required`, configure **localmente** uma chave sua com acesso **Asset Delivery / `legacy-asset:manage`**, usando a chamada única abaixo:

```lua
loadstring(httpget("https://raw.githubusercontent.com/loldery/kitty-moveset-runtime/main/loader.lua"))({
    mediaApiKey = "SUA_CHAVE_OPEN_CLOUD_AQUI"
})
```

Ao fornecer uma chave em uma nova execução, o runtime recria a interface para aplicar a configuração. Termine ou cancele o lote atual antes dessa troca.

Crie/gerencie a chave no [Creator Dashboard](https://create.roblox.com/dashboard/credentials) seguindo a [documentação de API keys](https://create.roblox.com/docs/cloud/auth/api-keys). O runtime recebe a chave por argumento, mantém uma cópia somente na sessão e não a coloca nos exports, cache ou relatórios. Não publique a chamada com a chave preenchida nem envie a chave pelo chat. Requisições construídas para a CDN não recebem esse cabeçalho; a resolução usa o endpoint oficial Open Cloud, cuja resposta fornece a URL de download.

Sem chave, o runtime ainda exporta os snapshots e reutiliza mídia verificada, além de tentar os assets que aceitem acesso sem autenticação. Um 403/asset indisponível continua identificado como falha: autenticação não concede permissões que a conta não possui. A opção `mediaApiKey` desta release é para o resolvedor de imagens/malhas; o fluxo existente de SFX permanece independente.

Referências: [anúncio e FAQ oficial do Asset Delivery](https://devforum.roblox.com/t/creator-action-required-new-asset-delivery-api-endpoints-for-community-tools/3574403?page=5) e [endpoints oficiais de assets](https://create.roblox.com/docs/cloud/reference/features/assets).

Ao atualizar uma sessão que estava presa em uma gravação nativa, entre em uma nova sessão do Roblox antes de executar. Descarregar a interface antiga não demonstra que uma chamada externa anterior terminou.

O loader verifica o SHA-256 de `main.lua` fixado a um commit. Os dados exatos estão em [release.json](release.json) e [SHA256SUMS.txt](SHA256SUMS.txt). O cache também é verificado. Uma falha depois de iniciar o main encerra aquela tentativa, sem executar outra cópia como fallback.

## Exportação manual

1. Abra **EXPORT**. A interface começa em **AUTO: INICIAR**, com o coletor desligado. Alt direito continua sendo o atalho de visibilidade da interface.
2. Escolha **AV: CLIENTE** para as raízes elegíveis recebidas pelo cliente ou **AV: PERSONAGEM** para o personagem.
3. Use as categorias **ANIMAÇÃO**, **VFX**, **SFX**, **3D MODEL** ou **ALL**.
4. Para tentar salvar os arquivos de áudio, selecione **SFX: ARQUIVOS**. **SFX: METADADOS** preserva configurações e IDs; esse modo não promete baixar OGGs.
5. **SALVAR PLACE** exporta um snapshot para a última pasta de saída usada pelo painel. Se ainda não houver pasta, cria um lote em `exports/`.
6. **COPIAR PASTA** copia o caminho relativo ao workspace do executor.

No **ALL**, a place fica na raiz do lote, junto da organização das categorias. Na exportação isolada **3D MODEL**, fica na pasta daquele lote de modelos. O nome final é portátil, preserva um prefixo legível e recebe um sufixo único.

Uma pendência histórica do AUTO parado não bloqueia todas as categorias manuais. Uma chamada realmente em execução continua protegida. Se uma gravação nativa atual retornou sem confirmação dos bytes, novos saves nativos permanecem bloqueados; ALL pode continuar animações, VFX e SFX e informa as etapas bloqueadas. Uma ação nativa manual pode reexaminar a saída tardia, mesmo com AUTO desligado.

## Explorar os objetos do jogo

**EXPLORAR WORKSPACE** abre um explorador próprio, sem depender do AUTO:

- Árvore de objetos com expansão e recolhimento.
- Busca literal por nome ou classe.
- Propriedades selecionadas, atributos e cópia do caminho.
- Alternância entre Workspace e a árvore disponível de `game`.

O explorador é de consulta. Ele não executa scripts encontrados, não edita objetos e não transforma objetos exclusivos do servidor em objetos disponíveis no cliente. A listagem e a busca têm limites explícitos para controlar o custo de árvores grandes.

## Coleta automática opcional

Clique **AUTO: INICIAR** quando quiser acompanhar uma sessão. Use as classes, armas e ações que pretende observar. **AUTO: PAUSAR** impede novos despachos; observações já habilitadas podem permanecer nos buffers limitados. **PARAR AUTO** encerra os observadores e a geração. Uma chamada externa já iniciada pode continuar pendente até a confirmação do término.

O AUTO tenta mídia e dados auxiliares elegíveis. As escolhas SFX/PCD dos botões manuais são independentes. Para mudar o perfil AV, pare o AUTO, escolha o escopo e inicie explicitamente. Um estado restaurado parado não é apresentado como coleta em execução; uma nova geração preserva o journal anterior.

## Onde ficam os arquivos

Os caminhos são relativos à pasta workspace configurada pelo Potassium:

```text
Kitty/games/u_<universeId>/p_<placeId>/exports/<lote>/
Kitty/games/u_<universeId>/p_<placeId>/model_exports/<lote>/
Kitty/games/u_<universeId>/p_<placeId>/audio_exports/<lote>/
Kitty/games/u_<universeId>/p_<placeId>/vfx_exports/<lote>/
Kitty/games/u_<universeId>/p_<placeId>/automatic/<perfil>/
```

No AUTO, as saídas ficam em `sessions/<sessao>/<categoria>/<tarefa>/`. `current_state.json` aponta para `state/` ou `state_generations/<sessao>/`, com os checkpoints A/B. Sessões sem IDs usam `Kitty/local_sessions/<token>/`.

O provider nativo recebe um nome curto na raiz do workspace; depois, o helper confirma o arquivo e copia seus bytes para a pasta final, com nova leitura. A origem temporária é preservada. Uma falha de cópia informa o caminho temporário e não é apresentada como sucesso no destino. Arquivos com conteúdo diferente não são sobrescritos.

Conserve manifestos, sidecars e partes junto dos arquivos principais. Animações grandes usam `GMS-ANIMATION-CHUNKED`; VFX grandes usam `GMS-VFX-CHUNKED`. As partes `.bin` e o índice `.chunks.json` formam um único documento.

O [preparador atualizado](tools/kitty_prepare_exports.py), o [reassembler](tools/reassemble_gms.py) e o [atalho Windows](tools/Preparar_Exports.cmd) devem ficar juntos. Com Python instalado, arraste a pasta exportada para o atalho para gerar os JSONs reconstruídos. Essa etapa é necessária apenas para preparar arquivos divididos para importação, e não para iniciar o runtime. O preparador preserva os arquivos originais e os estados parciais.

### Conteúdo de um lote VFX

| Caminho dentro do lote | Conteúdo |
| --- | --- |
| `vfx_manifest.json` | Resultado dos snapshots, limites, erros e resumo da mídia |
| `*.json` / `*.chunks.json` + partes | Objetos, propriedades, curvas, atributos e referências originais |
| `media_manifest.json` | Relação bundle → objeto → propriedade → arquivo e estado real |
| `assets/images/` | Imagens obtidas e verificadas |
| `assets/meshes/` | Malhas brutas e OBJ derivados quando suportados |
| `assets/records/` | Recibos individuais de arquivos para recuperação e integridade |

Copie a pasta completa. O cache fica fora do lote, em `media_cache/v1/` dentro da pasta da experiência; nenhum lote depende dele depois de confirmar sua própria cópia. O cache representa os bytes de uma captura anterior do ID; não verifica se o autor publicou outra versão do asset. Para forçar uma aquisição atualizada, remova a pasta de cache correspondente antes de iniciar um novo lote.

O manifesto de mídia é a fonte final dos estados. Um snapshot gravado antes do download ainda preserva o ID original e o vínculo `mediaKey`; consulte esse vínculo no manifesto para localizar o arquivo. `summary.complete` do manifesto de mídia significa que as imagens/malhas solicitadas foram armazenadas, não que o finisher foi reconstruído nem que todo bruto tem um OBJ utilizável. Conversões e omissões constam em `assets[].derivative`.

Para montar no Studio, importe o OBJ suportado e as imagens, reaplique as propriedades do snapshot e use os vínculos de objeto/propriedade. O [Importer do Studio](https://create.roblox.com/docs/studio/importer) aceita OBJ; `.mesh` bruto não é entrada direta desse importador. WebP pode exigir conversão de imagem. O pacote Local/Studio existente não foi convertido em um remontador automático de materiais nesta release.

## Cópia local

Salve `main.lua` como `Kitty/Kitty_Moveset_v5_9_1.lua` no workspace do Potassium e execute o loader, ou execute o main diretamente. Uma alteração no main invalida o pin SHA-256 distribuído.

## Validação e limites

O main e o loader foram compilados com Luau. As funções extraídas foram verificadas com testes de integridade, cancelamento, falha de IO, serialização, checkpoints, metadados, áudio e VFX, incluindo reconstrução de um payload de aproximadamente 33 MiB. Os resultados e o SHA-256 da fonte estão em `release.json`. As contagens de comandos de verificação incluem compilação e extração das suítes; não são uma contagem de testes executados dentro do jogo.

**Não houve execução completa no Roblox, Studio ou Potassium nesta validação.** `robloxRuntimeTested` permanece `false`. A interface renderizada, a API nativa do executor e a reprodução dos recursos precisam de confirmação nesse ambiente.

O runtime registra o que consegue observar e obter. Conteúdo não recebido, objetos removidos pelo streaming e assets indisponíveis podem faltar. Um ID de asset não é um download; um envelope de arquivo válido não prova geometria visual completa. Vínculos temporais não reconstroem automaticamente hitboxes, dano, cooldowns ou a lógica original de um moveset. Falhas, pendências e limites permanecem nos relatórios.
