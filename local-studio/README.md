# Kitty Local e Kitty Workspace

## Arquivos no Windows

1. Baixe [Kitty_Local_Studio.zip](https://raw.githubusercontent.com/loldery/kitty-moveset-runtime/main/local-studio/Kitty_Local_Studio.zip) e extraia a pasta Kitty inteira. Use Python 3.9 ou superior com Tcl/Tk.
2. Execute `Iniciar.cmd`. Deixe o terminal aberto enquanto usa a página local.
3. Clique em **Abrir arquivo** e escolha o seu ZIP, uma place ou um modelo. Escolha a pasta em **Destino**.
4. Escolha **Tudo** ou marque as categorias desejadas. **Salvar pacote** gera um ZIP verificado. Para uma cena avulsa, use **Salvar cópia**.
5. Para processar um ZIP Kitty que tenha manifestos por lote, use **Organizar ultimates**. O botão usa todos os lotes compatíveis, independentemente dos filtros. Reutilize a mesma pasta para reaproveitar análises e preservar os arquivos sem mudanças.

O painel local lê hierarquias em XML. Para consultar um arquivo binário, salve uma cópia XML no Studio. A contagem por categoria inclui referências e manifestos. O processamento é local, sem conexão com jogos em execução.

## Explorador no Studio

1. Baixe [KittyWorkspace.rbxmx](https://raw.githubusercontent.com/loldery/kitty-moveset-runtime/main/local-studio/KittyWorkspace.rbxmx) ou use a cópia no pacote.
2. Em uma base de teste, insira o modelo pelo Explorer e selecione o Script **KittyWorkspace**.
3. Use **Plugins → Save as Local Plugin**. Depois de instalar, remova a cópia do Script usada na base.
4. Abra **Kitty → Workspace** no modo de edição. A posição inicial fica à direita. O Studio pode restaurar uma posição anterior. Clique na seta de um ramo para expandir ou recolher, pesquise por nome ou classe e selecione um objeto para ver as propriedades abaixo.

[Documentação do Studio](https://create.roblox.com/docs/studio/plugins) · [Hashes SHA-256](SHA256SUMS.txt)

## Verificação

Os testes locais cobrem o empacotamento, o leitor XML, a integridade dos dados e o código do plugin em simulação. A instalação no Windows e a interface no Studio real ainda precisam de validação. Esta distribuição não modifica o loader 5.8.1.
