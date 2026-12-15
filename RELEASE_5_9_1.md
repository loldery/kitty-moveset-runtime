# KittyHub 5.9.1

15 de dezembro de 2026

O Workspace agora abre um Explorer à direita. Ele reúne a árvore de objetos, uma divisão ajustável e uma grade de propriedades somente para leitura. Os ícones, as guias de hierarquia e o destaque lilás indicam o tipo e a posição da seleção.

## Controles

| Ação | Como usar |
| --- | --- |
| Navegar | Selecione o nome para consultar o item. Use a seta ou dois cliques no nome de um ramo para expandir ou recolher. |
| Filtrar a árvore | Digite um nome ou classe. O filtro local preserva os ramos que levam aos resultados. |
| Buscar na raiz atual | Pressione Enter ou use **Buscar**. Apague o termo para voltar à árvore. Use **Atualizar** para renovar os dados. |
| Ler propriedades | Filtre por nome ou valor e abra ou recolha grupos. **Texto** mostra a descrição completa disponível e **Tabela** retorna à grade. |
| Ajustar o espaço | Arraste a linha entre a árvore e as propriedades. O caminho da seleção fica no rodapé. |
| Mover uma janela | Arraste o título com mouse ou toque. Dois cliques ou toques rápidos no título restauram a posição inicial da janela. |
| Reordenar as cinco abas | Arraste pelos três pontos à esquerda de cada aba. O botão mantém a ação normal. |

A posição, a ordem das abas e a divisão valem durante a sessão. Ao recolher e abrir o Explorer, a seleção e a lista ficam preservadas. A visualização reutiliza linhas ao rolar. O modelo mantém as propriedades, as fontes e os limites de leitura anteriores. Os controles do editor, as opções de exportação e o estado inicial de AUTO permanecem iguais.

## Verificação

O código principal e o loader foram compilados em Luau. A validação isolada da interface incluiu cinco tamanhos de tela, abertura com dimensões iniciais nulas, filtragem, seleção do último de 500 itens de exemplo, divisão do painel, arrasto por mouse e toque, reordenação e restauração. O manifesto `release.json` registra as 34 verificações gerais e os hashes.

Os testes de interface usaram uma simulação local. A renderização, os gestos e o foco no Roblox, Studio e Potassium ainda precisam de teste no ambiente real.
