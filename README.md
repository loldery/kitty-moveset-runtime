# Kitty Moveset 5.8.0

Coleta contínua de animações, modelos, VFX, SFX e referências de assets disponíveis ao cliente. O runtime inclui seus módulos. Este repositório contém `main.lua`, `loader.lua`, `release.json`, `SHA256SUMS.txt` e este README.

## Executar no Potassium

```lua
loadstring(httpget("https://raw.githubusercontent.com/loldery/kitty-moveset-runtime/main/loader.lua"))()
```

A URL sem autenticação exige que este repositório esteja público. O comando usa a função [httpget documentada pelo Potassium](https://docs.potassium.pro/api-reference/Miscellaneous%20Library/httpget).

O loader confere o SHA-256 de um main fixado a um commit. A versão e os hashes estão em [release.json](release.json) e [SHA256SUMS.txt](SHA256SUMS.txt). Arquivos locais elegíveis e cache são alternativas quando a origem anterior não passa pelas verificações. Se o main já começou a executar e falhou, o loader encerra; não inicia outra cópia nessa chamada.

## Coletar

1. Execute uma vez e abra `EXPORT` para acompanhar o estado.
2. Deixe a coleta automática acompanhar a sessão. Use as classes, armas e ações que pretende registrar.
3. Use `AUTO: PAUSAR` / `AUTO: RETOMAR` para pausar e retomar, ou `PARAR AUTO` para encerrar a geração. O atalho de visibilidade da interface continua sendo Alt direito.
4. Conserve a pasta inteira de saída, incluindo manifestos, arquivos auxiliares e partes de animações grandes.

`AV: CLIENTE` usa as raízes elegíveis replicadas ao cliente. `AV: PERSONAGEM` restringe a coleta ao personagem. O inventário suplementar usa `getnilinstances` e `getloadedmodules` quando disponíveis no perfil de cliente; não executa os módulos encontrados.

O AUTO tenta mídia e dados auxiliares disponíveis por padrão. As escolhas SFX/PCD dos botões manuais são independentes. Para mudar o perfil AV, pare AUTO, escolha o escopo e use `AUTO: INICIAR`. Um estado pausado ou parado restaurado não é apresentado como coleta em execução.

PAUSAR impede novos despachos e novas janelas VFX; observadores ainda podem acumular descobertas nos limites de buffer. PARAR encerra os observadores e a geração. Uma chamada externa já iniciada pode continuar pendente em ambos os casos, até haver confirmação de seu término.

Os arquivos são relativos ao workspace do Potassium:

```text
Kitty/games/u_<universeId>/p_<placeId>/automatic/<perfil>/
```

As saídas ficam em `sessions/<sessao>/<categoria>/<tarefa>/`. `current_state.json` indica a pasta ativa de checkpoints: inicialmente `state/`, ou `state_generations/<sessao>/` após reiniciar uma geração. Essa pasta contém `queue_a.json`, `queue_b.json` e `auto_manifest.json`. Sessões sem IDs de experiência usam a raiz `Kitty/local_sessions/<token>/`.

## Arquivos locais

Se precisar executar uma cópia local, salve `main.lua` como `Kitty/Kitty_Moveset_v5_8_0.lua` no workspace do Potassium e execute o loader. Também é possível executar o main diretamente. Modificar o main invalida o pin SHA-256 do loader.

O preparador Python opcional de animações em partes acompanha o pacote completo de ferramentas. Ele roda no computador, fora do Potassium, e não é necessário para iniciar o runtime. Mantenha `.chunks.json` e todas as partes `.bin` juntos até a reconstrução.

## Alcance da validação

O programa foi compilado com Luau oficial e as funções relevantes foram testadas isoladamente, com APIs, arquivos e Instances simulados quando necessário. A inicialização completa, a reprodução das animações, a fidelidade visual/sonora e o comportamento das APIs precisam ser confirmados em Roblox/Studio/Potassium. O campo `robloxRuntimeTested` do manifest permanece `false` enquanto essa execução não tiver ocorrido.

Conteúdo restrito ao servidor não é transmitido ao cliente; streaming pode carregar e remover objetos durante a sessão. Portanto, executar o coletor não prova que todos os arquivos de uma experiência foram obtidos. Consulte a documentação do Roblox sobre [replicação](https://create.roblox.com/docs/scripting/security/access-control) e [streaming](https://create.roblox.com/docs/workspace/streaming).

Um arquivo nativo gravado não comprova geometria visual completa. Imagens têm validação de container; arquivos de mesh e PCD permanecem dados opacos até inspeção adequada. Vínculos temporais entre animação, VFX e SFX não reconstroem automaticamente dano, hitboxes, cooldowns ou a lógica original de combate. O relatório conserva falhas, pendências e limites observados.
