# Kitty Moveset 5.8.4

15 de dezembro de 2026

## Mudança nas animações

A versão 5.8.3 chamava o codificador JSON para cada chave e valor simples. A 5.8.4 valida o documento GMS v1 e envia o clipe inteiro ao codificador quando possível. Para documentos maiores, usa blocos menores. Se o codificador rejeitar um bloco, o método anterior assume antes da emissão dos bytes desse bloco.

A mudança vale para animações no modo manual, em ALL e em AUTO. A ordem das chaves de um objeto JSON pode variar. O formato, o limite de 32 MiB para dividir arquivos, a releitura dos bytes, o cancelamento e a recuperação foram preservados. A busca de clipes, a conversão de poses e os demais exportadores mantêm o comportamento anterior.

## Medição local

Cada célula mostra a mediana de cinco execuções em milissegundos, desde o documento em memória até a primeira releitura com os bytes conferidos. As três estratégias receberam os mesmos documentos sintéticos no Lune em Linux e usaram o mesmo procedimento de gravação e leitura. A primeira coluna de tempos reproduz a estratégia de codificação da 5.6.0.

| Entrada | JSON em uma chamada | 5.8.3 | 5.8.4 |
|---|---:|---:|---:|
| 72 poses | 0,478 | 3,491 | 0,783 |
| 256 chaves de curva | 0,557 | 4,104 | 0,843 |
| 1.800 poses | 10,318 | 80,338 | 16,582 |
| 19.200 poses | 143,357 | 865,083 | 193,304 |

Os 60 arquivos tiveram os bytes conferidos e o conteúdo comparado após a decodificação. O teste contabilizou as pausas sem aguardar um quadro do motor. Aquisição, transferência, conversão, fila e relatórios ficaram fora da medição. A validação local passou em 34 verificações. A execução completa no Roblox e no Potassium continua pendente.

## Como ler o manifesto

No manifesto de animações manual e de ALL, `exported[].requestToVerifiedSeconds` mede o intervalo do pedido individual até o retorno da escrita verificada. Para arquivos divididos, inclui a conclusão do índice. O campo só aparece nos itens gravados com sucesso em disco. A releitura confirma a disponibilidade pela API de arquivos usada pelo Kitty. A atualização visual do Explorador do Windows fica fora desse intervalo.

Em `summary.timing.seconds`, confira `clipWait` para a espera pelo clipe, `encoding` para conversão, `modelLinks` para vínculos, `serialization` para a geração do JSON e `clipFileIO` para gravação e releitura. A espera pelo serviço inclui uma possível transferência. O total da fila também inclui os registros de recuperação, as pausas e outros custos. A descoberta inicial e o fechamento do relatório ficam fora desse total.
