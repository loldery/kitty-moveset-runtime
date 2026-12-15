# Kitty Moveset 5.8.2

Exportação de animações, modelos, VFX, SFX e referências disponíveis ao cliente. A coleta automática é opcional e **começa desligada**. Este repositório distribui o runtime completo, o loader e os hashes da release.

## Kitty Local e Workspace para o Studio

[Baixar o pacote completo para Windows](https://raw.githubusercontent.com/loldery/kitty-moveset-runtime/main/local-studio/Kitty_Local_Studio.zip) · [Baixar só o plugin](https://raw.githubusercontent.com/loldery/kitty-moveset-runtime/main/local-studio/KittyWorkspace.rbxmx) · [Instruções de uso](local-studio/README.md)

O aplicativo organiza arquivos já salvos. O plugin abre o Workspace em um painel à direita no modo de edição do Studio. Ambos funcionam de forma independente do runtime.

## O que mudou na 5.8.2

Animações e SFX agora agrupam checkpoints para reduzir reescritas de relatórios. O serializador cede execução por orçamento de CPU. Os relatórios incluem tempos por etapa para distinguir espera pelo recurso, serialização e disco.

Nos VFX, foram corrigidas perdas de curvas com horários repetidos e de atributos binários. O snapshot inclui Configuration e quatro classes de efeitos de som. Bundles acima de 32 MiB podem usar partes verificadas. Candidatos contidos em grupos já selecionados deixam de consumir o limite de grupos duas vezes, e o resumo conta apenas os objetos efetivamente salvos.

Veja os resultados, as condições dos testes e os limites em [RELEASE_5_8_2.md](RELEASE_5_8_2.md). Não houve medição de velocidade dentro de Heroes Battlegrounds nesta validação.

## Executar no Potassium

```lua
loadstring(httpget("https://raw.githubusercontent.com/loldery/kitty-moveset-runtime/main/loader.lua"))()
```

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

## Cópia local

Salve `main.lua` como `Kitty/Kitty_Moveset_v5_8_2.lua` no workspace do Potassium e execute o loader, ou execute o main diretamente. Uma alteração no main invalida o pin SHA-256 distribuído.

## Validação e limites

O main e o loader foram compilados com Luau. As funções extraídas foram verificadas com testes de integridade, cancelamento, falha de IO, serialização, checkpoints, metadados, áudio e VFX, incluindo reconstrução de um payload de aproximadamente 33 MiB. Os resultados e o SHA-256 da fonte estão em `release.json`. As contagens de comandos de verificação incluem compilação e extração das suítes; não são uma contagem de testes executados dentro do jogo.

**Não houve execução completa no Roblox, Studio ou Potassium nesta validação.** `robloxRuntimeTested` permanece `false`. A interface renderizada, a API nativa do executor e a reprodução dos recursos precisam de confirmação nesse ambiente.

O runtime registra o que consegue observar e obter. Conteúdo não recebido, objetos removidos pelo streaming e assets indisponíveis podem faltar. Um ID de asset não é um download; um envelope de arquivo válido não prova geometria visual completa. Vínculos temporais não reconstroem automaticamente hitboxes, dano, cooldowns ou a lógica original de um moveset. Falhas, pendências e limites permanecem nos relatórios.
