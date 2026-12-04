from argparse import ArgumentParser
from csv import DictReader, reader
from datetime import datetime
from urllib.parse import urlsplit
from hashlib import file_digest
from json import loads
from pathlib import Path
from xml.sax.saxutils import escape, quoteattr

from reportlab.lib import colors
from reportlab.lib.enums import TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import ImageReader
from reportlab.platypus import Image, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

RAIZ = Path(__file__).resolve().parent.parent
RESULTADOS = RAIZ / 'resultados_av3'
CONFIG = loads((RAIZ / 'relatorio/dados_entrega.json').read_text(encoding='utf-8'))
TABULADOR = 'https://app.inca.gov.br/RHCWeb/pages/TabuladorHospitalar/consultar.xhtml?faces-redirect=true&initial=true'
INCA = 'https://www.gov.br/inca/pt-br/assuntos/cancer/numeros/registros/rhc'
MANUAL = 'https://bvsms.saude.gov.br/bvs/publicacoes/inca/registros_hospitalares_cancer.pdf#page=116'
CID_O = 'https://www.who.int/standards/classifications/other-classifications/international-classification-of-diseases-for-oncology'
SCIPY = 'https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.chi2_contingency.html'
ARQUIVO_VOLUME = RESULTADOS / 'volume_base.json'
VOLUME = loads(ARQUIVO_VOLUME.read_text(encoding='utf-8')) if ARQUIVO_VOLUME.exists() else {}
AMBIENTE = (RESULTADOS / 'ambiente.txt').read_text(encoding='utf-8').splitlines()
ZIP = AMBIENTE[0].removeprefix('Fonte: ')
SHA = AMBIENTE[1].removeprefix('SHA-256: ')
SHA_REFERENCIA = '5860ffba324cd0bc8abc981194c8c3231a4e595beac9033cbb5e699de6a8966f'
NOMES = CONFIG.get('integrantes', [])
if not isinstance(NOMES, list) or any(not isinstance(n, str) or not n.strip() for n in NOMES):
    raise ValueError('Informe os integrantes em uma lista de nomes completos no JSON.')
if len(NOMES) > 5 or len({n.strip().casefold() for n in NOMES}) != len(NOMES):
    raise ValueError('Informe até cinco nomes distintos.')
for chave in ('github', 'video', 'link_extracao_original', 'data_acesso_extracao_original'):
    if not isinstance(CONFIG.get(chave), str):
        raise ValueError(f'Use texto no campo {chave}.')
    CONFIG[chave] = CONFIG[chave].strip()
if CONFIG['data_acesso_extracao_original']:
    datetime.strptime(CONFIG['data_acesso_extracao_original'], '%d/%m/%Y')
for chave in ('github', 'video', 'link_extracao_original'):
    endereco = CONFIG[chave]
    if endereco:
        url = urlsplit(endereco)
        if url.scheme != 'https' or not url.hostname or url.username or url.password:
            raise ValueError(f'Informe um endereço HTTPS válido em {chave}.')
        if chave == 'github' and (url.hostname.lower() != 'github.com' or len(url.path.strip('/').split('/')) < 2):
            raise ValueError('Informe a URL do repositório, incluindo o proprietário e o nome.')

def csv(nome):
    with (RESULTADOS / f'{nome}.csv').open(encoding='utf-8', newline='') as arquivo:
        return list(DictReader(arquivo))

def valores(nome):
    with (RESULTADOS / f'{nome}.csv').open(encoding='utf-8', newline='') as arquivo:
        linhas = reader(arquivo)
        next(linhas)
        return {chave: float(valor) for chave, valor in linhas}

def inteiro(n):
    return f'{int(float(n)):,}'.replace(',', '.')

def decimal(n, casas=2):
    return f'{float(n):,.{casas}f}'.translate(str.maketrans(',.', '.,'))

def percentual(n, casas=2):
    return f'{decimal(n, casas)}%'

def limite(n, unidade):
    return percentual(n) if unidade == '%' else f'{decimal(n)} {unidade}'

def megabytes(n):
    return f'{decimal(n / 1_000_000)} MB ({inteiro(n)} bytes)'

auditoria = csv('auditoria_anual')
fluxo = valores('fluxo')
comparacao = csv('comparacao')
qualidade = csv('qualidade')
teste = valores('teste_principal')
ajuste = valores('ajuste_mh')
cenarios = csv('sensibilidade')
idade = csv('por_idade')
sexo = csv('por_sexo')
total = sum(int(linha['registros']) for linha in auditoria)
excluidos = sum(int(linha['tabaco_indeterminado']) for linha in auditoria)
repetidos = sum(int(linha['repeticoes']) for linha in auditoria)
idade_zero = sum(int(linha['idade_zero']) for linha in auditoria)
principal = int(teste['n'])
c34, outros = comparacao
dif = float(c34['Expostos (%)']) - float(outros['Expostos (%)'])
originais = inteiro(VOLUME['variaveis_distintas_na_base']) if VOLUME else 'A confirmar com o ZIP original'
zip_tamanho = megabytes(VOLUME['zip_bytes']) if VOLUME else 'Aproximadamente 170 MB (valor informado na documentação original)'
csv_tamanho = megabytes(VOLUME['csv_bytes_total']) if VOLUME else 'A confirmar com o ZIP original'
campos = inteiro(VOLUME['variaveis_analiticas']) if VOLUME else '9'
data_acesso = CONFIG['data_acesso_extracao_original'] or 'A confirmar pelo grupo'
integrantes = ', '.join(n.strip() for n in NOMES) or 'A confirmar pelo grupo'
if SHA != SHA_REFERENCIA or (VOLUME and (
    VOLUME['sha256'] != SHA or VOLUME['registros_processados'] != total
    or VOLUME['arquivo_zip'] != ZIP or len(VOLUME['particoes']) != len(auditoria)
)):
    raise ValueError('O ambiente, o volume e a auditoria devem corresponder à extração de referência.')
if VOLUME:
    arquivos = (
        'ambiente.txt', 'auditoria_anual.csv', 'fluxo.csv', 'comparacao.csv',
        'qualidade.csv', 'teste_principal.csv', 'ajuste_mh.csv', 'sensibilidade.csv',
        'por_idade.csv', 'por_sexo.csv', 'limites_historico.csv', 'estratos.csv',
        '02_cobertura.png', '04_exposicao.png', '06_idade.png',
    )
    for nome in arquivos:
        with (RESULTADOS / nome).open('rb') as arquivo:
            sha = file_digest(arquivo, 'sha256').hexdigest()
        if sha != VOLUME['arquivos_resultado'].get(nome):
            raise ValueError(f'{nome} diverge do manifesto. Execute o notebook inteiro antes de gerar o relatório.')
pendencias = [
    rotulo for preenchido, rotulo in (
        (NOMES, 'nomes completos'),
        (CONFIG['github'], 'link do repositório'),
        (CONFIG['video'], 'link do vídeo'),
        (CONFIG['data_acesso_extracao_original'], 'data de acesso à extração'),
        (VOLUME, 'medidas exatas da base'),
    ) if not preenchido
]
limites = csv('limites_historico')
limite_dif = limites[-1]
estratos = csv('estratos')
ors_estratos = [float(linha['OR estrato']) for linha in estratos]
pct_principal = 100 * principal / sum(int(grupo['n']) for grupo in qualidade)
p_valor = 'p &lt; 0,001' if teste['log10(p)'] < -3 else f'p = {decimal(10**teste["log10(p)"], 4)}'

def gerar_readme():
    lista = '\n'.join(f'- {nome}' for nome in CONFIG['integrantes']) or '- Preencher os nomes completos dos integrantes.'
    extracao = f"[Arquivo da extração original]({CONFIG['link_extracao_original']})" if CONFIG['link_extracao_original'] else 'A página oficial é a referência pública do dataset. Para reproduzir os resultados, obtenha do grupo a cópia identificada pelo SHA-256 abaixo.'
    texto = f"""# Tabagismo e câncer de pulmão nos registros hospitalares

**AV3 · Análises de Negócios com Uso de Big Data**

O projeto analisa a associação entre histórico de tabagismo e tumores de brônquios e pulmões (C34) nos Registros Hospitalares de Câncer (RHC/INCA). O objetivo de gestão é avaliar se a completude do histórico permite comparar os grupos e identificar onde revisar a qualidade do preenchimento.

## Integrantes

{lista}

## Fonte e volume

- **Dataset:** Registros Hospitalares de Câncer, exportação do [Tabulador Hospitalar do INCA]({TABULADOR}), na opção **Download Tabulador Hospitalar**. Essa página é o endereço público do dataset. O serviço gera o ZIP na sessão atual e disponibiliza dados que podem ser atualizados.
- **Extração usada:** `{ZIP}`, com 24 arquivos anuais `rhcAAAA.csv` de 2000 a 2024, sem 2022, pelo ano da primeira consulta hospitalar. {extracao}
- **Data de acesso à extração original:** {data_acesso}. A página oficial do Tabulador foi consultada em 02/12/2026.
- **SHA-256 de referência:** `{SHA}`.
- **Volume efetivamente lido e auditado:** {inteiro(total)} registros em {len(auditoria)} arquivos. As linhas completas alimentaram a auditoria de duplicidades. Foram selecionadas {campos} variáveis analíticas. A comparação principal usou {inteiro(principal)} registros com histórico conhecido.
- **Variáveis de origem (nomes distintos):** {originais}. Os cabeçalhos incluem três nomes repetidos, documentados em `resultados_av3/cabecalhos.csv`.
- **Tamanho total:** ZIP — {zip_tamanho}. Soma dos CSVs descompactados — {csv_tamanho}.
- **Formato:** preservamos o CSV distribuído pelo Tabulador dentro do ZIP. A leitura anual com agregação incremental limita o uso de memória. O notebook exporta `resultados_av3/volume_base.json` com tamanhos em bytes, registros lidos e contagem de colunas por partição.

## Reproduzir

1. Obtenha o ZIP identificado acima. No Tabulador, use **Download** e **Download Tabulador Hospitalar**. Selecione **Todos os estados** e o período da extração para consultar a origem. Para reproduzir a análise, confira o SHA-256 da sua cópia (Linux: `sha256sum arquivo.zip`; macOS: `shasum -a 256 arquivo.zip`; PowerShell: `Get-FileHash arquivo.zip -Algorithm SHA256`). O notebook confere o SHA-256 antes de processar o arquivo. Uma extração diferente requer nova validação da análise.
2. Coloque o ZIP, ainda compactado, em `dados/` na raiz do projeto. Se estiver em outro local, defina o caminho em `CAMINHO_ZIP` na primeira célula ou na variável de ambiente `AV3_ZIP`.
3. Use Python 3.12 ou 3.13 em um ambiente virtual e instale as dependências com `python -m pip install -r requirements.txt`. A execução histórica registra `{AMBIENTE[2]}`. O arquivo de dependências indica o ambiente necessário para executar o notebook e gerar o PDF.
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

Entre os registros com histórico conhecido, o consumo habitual anterior ou atual foi mais frequente em C34 ({percentual(c34['Expostos (%)'])}) do que nos demais tumores elegíveis ({percentual(outros['Expostos (%)'])}). A cobertura hospitalar desigual e a falta de histórico em mais da metade dos registros elegíveis limitam a interpretação. Os limites calculados para o conjunto elegível incluem diferenças negativas e positivas.
"""
    (RAIZ / 'README.md').write_text(texto, encoding='utf-8')

TINTA = colors.HexColor('#172b38')
VERDE = colors.HexColor('#176357')
CINZA = colors.HexColor('#465b66')
LINHA = colors.HexColor('#d9e3e7')
FUNDO = colors.HexColor('#edf5f2')
MARGEM = 48
LARGURA = A4[0] - 2 * MARGEM
estilos = {
    'titulo': ParagraphStyle('titulo', fontName='Helvetica-Bold', fontSize=31, leading=34, textColor=TINTA, spaceAfter=13),
    'secao': ParagraphStyle('secao', fontName='Helvetica-Bold', fontSize=23, leading=27, textColor=TINTA, spaceAfter=13),
    'sub': ParagraphStyle('sub', fontName='Helvetica-Bold', fontSize=13, leading=16, textColor=VERDE, spaceBefore=9, spaceAfter=5, keepWithNext=True),
    'corpo': ParagraphStyle('corpo', fontName='Helvetica', fontSize=10.8, leading=15.2, textColor=TINTA, spaceAfter=8),
    'meta': ParagraphStyle('meta', fontName='Helvetica', fontSize=10, leading=14, textColor=CINZA, spaceAfter=4),
    'nota': ParagraphStyle('nota', fontName='Helvetica', fontSize=9, leading=12.5, textColor=CINZA, spaceAfter=7),
    'celula': ParagraphStyle('celula', fontName='Helvetica', fontSize=9.6, leading=13, textColor=TINTA),
    'numero': ParagraphStyle('numero', fontName='Helvetica', fontSize=9.6, leading=13, textColor=TINTA, alignment=TA_RIGHT),
}
blocos = []

def par(texto, estilo='corpo'):
    blocos.append(Paragraph(texto, estilos[estilo]))

def link(url, rotulo):
    if not url:
        return escape(rotulo)
    if not url.startswith(('https://', 'http://')):
        raise ValueError(f'Informe um link HTTP ou HTTPS para {rotulo}.')
    return f'<link href={quoteattr(url)} color="#176357"><u>{escape(rotulo)}</u></link>'

def tabela(linhas, larguras, numericas=(), padding=6):
    celulas = []
    for i, linha in enumerate(linhas):
        celulas.append([
            Paragraph(f'<b>{escape(str(valor))}</b>' if i == 0 else escape(str(valor)),
                      estilos['numero' if j in numericas else 'celula'])
            for j, valor in enumerate(linha)
        ])
    t = Table(celulas, colWidths=[LARGURA * p for p in larguras], repeatRows=1, hAlign='LEFT')
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), FUNDO),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('BOTTOMPADDING', (0, 0), (-1, -1), padding),
        ('TOPPADDING', (0, 0), (-1, -1), padding),
        ('LEFTPADDING', (0, 0), (-1, -1), 8),
        ('RIGHTPADDING', (0, 0), (-1, -1), 8),
        ('LINEBELOW', (0, 0), (-1, -1), 0.35, LINHA),
    ]))
    blocos.extend((t, Spacer(1, 6)))

def figura(nome, legenda, max_height):
    caminho = str(RESULTADOS / nome)
    iw, ih = ImageReader(caminho).getSize()
    escala = min(LARGURA / iw, max_height / ih)
    blocos.append(Image(caminho, width=iw * escala, height=ih * escala, hAlign='CENTER'))
    par(legenda, 'nota')

def pagina(titulo):
    blocos.append(PageBreak())
    par(titulo, 'secao')

def rodape(canvas, doc):
    canvas.setStrokeColor(LINHA)
    canvas.line(MARGEM, 43, A4[0] - MARGEM, 43)
    canvas.setFillColor(CINZA)
    canvas.setFont('Helvetica', 8)
    canvas.drawString(MARGEM, 28, 'AV3  /  Análises de Negócios com Uso de Big Data')
    canvas.drawRightString(A4[0] - MARGEM, 28, str(doc.page))

def gerar_pdf():
    par('TRABALHO AVALIATIVO · AV3', 'sub')
    par('Tabagismo e câncer de pulmão nos registros hospitalares', 'titulo')
    par('Disciplina · Análises de Negócios com Uso de Big Data', 'meta')
    par(f'Integrantes · {escape(integrantes)}', 'meta')
    github = link(CONFIG['github'], 'Abrir repositório no GitHub' if CONFIG['github'] else 'GitHub a confirmar')
    video = link(CONFIG['video'], 'Assistir ao vídeo' if CONFIG['video'] else 'Vídeo a confirmar')
    par(f'{github} &nbsp; | &nbsp; {video}', 'meta')
    if pendencias:
        par(f'<b>Versão para revisão.</b> Pendências para envio: {escape(", ".join(pendencias))}.', 'nota')
    blocos.append(Spacer(1, 10))
    par('Resumo', 'sub')
    par(f'Entre os registros com histórico conhecido, <b>{percentual(c34["Expostos (%)"])}</b> dos tumores de brônquios e pulmões (C34) tinham histórico de consumo habitual anterior ou atual, ante <b>{percentual(outros["Expostos (%)"])}</b> dos demais tumores malignos elegíveis. A diferença foi de <b>{decimal(dif)} pontos percentuais</b> [1].')
    par(f'A comparação usou {inteiro(principal)} registros ({percentual(pct_principal)} dos elegíveis). Nos tumores elegíveis, o histórico era indeterminado em {percentual(qualidade[0]["% indeterminado"])} dos registros C34 e {percentual(qualidade[1]["% indeterminado"])} dos demais. Uma prioridade para a gestão dos registros é revisar a completude do campo antes de usá-lo em comparações entre hospitais ou períodos [1].')
    par('Questão de gestão e base selecionada', 'sub')
    par('Com que frequência o consumo habitual anterior ou atual aparece em C34 e em outros tumores, e até que ponto a falta de histórico compromete essa comparação? A unidade de análise é o registro hospitalar de tumor. A base real foi escolhida pelo volume, pela pertinência à gestão da informação oncológica e pela presença de problemas de preenchimento [2].')
    tabela([
        ('Origem e volume', 'Extração analisada'),
        ('Fonte e período', 'RHC/INCA · primeira consulta de 2000 a 2024, sem 2022'),
        ('Arquivo e partições', f'{ZIP} · {len(auditoria)} CSVs anuais'),
        ('Registros lidos e auditados', inteiro(total)),
        ('Variáveis', f'{originais} (origem) · {campos} analíticas'),
        ('Tamanho do ZIP', zip_tamanho),
        ('Tamanho total dos CSVs', csv_tamanho),
        ('Data de acesso à extração original', data_acesso),
    ], (.37, .63))
    par(f'Fonte oficial [2]. {link(TABULADOR, "Tabulador Hospitalar do INCA")}. '
        + (link(CONFIG['link_extracao_original'], 'Abrir extração original') if CONFIG['link_extracao_original'] else 'O ZIP utilizado está identificado pelo SHA-256 na seção Como reproduzir.'), 'nota')

    pagina('Importação e preparação')
    par('O notebook abre o ZIP e processa uma partição anual por vez. Os CSVs, em Latin-1 e separados por ponto e vírgula, são lidos preservando códigos e vazios. A auditoria confere cabeçalhos e ano da consulta, conta repetições pelos valores de todos os campos lidos e agrega as combinações necessárias à análise. Preservamos o formato disponibilizado pelo Tabulador. O processamento por partição reduz a memória necessária [1].')
    par('Limpeza, tratamento e normalização', 'sub')
    par(f'<b>Códigos e tipos.</b> Removemos espaços, ajustamos a caixa e retiramos pontos do código topográfico. O filtro reteve registros com comportamento /3 (maligno primário) e localização que passou pela triagem sintática. C76 e C80 foram excluídos. A triagem verifica a forma do código. A validação clínica depende do dicionário da versão e da conferência dos códigos [4]. Ano e idade foram convertidos para valores numéricos. Foram auditadas {inteiro(idade_zero)} ocorrências de idade zero ({percentual(100 * idade_zero / total)} dos registros originais). A concentração de zeros torna essa idade pouco informativa para a estratificação. Idades inteiras de 1 a 120 formaram os estratos. Os demais registros puderam entrar na comparação principal.')
    par(f'<b>Histórico e repetições.</b> Os códigos 2 e 3 definiram exposição e o código 1 indicou ausência de consumo habitual. Demais códigos ficaram indeterminados, sem imputação. O manual do RHC descreve os códigos de tabagismo. O código 0 permanece sem definição confirmada para a versão [2]. A auditoria marcou {inteiro(repetidos)} ocorrências adicionais de linhas integralmente iguais na base. A análise principal manteve essas linhas, que podem corresponder a registros distintos. A sensibilidade manteve apenas a primeira ocorrência de cada linha dentro do arquivo anual.')
    par('<b>Escala.</b> O teste e o ajuste operam sobre contagens por categoria. A padronização de escalas numéricas, como a transformação por média e desvio-padrão, é dispensável para esses métodos.')
    tabela([('Etapa ou exclusão', 'Registros'), *[(chave.replace(' (amostra principal)', '').replace('Malignos com local de origem conhecido e válido', 'Malignos após triagem da localização de origem'), inteiro(valor)) for chave, valor in fluxo.items()]], (.72, .28), (1,), padding=4)
    par('Tabela 1. O fluxo cobre toda a extração, sem amostragem na preparação. O recorte principal contém os casos elegíveis cujo histórico é conhecido. Fonte [1], fluxo.csv.', 'nota')
    par('<b>Variáveis usadas.</b> UFUH (UF da unidade hospitalar), ANOCONS (ano da primeira consulta), ANODIAG (ano de diagnóstico), LOCTUPRI (localização primária), TIPOHIST (tipo e comportamento), TABAGISM (histórico de tabagismo), SEXO, IDADE e ANALITIC (classificação do caso). Os três nomes de campo repetidos no cabeçalho não estavam entre essas variáveis [1].')
    par('<b>Recorte principal.</b> A exigência de histórico conhecido viabiliza a classificação da exposição. A exclusão dos indeterminados pode mudar a composição dos tumores comparados, como examinado na página seguinte.')

    pagina('Qualidade e cobertura dos dados')
    figura('02_cobertura.png', 'Figura 1. Quantidade de registros e UFs das unidades hospitalares por ano da primeira consulta. Os dados da extração apresentam lacuna em 2022. Fonte [1], auditoria_anual.csv.', 220)
    por_ano = {int(g['ano']): g for g in auditoria}
    par(f'Em 2021 havia registros de {por_ano[2021]["ufs"]} UFs, ante {por_ano[2023]["ufs"]} em 2023 e {por_ano[2024]["ufs"]} em 2024. Os volumes anuais refletem a cobertura da extração. A UF se refere ao hospital. A base registra presença de unidades informantes e não informa, por si só, a proporção de hospitais cobertos [1, 2].')
    par(f'Dos {inteiro(sum(int(g["n"]) for g in qualidade))} registros elegíveis, {inteiro(excluidos)} tinham histórico indeterminado. O percentual foi de {percentual(qualidade[0]["% indeterminado"])} em C34 e {percentual(qualidade[1]["% indeterminado"])} entre os demais tumores [1].')
    tabela([
        ('Medida no conjunto elegível', 'Limite inferior', 'Limite superior'),
        *[(g['medida'], limite(g["limite_inferior"], g["unidade"]), limite(g["limite_superior"], g["unidade"])) for g in limites],
    ], (.47, .26, .27), (1, 2))
    par('Tabela 2. Limites lógicos quando todos os históricos indeterminados de cada grupo são tratados, nos extremos, como expostos ou sem uso habitual. Os cenários supõem que a classificação binária seja aplicável a todos os históricos indeterminados. São limites aritméticos, sem imputação ou cálculo de intervalo de confiança. Fonte [1], limites_historico.csv.', 'nota')
    par(f'A diferença no conjunto elegível pode variar de {decimal(limite_dif["limite_inferior"])} a {decimal(limite_dif["limite_superior"])} pontos percentuais sob esses extremos. Como o intervalo inclui valores dos dois lados de zero, o sentido da diferença permanece indeterminado para o conjunto elegível. A análise principal se restringe aos históricos conhecidos.')

    pagina('Associação entre históricos conhecidos')
    figura('04_exposicao.png', 'Figura 2. Distribuição de exposição entre os registros com histórico conhecido. Fonte [1], comparacao.csv.', 198)
    par('Comparação entre históricos conhecidos', 'sub')
    tabela([
        ('Tipo de tumor', 'Expostos', 'Sem uso habitual', 'Total', '% expostos'),
        *[(g['grupo'], inteiro(g['Exposto']), inteiro(g['Sem uso habitual']), inteiro(g['Total']), percentual(g['Expostos (%)'])) for g in comparacao],
    ], (.28, .16, .21, .17, .18), (1, 2, 3, 4))
    par('Tabela 3. Exposição corresponde ao consumo habitual anterior ou atual. Fonte [1], comparacao.csv.', 'nota')
    par('O teste qui-quadrado de Pearson avaliou a hipótese de independência entre o histórico habitual e o grupo de tumor (H0, OR igual a 1), com hipótese alternativa de associação e nível de significância de 5%. O teste foi calculado com as contagens da tabela 2 × 2 e sem correção de continuidade [3].')
    par(f'O teste produziu qui-quadrado de <b>{decimal(teste["qui2"])}</b>, com 1 grau de liberdade e <b>{p_valor}</b>. A razão de chances (OR) bruta foi <b>{decimal(teste["OR"])}</b> (IC95% nominal de {decimal(teste["IC95 inferior"])} a {decimal(teste["IC95 superior"])} pelo método log-Wald). O resultado rejeita H0 sob as premissas do teste. A falta de um identificador individual impede confirmar a independência dos registros. O p-valor e o intervalo devem ser lidos como nominais [1].')
    par('A OR foi calculada por ad/bc, com a, b, c e d iguais às quatro contagens da Tabela 3 na ordem de leitura por linha. Ela compara as chances de exposição entre grupos de tumor dentro do recorte analisado.')

    pagina('Estratificação e sensibilidade')
    masc, masc_outros, fem, fem_outros = sexo
    par(f'C34 teve maior proporção de exposição em ambos os sexos registrados. Entre os homens, foram {percentual(masc["% expostos"], 1)} em C34 e {percentual(masc_outros["% expostos"], 1)} nos demais tumores. Entre as mulheres, {percentual(fem["% expostos"], 1)} e {percentual(fem_outros["% expostos"], 1)}, respectivamente [1].')
    pico = max((g for g in idade if g['grupo'] == c34['grupo']), key=lambda g: float(g['% expostos']))
    figura('06_idade.png', f'Figura 3. Proporção exposta entre registros com idade válida e histórico conhecido. Em C34, o maior valor observado foi {percentual(pico["% expostos"], 1)} na faixa de {pico["estrato"]} anos (n = {inteiro(pico["n"])}). Fonte [1], por_idade.csv.', 220)
    tabela([
        ('Cenário', 'Registros', 'OR bruta', 'IC95% nominal'),
        *[(g[''], inteiro(g['n']), decimal(g['OR']), f'{decimal(g["IC95 inferior"])}–{decimal(g["IC95 superior"])}') for g in cenarios],
    ], (.43, .19, .16, .22), (1, 2, 3))
    par('Tabela 4. Os cenários examinam o efeito das repetições exatas, da classificação analítica, da cobertura temporal e da disponibilidade de idade e sexo. Fonte [1], sensibilidade.csv.', 'nota')
    par(f'Nos {inteiro(ajuste["N ajuste"])} registros com idade e sexo informativos, a OR bruta de {decimal(ajuste["OR bruta no subconjunto"])} passou a {decimal(ajuste["OR MH"])} com o ajuste exploratório de Mantel–Haenszel. A comparação usa o mesmo subconjunto antes e depois do ajuste. As ORs brutas permaneceram acima de 1 em todos os recortes testados. O ajuste resume {len(ors_estratos)} estratos, cujas ORs variaram de {decimal(min(ors_estratos))} a {decimal(max(ors_estratos))}. A mudança na OR após o ajuste, por si só, não mede o efeito do confundimento. A cobertura, o preenchimento e outros fatores podem influir na comparação [1].')

    pagina('Conclusões e reprodução')
    par('O histórico de consumo habitual de tabaco foi mais frequente nos registros C34 com informação válida, e a diferença persistiu com as mudanças de recorte avaliadas. Para a gestão do RHC, a elevada proporção indeterminada justifica auditar o preenchimento por hospital, ano e grupo de tumor antes de comparar serviços. O primeiro passo pode ser comparar a completude por UF do hospital e ano. Para localizar problemas por estabelecimento, a equipe do RHC precisa de dados com identificador da unidade. A revisão deve preservar as diferenças entre “não avaliado”, “não se aplica” e “sem informação”.')
    par('Limites da interpretação', 'sub')
    par('A cobertura hospitalar varia no tempo e por UF. A ausência do arquivo de 2022 restringe a série. Históricos indeterminados podem ter composição diferente dos conhecidos. A falta de identificador impede separar pessoas de múltiplos registros. O campo de tabagismo não informa dose ou duração, e o comparador inclui outros tumores que também podem estar relacionados ao tabaco. O desenho hospitalar permite descrever associação entre registros, com alcance limitado para inferir causalidade, incidência ou risco individual.')
    par('Como reproduzir', 'sub')
    par(f'Na raiz do repositório, instale <b>requirements.txt</b>, coloque o ZIP de referência em <b>dados/</b> e execute todas as células de <b>AV3_Cancer_Pulmao_Tabagismo.ipynb</b>. A execução histórica registra {escape(AMBIENTE[2])}. A leitura da base original gera <b>volume_base.json</b>, com o tamanho dos arquivos e a quantidade de variáveis. O README informa a ordem de execução e vincula cada resultado ao código. O script <b>relatorio/verificar_resultados.py</b> confere os agregados.')
    par(f'<b>Arquivo de referência</b> · {escape(ZIP)}<br/><b>SHA-256</b> · {escape(SHA)}', 'nota')
    par('Fontes', 'sub')
    par('[1] Notebook AV3 e saídas de <b>resultados_av3/</b> no repositório do projeto. As tabelas e figuras deste relatório derivam dos resultados registrados em ambiente.txt. Os limites de preenchimento foram calculados sobre os totais por grupo.', 'nota')
    par(f'[2] INCA. {link(INCA, "Registros Hospitalares de Câncer")}, {link(TABULADOR, "Tabulador Hospitalar")} e {link(MANUAL, "Manual do RHC (2010, item 45)")}. Página atual do Tabulador consultada em 02/12/2026.', 'nota')
    par(f'[3] SciPy. {link(SCIPY, "Documentação do teste qui-quadrado de contingência")}.', 'nota')
    par(f'[4] OMS. {link(CID_O, "Classificação Internacional de Doenças para Oncologia (CID-O)")}.', 'nota')
    doc = SimpleDocTemplate(
        str(RAIZ / 'Relatorio_AV3.pdf'), pagesize=A4, leftMargin=MARGEM - 6,
        rightMargin=MARGEM - 6, topMargin=49, bottomMargin=53,
        title='AV3 | Tabagismo e câncer de pulmão nos registros hospitalares',
        author=', '.join(NOMES),
        subject='Análises de Negócios com Uso de Big Data',
    )
    doc.build(blocos, onFirstPage=rodape, onLaterPages=rodape)

if __name__ == '__main__':
    parser = ArgumentParser(description='Gera o relatório e atualiza o README da AV3.')
    parser.add_argument('--final', action='store_true', help='Exige o preenchimento dos dados obrigatórios.')
    args = parser.parse_args()
    if args.final and pendencias:
        parser.error('Pendências para envio: ' + ', '.join(pendencias))
    gerar_pdf()
    gerar_readme()
    if pendencias:
        print('PDF de revisão. Pendências para envio: ' + ', '.join(pendencias))
