# Auditoria da AV3

## Resultados e interpretação

| Aspecto auditado | Correção ou verificação |
| --- | --- |
| Fluxo da base e denominadores | Conciliação de 24 partições, 4.723.133 registros brutos, 4.393.785 elegíveis, 2.542.325 históricos indeterminados e 1.851.460 históricos conhecidos. As quatro tabelas de completude foram reconciliadas com os totais por grupo. |
| Associação e recortes | Recalculados a proporção de exposição, a OR bruta, o qui-quadrado e o IC95% nominal da comparação principal. As cinco tabelas 2 × 2 dos cenários foram reconstruídas a partir das medidas salvas e reconciliadas. As ORs por faixa etária e sexo permitem verificar a faixa e o universo da OR ajustada. O recálculo integral do ajuste depende das contagens conjuntas, que o notebook revisado passa a exportar. |
| Falta de histórico | A versão revisada quantifica os limites aritméticos da diferença entre todos os elegíveis: −36,44 a +72,55 pontos percentuais sob classificações binárias extremas. A direção da diferença permanece indeterminada nesse conjunto. O resultado principal descreve os registros com histórico conhecido. |
| Cobertura, traçado e unidades | Cobertura anual em painéis com a mesma escala de tempo, lacuna explícita em 2022, eixo de exposição por idade corrigido e cenários de sensibilidade mostrados como comparações categóricas. O roteiro identifica que os recortes se sobrepõem. |
| Elegibilidade e inferência | O texto identifica a validação topográfica como sintática, distingue linhas repetidas de pacientes repetidos e explicita que o p-valor e o IC são nominais. O ajuste por idade e sexo resume estratos heterogêneos. |
| Origem e reexecução | Link oficial do Tabulador e referência do manual conferidos. O notebook verifica o SHA-256, audita o esquema e os tamanhos e só substitui as saídas com a execução concluída. O PDF confere os hashes dos arquivos em novas execuções. |

## Conferência da entrega

O PDF apresenta a disciplina, a questão de gestão, a origem da base, o tratamento, as análises e as conclusões. O README descreve a execução e vincula as saídas às etapas. O roteiro de 12 minutos segue as regras de participação e câmera, e os slides contêm notas de apoio.

Para refazer as checagens dos resultados agregados a partir da raiz, execute `python relatorio/verificar_resultados.py`. As checagens de execução do notebook usam uma base sintética isolada. A validação da base real linha a linha depende do ZIP original.

A versão de envio depende dos nomes completos do grupo, do GitHub, do vídeo e da data de acesso à extração. O arquivo original é necessário para medir os tamanhos exatos e a quantidade de variáveis de origem. O Tabulador gera exportações por sessão. O nome e o SHA-256 registrados identificam a versão analisada. O endereço específico da cópia original pode ser incluído se estiver disponível no grupo.

O professor deve conseguir abrir os dois links de entrega. A gravação e a confirmação de acesso dependem do vídeo e do repositório do grupo. O enunciado pede o envio de um único PDF no Canvas até 04/12/2026 às 12h, horário de Brasília.
