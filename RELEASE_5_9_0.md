# KittyHub 5.9.0

15 de dezembro de 2026

## Painel lateral

O editor usa tons de carvão e lilás e uma barra de navegação à esquerda. A abertura mostra a versão e usa uma única textura local para o mascote. Se a criação da textura estiver indisponível, a interface desenha uma marca simplificada. Não há download separado de arte nem tempo mínimo de espera.

| Controle | Onde fica |
|---|---|
| Seleção e prévias | Movimentos |
| Busca, filtro e páginas | Paleta |
| Régua e faixas de efeitos | Propriedades, com rolagem nos dois eixos |
| Capturar, Salvar, Ataques, INFO e Importar | Mais opções |
| Animações, VFX, SFX, 3D Model e ALL | Export → Exportação manual |
| Controles do AUTO | Export → Automático |
| Resumo e texto para copiar | Export → Resultado / relatório |
| Lista de objetos e propriedades | Aba Workspace na direita |

O atalho AUTO abre o Export. Uma sessão nova começa com AUTO desligado. Fechar a janela mantém o trabalho em andamento. As mensagens de mídia distinguem arquivos, OBJ, cache, falhas, pendências e autenticação solicitada.

O Workspace começa recolhido. A primeira leitura da árvore ocorre ao abrir. Em telas estreitas, Export ocupa a área do editor até ser fechado. A timeline e a tela de repetição conservam a largura original dentro de áreas com rolagem. A otimização do JSON de animações introduzida na 5.8.4 foi mantida.

## Verificação

O código completo e o loader compilaram. As 34 verificações locais e os 24 casos simulados do painel passaram. Os construtores foram testados em cinco tamanhos com simulações de cliente e de Studio. Abertura, descarte, estado de cancelamento e reabertura do Workspace também foram verificados localmente. A aparência, o foco, a rolagem, os cliques e as prévias 3D ainda precisam de confirmação no Roblox e no Potassium.
