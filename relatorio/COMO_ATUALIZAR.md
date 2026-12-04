# Atualizar o relatório da AV3

1. Preencha `relatorio/dados_entrega.json` com os nomes completos, os links HTTPS do GitHub e do vídeo e a data registrada de acesso ao ZIP original (`DD/MM/AAAA`). Inclua o link direto da extração se o grupo tiver um endereço acessível. O relatório já inclui a página oficial de download do dataset.
2. Obtenha a cópia do ZIP com o SHA-256 indicado no README. Execute as células do notebook em ordem para produzir `resultados_av3/volume_base.json` com as medidas exatas. O relatório e o README leem esse arquivo e as tabelas exportadas.
3. Na raiz do projeto, execute `python relatorio/gerar_relatorio.py --final`. O comando gera `Relatorio_AV3.pdf` e atualiza o `README.md` após conferir o preenchimento dos dados obrigatórios. Sem `--final`, é possível gerar uma versão de revisão com as pendências visíveis.
4. Abra o relatório gerado e teste os links do GitHub e do vídeo em uma janela sem login ou com uma conta com o mesmo acesso do professor. Confirme a duração de 10 a 15 minutos e a participação com câmeras ligadas conforme o enunciado.
5. Envie somente o PDF no Canvas até **04/12/2026 às 12h**, no horário de Brasília.
