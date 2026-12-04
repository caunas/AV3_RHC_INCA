"""Executa uma cópia em memória do notebook com dados inteiramente sintéticos.

Uso na raiz do projeto, com as dependências instaladas:
    python validacao/testar_notebook.py

O teste usa um diretório temporário e preserva os resultados do projeto.
"""
import csv
import hashlib
import io
import json
import os
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import nbformat
from nbclient import NotebookClient
from nbclient.exceptions import CellExecutionError

PROJETO = Path(__file__).resolve().parents[1]
NOTEBOOK = PROJETO / 'AV3_Cancer_Pulmao_Tabagismo.ipynb'
COLUNAS = [
    'UFUH', 'ANOCONS', 'ANODIAG', 'LOCTUPRI', 'TIPOHIST', 'TABAGISM',
    'SEXO', 'IDADE', 'ANALITIC', 'CONSDIAG', 'CONSDIAG',
]


def sha256(arquivo):
    return hashlib.sha256(arquivo.read_bytes()).hexdigest()


def criar_fixture(arquivo):
    n = c34 = conhecidos_c34 = bytes_csv = 0
    with ZipFile(arquivo, 'w') as zip_ref:
        for ano in sorted(set(range(2000, 2025)) - {2022}):
            fluxo = io.StringIO(newline='')
            escritor = csv.writer(fluxo, delimiter=';')
            escritor.writerow(COLUNAS)
            for topografia, tabagismo, sexo, idade, analitico in product(
                ('C34.1', 'C50.0'), ('1', '2', '3', '4', '8', '9', '0'),
                ('1', '2'), (0, 21, 43, 51, 61, 71, 81), ('false', 'true'),
            ):
                linha = ['BA', ano, ano, topografia, '8000/3', tabagismo, sexo, idade, analitico, '0', '0']
                vezes = 2 if topografia == 'C34.1' and tabagismo in ('2', '3') else 1
                escritor.writerows([linha] * vezes)
                n += vezes
                c34 += vezes if topografia == 'C34.1' else 0
                conhecidos_c34 += vezes if topografia == 'C34.1' and tabagismo in ('1', '2', '3') else 0
            bytes_particao = fluxo.getvalue().encode('latin1')
            zip_ref.writestr(f'particoes/rhc{ano}.csv', bytes_particao)
            bytes_csv += len(bytes_particao)
    return n, c34, conhecidos_c34, bytes_csv


def executar(notebook, pasta):
    recursos = {'metadata': {'path': str(pasta)}}
    env = dict(os.environ, MPLBACKEND='Agg', AV3_ZIP='')
    return NotebookClient(notebook, kernel_name='python3', timeout=120, resources=recursos).execute(env=env)


def testar():
    nb = nbformat.read(NOTEBOOK, as_version=4)
    nbformat.validate(nb)
    with TemporaryDirectory(prefix='av3-teste-') as caminho:
        pasta = Path(caminho)
        dados = pasta / 'dados'
        dados.mkdir()
        arquivo = dados / 'base sintética renomeada.ZIP'
        n, c34, conhecidos_c34, bytes_csv = criar_fixture(arquivo)
        resultados = pasta / 'resultados_av3'
        resultados.mkdir()
        preservado = resultados / 'preservar.txt'
        preservado.write_text('versão anterior', encoding='utf-8')
        try:
            executar(nb, pasta)
        except CellExecutionError as erro:
            assert 'SHA-256' in erro.evalue
        else:
            raise AssertionError('O notebook aceitou uma extração com SHA-256 diferente.')
        assert [p.name for p in resultados.iterdir()] == [preservado.name]

        # Configura somente a cópia em memória para que o pipeline possa usar a fixture.
        nb = nbformat.read(NOTEBOOK, as_version=4)
        nb.cells[1].source = nb.cells[1].source.replace(
            '5860ffba324cd0bc8abc981194c8c3231a4e595beac9033cbb5e699de6a8966f', sha256(arquivo),
        )
        checagens = next(c for c in nb.cells if c.cell_type == 'code' and 'def testar_consistencia' in c.source)
        for real, sintetico in ((4723133, n), (201992, c34), (99412, conhecidos_c34)):
            checagens.source = checagens.source.replace(f'=={real}', f'=={sintetico}')
        nb.cells.append(nbformat.v4.new_code_cell("""
from unittest.mock import patch

antes = {f.name: sha256_arquivo(f) for f in SAIDA.iterdir() if f.is_file()}
rename_original = Path.rename

def falhar_na_publicacao(pasta, destino):
    if pasta.name == 'nova':
        raise OSError('falha simulada na substituição dos resultados')
    return rename_original(pasta, destino)

with patch.object(Path, 'rename', falhar_na_publicacao):
    try:
        publicar_resultados()
    except OSError as erro:
        assert 'falha simulada' in str(erro)
    else:
        raise AssertionError('A falha esperada não ocorreu.')
depois = {f.name: sha256_arquivo(f) for f in SAIDA.iterdir() if f.is_file()}
assert antes == depois
assert not (SAIDA.parent / '.av3-publicacao.lock').exists()
"""))
        executar(nb, pasta)
        manifesto = json.loads((resultados / 'volume_base.json').read_text(encoding='utf-8'))
        assert manifesto['arquivo_zip'] == arquivo.name
        assert manifesto['sha256'] == sha256(arquivo)
        assert manifesto['zip_bytes'] == arquivo.stat().st_size
        assert manifesto['csv_bytes_total'] == bytes_csv
        assert manifesto['registros_processados'] == n
        assert manifesto['variaveis_distintas_na_base'] == 10
        assert manifesto['variaveis_analiticas'] == 9
        assert len(manifesto['particoes']) == 24
        assert all(p['colunas_no_csv'] == 11 for p in manifesto['particoes'])
        assert len(list(resultados.glob('*.png'))) == 7
        assert len((resultados / 'checagens.txt').read_text(encoding='utf-8').splitlines()) == 14
        assert preservado.read_text(encoding='utf-8') == 'versão anterior'
        assert all(sha256(resultados / nome) == digest for nome, digest in manifesto['arquivos_resultado'].items())
        with (resultados / 'estratos.csv').open(encoding='utf-8', newline='') as arquivo_csv:
            linhas = list(csv.DictReader(arquivo_csv))
        assert len(linhas) == 12
        assert all(sum(int(linha[c]) for c in ('a', 'b', 'c', 'd')) == int(linha['n']) for linha in linhas)
        print(f'Notebook validado em kernel Jupyter com {n:,} linhas sintéticas em 24 CSVs.')
        print('Confirmados o bloqueio por SHA-256, os 7 gráficos, as 14 checagens e a recuperação após falha.')


if __name__ == '__main__':
    testar()
