# Roteiro do vídeo da AV3

**Duração planejada de 12 minutos.** O enunciado aceita vídeos de 10 a 15 minutos. Pelo menos metade do grupo, com arredondamento para cima, deve explicar o trabalho com a câmera ligada durante a própria fala. O grupo pode ter até cinco integrantes.

| Integrantes | Mínimo de apresentadores |
| --- | --- |
| 1 | 1 |
| 2 | 1 |
| 3 | 2 |
| 4 | 2 |
| 5 | 3 |

## Sequência de gravação

Abra o arquivo `Apresentacao_AV3.pptx` em modo de apresentação e deixe o notebook, o README e as tabelas já abertos para alternar durante a gravação. Os slides incluem notas com as falas de apoio.

| Tempo | O que mostrar | O que explicar |
| --- | --- | --- |
| 0:00–1:30 | Slides 1–2 | Apresentem os nomes completos do grupo. Situem a análise no RHC/INCA e definam C34 como brônquios e pulmões. A comparação é entre registros de tumores. Expliquem a pergunta sobre associação e o objetivo de avaliar se a completude sustenta comparações para a gestão. |
| 1:30–4:00 | Slide 3 e notebook | Mostrem como o código localiza o ZIP, valida e lê um CSV anual por vez e agrega os dados. Partam de 4.723.133 registros brutos, 4.393.785 elegíveis e 1.851.460 com histórico conhecido. Expliquem os códigos 1–3, o tratamento da idade zero e a decisão sobre as repetições exatas. Mostrem a padronização de categorias e expliquem por que o teste trabalha com contagens. |
| 4:00–6:00 | Slide 4, `qualidade.csv` e `auditoria_anual.csv` | Mostrem 2.542.325 históricos indeterminados entre os elegíveis. Comparem 50,78% em C34 com 58,20% nos demais, usando o total de cada grupo elegível. Expliquem a lacuna de 2022 e a queda no número de UFs representadas, de 27 em 2021 para duas em 2023 e uma em 2024. |
| 6:00–8:30 | Slides 5–6 e `comparacao.csv` | Comparem 80.532 de 99.412 registros C34 (81,01%) com 758.998 de 1.752.048 dos demais (43,32%). A diferença é de 37,69 pontos percentuais. Expliquem o teste de independência, a OR de 5,58 e por que o IC de 95% e o p-valor são nominais. |
| 8:30–10:30 | Slide 7, `sensibilidade.csv` e `ajuste_mh.csv` | Digam quais recortes foram usados e que eles podem se sobrepor. Comparem a OR bruta de 5,58 à ajustada de 5,08 dentro do mesmo subconjunto, com idade e sexo conhecidos (1.827.549 registros). Expliquem que o ajuste é exploratório e a falta de informação continua sendo uma limitação. |
| 10:30–12:00 | Slides 8–9 e README | Mostrem que, em todos os elegíveis, a diferença pode ir de −36,44 a +72,55 pontos percentuais sob cenários extremos de exposição nos indeterminados. Digam que são limites aritméticos de cenários hipotéticos. Proponham revisar a completude por UF da unidade, ano e tipo de tumor, com detalhamento por hospital quando houver identificadores. Expliquem o alcance da associação hospitalar. Mostrem o README, o nome e o SHA-256 do ZIP de referência e a localização das tabelas e dos gráficos gerados pelo notebook. |

Para dois apresentadores, uma divisão possível é 0:00–6:00 e 6:00–12:00. Para três, usem 0:00–4:00, 4:00–8:30 e 8:30–12:00. Ajustem a divisão ao grupo e confirmem no ensaio que cada apresentador explica uma parte do trabalho.

## Conferência da gravação

- Confiram a duração pela versão publicada e assistam às transições, com atenção ao áudio e à leitura dos números.
- Mantenham a câmera de quem está falando em uma posição que preserve os títulos, gráficos e denominadores. Revisem as legendas automáticas, se estiverem habilitadas.
- Registrem os links do vídeo e do GitHub no PDF da AV3. Abram ambos em janela privada ou com uma conta com o mesmo acesso do professor e verifiquem se o vídeo reproduz e o repositório abre sem solicitar permissão.
- Enviem somente o relatório final em PDF pelo Canvas.
