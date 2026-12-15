# Kitty Moveset 5.8.2

Publicado em 15 de dezembro de 2026. Esta versão reduz o custo de serialização e relatórios e corrige perdas de propriedades de VFX. O runtime continua em um arquivo, carregado pelo mesmo loader público.

## O que o pacote analisado mostrou

O arquivo `vfx_exports(1).zip` enviado pelo usuário contém um lote da 5.8.1, identificado por ele como Heroes Battlegrounds. O diagnóstico abaixo descreve esse lote. Ele não mede o total de recursos existentes no jogo.

| Medida | Resultado observado |
|---|---:|
| Grupos processados no manifesto | 3.661 |
| Bundles VFX gravados | 3.557 |
| Grupos processados sem arquivo | 104 |
| Bundles gravados com estado parcial | 493 |
| Objetos efetivamente presentes nos bundles | 35.150 |
| Objetos declarados no resumo antigo | 55.150 |
| Bundles exclusivamente de decoração de interface | 1.449 |
| Bundles com ParticleEmitter, Beam ou Trail | 741 |
| Destes 741, bundles parciais | 376 |
| Arquivos de mídia binária baixados nesse lote | 0 |

Os 105 registros antigos de falha misturavam 104 grupos sem arquivo e um diagnóstico global de limite de descoberta. Dos grupos sem arquivo, 103 tiveram a raiz fora do escopo no momento do snapshot e um excedeu o limite de JSON de 32 MiB. O ZIP não permite determinar a causa individual de cada mudança de escopo.

Também foram encontrados 3.681 avisos de keypoints com horários repetidos e 1.622 atributos rejeitados por UTF-8 inválido. Muitos nomes desses atributos indicam curvas de efeitos. Preservar seus bytes não significa conhecer ou executar a interpretação original dessas curvas.

Os 55.150 objetos do resumo incluíam 20.000 objetos de uma tentativa que não produziu arquivo. A contagem de objetos salvos agora é independente dos objetos examinados e dos diagnósticos.

## Animações

O serializador de clipes verifica cancelamento periodicamente e cede execução quando consome uma fatia de aproximadamente 5 ms de CPU. A regra anterior esperava uma retomada a cada 256 valores, mesmo em blocos muito pequenos. Arrays numéricos também deixam de criar uma lista auxiliar de todas as chaves.

O JSON final já serializado é reutilizado para gravar o clipe. Os manifestos recebem checkpoints no início, no primeiro resultado, periodicamente e no fim. A frequência é proporcional ao tamanho do lote, com atualização por tempo entre itens. Uma gravação de manifesto que falha preserva o último cursor confirmado para recuperação.

`summary.timing` separa espera pelo clipe, conversão, vínculos de modelo, serialização, gravação do clipe, checkpoints, espera deliberada e outros custos. O escopo é a fila de animações antes do relatório final. A descoberta e a própria gravação final ficam fora desse intervalo.

As APIs que obtêm as animações e o ritmo de chamadas aos provedores permanecem os mesmos. O ganho desta versão está no processamento e na escrita dos dados disponíveis. Não há promessa de aceleração uniforme do tempo total de cada jogo.

## SFX

O relatório de downloads deixa de ser reserializado e gravado a cada som. Ele mantém checkpoints no início, no primeiro item, em intervalos proporcionais ao lote e no fim. Inclui contadores por resultado e tempo gasto pelo adapter e pelo relatório.

O modo de metadados evita uma gravação duplicada do mesmo documento. Erros de escrita continuam sendo erros. A confirmação dos arquivos de áudio, os acessos solicitados e os formatos aceitos pelo adapter não foram ampliados nesta alteração.

As métricas `priorReportBytes` e `priorReportSeconds` de um relatório persistido contabilizam os relatórios anteriores. Elas não incluem a gravação do próprio documento. O resultado retornado ao chamador mantém o total inclusivo.

## VFX

- **Curvas com horários repetidos.** NumberSequence e ColorSequence aceitam keypoints em ordem não decrescente. O codec anterior exigia crescimento estrito e descartava propriedades válidas. As demais validações de limites, valores finitos e extremos continuam ativas.
- **Atributos binários.** Strings que não são UTF-8 são preservadas em um envelope `BinaryString` com Base64 e tamanho explícito. O decoder verifica formato, padding e comprimento. Nomes, caminhos e propriedades textuais de assets continuam sujeitos às regras de texto.
- **Configuração e áudio do efeito.** O snapshot preserva `Configuration`, `PitchShiftSoundEffect`, `ReverbSoundEffect`, `DistortionSoundEffect` e `EqualizerSoundEffect`, com seus vínculos de hierarquia e propriedades suportadas.
- **Grupos grandes.** Um bundle que ultrapassa 32 MiB pode ser salvo como `GMS-VFX-CHUNKED`, com partes de 4 MiB e limite de 128 MiB por payload nesse caminho. O índice informa ordem, tamanhos e checksums. A conclusão depende da gravação confirmada de todas as partes e do índice.
- **Descoberta sem orçamento duplicado.** Um candidato já coberto por um ancestral selecionado deixa de consumir uma vaga adicional. O limite de 5.000 grupos distintos continua explícito. Atingir o limite continua deixando o lote parcial.
- **Menos espera por grupo.** O exportador cede execução por orçamento de CPU, limita a frequência da atualização visual e agrupa checkpoints do manifesto.
- **Contadores verificáveis.** O resumo distingue grupos salvos, grupos parciais, grupos falhos, diagnósticos, objetos examinados, objetos efetivamente gravados, referências e grupos exclusivamente de UI. Um aviso de descoberta não conta como arquivo adicional que falhou.

As partes de um bundle grande preservam o documento original, inclusive `status="partial"`. A reconstrução não converte um efeito incompleto em completo. O limite de objetos por grupo e o orçamento de objetos do lote continuam ativos.

`summary.timing` dos VFX separa snapshot, codificação, escrita normal, gravação em partes, checkpoints e espera. `chunkSeconds` inclui o trabalho e o IO do escritor de partes. O total termina antes da persistência do último relatório.

## Resultados dos testes locais

| Cenário sintético | Regra anterior | 5.8.2 |
|---|---:|---:|
| Gravações dos relatórios de animação em 1.000 itens, relógio fixo | 2.004 | 130 |
| Codificações completas do manifesto nesse cenário | 1.002 | 65 |
| Gravações do relatório de áudio em 1.000 itens | 1.002 | 34 |
| Bytes de JSON dos relatórios de áudio nesse cenário | 51.124.583 | 1.736.616 |
| Pausas do serializador em array de 65.535 inteiros, 1 µs simulado por valor | 256 | 12 |

As linhas de relatório contam as gravações do relatório, sem incluir arquivos de clipes/áudio. Os testes usam IO e relógios controlados. Essas diferenças não são medições de FPS ou de velocidade de download em Heroes Battlegrounds.

Um payload sintético de VFX de 34.603.840 bytes foi salvo em nove partes e reconstruído com comparação de bytes, JSON e checksums. Os testes incluem divergência de formato, parte corrompida ou ausente, falha de escrita, cancelamento, limite de tamanho e suporte simultâneo aos índices de animação existentes.

O main e o loader foram compilados com Luau. Funções extraídas passaram por testes isolados de codec, metadados, batch, exportação de áudio, integridade do loader, checkpoints e exportação/reconstrução VFX. As verificações e os hashes da fonte constam no manifesto da release.

**O runtime completo não foi executado em Roblox, Studio ou Potassium nesta validação.** A reprodução, a aparência dos efeitos e o ganho real de tempo exigem uma nova execução nesse ambiente.

## Como atualizar

Use uma sessão nova e execute o loader habitual.

```lua
loadstring(httpget("https://raw.githubusercontent.com/loldery/kitty-moveset-runtime/main/loader.lua"))()
```

O cabeçalho da interface deve mostrar **KITTY MOVESET 5.8.2**. O loader fixa o main por commit e SHA-256. O coletor automático continua começando desligado. A organização de pastas e as categorias manuais permanecem disponíveis.

Os arquivos pequenos continuam em JSON. Para grupos grandes, mantenha `*.chunks.json` e todas as partes `*.partNNNNNN.bin` juntos. O preparador atualizado em `tools/` reconhece tanto animações quanto VFX. Com Python instalado, arraste a pasta de exports para `Preparar_Exports.cmd`, mantendo os três arquivos de `tools/` lado a lado. Ele cria um JSON reconstruído e verifica os bytes sem apagar os originais. Isso é uma etapa local de preparação para importar arquivos grandes, independente da execução do runtime.

## Limites que permanecem

O ZIP antigo não contém os valores descartados pelo exportador anterior. Corrigir o código não recupera esses valores retroativamente. É necessário um novo export para verificar sua preservação.

Um arquivo de configurações VFX pode conter referências externas sem a imagem, a malha ou o áudio correspondente. `binaryAssetsDownloaded=0` continua significando que nenhuma mídia binária foi baixada naquela etapa. A nova versão não renomeia referências como arquivos obtidos.

Emitters desativados podem ser templates acionados por bursts. Eles não são ativados artificialmente. Relações locais de attachments, scripts de disparo, câmera, duração e sincronização original do golpe podem continuar faltando. Os dados recebidos pelo cliente não demonstram a lógica privada do servidor.

Checkpoints agrupados reduzem IO. Se o processo encerrar abruptamente entre checkpoints, alguns arquivos podem existir sem aparecer no último manifesto persistido. Cancelamentos tratados e conclusões normais tentam gravar o estado final. As falhas dessa gravação permanecem nos diagnósticos.
