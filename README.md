# Tabagismo e câncer de pulmão nos registros hospitalares

**AV3 · Análises de Negócios com Uso de Big Data**

O projeto analisa a associação entre histórico de tabagismo e tumores de brônquios e pulmões (C34) nos Registros Hospitalares de Câncer (RHC/INCA). O objetivo de gestão é avaliar se a completude do histórico permite comparar os grupos e identificar onde revisar a qualidade do preenchimento.

## Integrantes

- Preencher os nomes completos dos integrantes.

## Fonte e volume

- **Dataset:** Registros Hospitalares de Câncer, exportação do [Tabulador Hospitalar do INCA](https://app.inca.gov.br/RHCWeb/pages/TabuladorHospitalar/consultar.xhtml?faces-redirect=true&initial=true), na opção **Download Tabulador Hospitalar**. Essa página é o endereço público do dataset. O serviço gera o ZIP na sessão atual e disponibiliza dados que podem ser atualizados.
- **Extração usada:** `download_tabulador_1795218680442.zip`, com 24 arquivos anuais `rhcAAAA.csv` de 2000 a 2024, sem 2022, pelo ano da primeira consulta hospitalar. A página oficial é a referência pública do dataset. Para reproduzir os resultados, obtenha do grupo a cópia identificada pelo SHA-256 abaixo.
- **Data de acesso à extração original:** A confirmar pelo grupo. A página oficial do Tabulador foi consultada em 02/12/2026.
- **SHA-256 de referência:** `5860ffba324cd0bc8abc981194c8c3231a4e595beac9033cbb5e699de6a8966f`.
- **Volume efetivamente lido e auditado:** 4.723.133 registros em 24 arquivos. As linhas completas alimentaram a auditoria de duplicidades. Foram selecionadas 9 variáveis analíticas. A comparação principal usou 1.851.460 registros com histórico conhecido.
- **Variáveis de origem (nomes distintos):** A confirmar com o ZIP original. Os cabeçalhos incluem três nomes repetidos, documentados em `resultados_av3/cabecalhos.csv`.
- **Tamanho total:** ZIP — Aproximadamente 170 MB (valor informado na documentação original). Soma dos CSVs descompactados — A confirmar com o ZIP original.
- **Formato:** preservamos o CSV distribuído pelo Tabulador dentro do ZIP. A leitura anual com agregação incremental limita o uso de memória. O notebook exporta `resultados_av3/volume_base.json` com tamanhos em bytes, registros lidos e contagem de colunas por partição.

## Reproduzir

1. Obtenha o ZIP identificado acima. No Tabulador, use **Download** e **Download Tabulador Hospitalar**. Selecione **Todos os estados** e o período da extração para consultar a origem. Para reproduzir a análise, confira o SHA-256 da sua cópia (Linux: `sha256sum arquivo.zip`; macOS: `shasum -a 256 arquivo.zip`; PowerShell: `Get-FileHash arquivo.zip -Algorithm SHA256`). O notebook confere o SHA-256 antes de processar o arquivo. Uma extração diferente requer nova validação da análise.
2. Coloque o ZIP, ainda compactado, em `dados/` na raiz do projeto. Se estiver em outro local, defina o caminho em `CAMINHO_ZIP` na primeira célula ou na variável de ambiente `AV3_ZIP`.
3. Use Python 3.12 ou 3.13 em um ambiente virtual e instale as dependências com `python -m pip install -r requirements.txt`. A execução histórica registra `Python 3.13.5 | pandas 2.2.3 | scipy 1.17.0 | matplotlib 3.10.8`. O arquivo de dependências indica o ambiente necessário para executar o notebook e gerar o PDF.
4. Na raiz do projeto, execute `jupyter notebook`, abra `AV3_Cancer_Pulmao_Tabagismo.ipynb` e execute todas as células de cima para baixo. No Colab, importe o notebook, carregue o ZIP em `/content` e execute as células na ordem.
5. Confira `resultados_av3/checagens.txt`, `ambiente.txt` e `volume_base.json`. O notebook só substitui os resultados de referência após concluir a análise e as checagens. Os resultados incluídos provêm da execução registrada no projeto original.
6. Para conferir os resultados agregados, execute `python relatorio/verificar_resultados.py`. O comando `python validacao/testar_notebook.py` testa a execução com dados sintéticos em uma pasta temporária.
7. Para atualizar a entrega após preencher os dados do grupo, siga [as instruções do relatório](relatorio/COMO_ATUALIZAR.md).

## Organização e evidências

| Arquivo ou pasta | Conteúdo |
| --- | --- |
| `AV3_Cancer_Pulmao_Tabagismo.ipynb` | Importação, validação de esquema, limpeza, exploração, teste, sensibilidade e exportação |
| `resultados_av3/auditoria_anual.csv`, `cabecalhos.csv`, `fluxo.csv` | Partições, qualidade dos campos e contagem das etapas de inclusão |
| `resultados_av3/qualidade.csv`, `completude_*.csv`, `limites_historico.csv`, figuras 01–02 | Completude do histórico, cobertura e limites sob cenários extremos de preenchimento |
| `resultados_av3/historico.csv`, `comparacao.csv`, `teste_principal.csv`, figuras 03–04 | Frequências, denominadores e teste de associação |
| `resultados_av3/por_sexo.csv`, `por_idade.csv`, `estratos.csv`, `ajuste_mh.csv`, `sensibilidade.csv`, figuras 05–07 | Estratificação, ajuste exploratório e sensibilidade |
| `relatorio/` | Fonte do PDF, dados editáveis da entrega e instruções |
| `validacao/` | Teste de execução, proteção dos resultados e exportação em ambiente temporário |
| `AUDITORIA.md` | Aspectos auditados, correções verificadas e informações pendentes |
| `apresentacao/` | Slides de apoio e [roteiro de gravação de 12 minutos](apresentacao/ROTEIRO_VIDEO.md) |

Entre os registros com histórico conhecido, o consumo habitual anterior ou atual foi mais frequente em C34 (81,01%) do que nos demais tumores elegíveis (43,32%). A cobertura hospitalar desigual e a falta de histórico em mais da metade dos registros elegíveis limitam a interpretação. Os limites calculados para o conjunto elegível incluem diferenças negativas e positivas.
