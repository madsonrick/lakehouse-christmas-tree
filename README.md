# Árvore de Natal em letras no Databricks

Uma árvore de Natal 3D que gira dentro de um notebook, desenhada só com letras.

![Árvore de Natal feita de letras, girando](arvore_natal.gif)

## Como rodar

1. No Databricks, vá em **Workspace > Create > Git folder** e cole o endereço deste repositório.
2. Abra `arvore_natal_databricks.ipynb` e conecte ao **Serverless**.
3. Rode a célula de código.

A mensagem, o tempo da volta e o tamanho da tela ficam no começo da célula.

## Como funciona

1. O `numpy` monta a cena com cerca de 88 mil pontos 3D: copa, festão, bolas, estrela e presentes.
2. Para cada um dos 240 quadros, o código gira os pontos, calcula a luz e escolhe uma letra e um tom para cada posição da tela. Quanto mais luz, mais "cheia" a letra.
3. Os quadros são compactados e enviados ao navegador com `displayHTML`. Um trecho curto de JavaScript só os reproduz a 30 quadros por segundo.

Os quadros são calculados antes porque redesenhar a saída da célula a cada quadro não daria uma animação fluida. O notebook não usa Spark.

## Inspiração

A ideia veio de um [vídeo de luca_radez](https://www.instagram.com/reel/DhTy-PFA0Lq/). O código deste repositório foi escrito do zero, com ajuda do Claude.
