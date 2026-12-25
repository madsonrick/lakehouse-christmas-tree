# Árvore de Natal em letras

Uma árvore de Natal 3D que gira, desenhada só com letras. Roda num notebook do Databricks ou numa janela no PC.

![Árvore de Natal feita de letras, girando](arvore_natal.gif)

## Como rodar no Databricks

1. No Databricks, vá em **Workspace > Create > Git folder** e cole o endereço deste repositório.
2. Abra `arvore_natal_databricks.ipynb` e conecte ao **Serverless**.
3. Rode a célula de código.

A mensagem, o tempo da volta e o tamanho da tela ficam no começo da célula.

## Como rodar no PC

Baixe o `arvore_natal.py` e, na pasta dele, rode:

```
python -m pip install numpy pygame-ce
python arvore_natal.py
```

No Linux, se o `pip` for bloqueado pelo sistema, use um ambiente virtual:

```
python3 -m venv venv
venv/bin/pip install numpy pygame-ce
venv/bin/python arvore_natal.py
```

Teclas: **F** tela cheia, **Espaço** pausa, **setas esquerda e direita** velocidade, **Esc** sai.

## Como funciona

1. O `numpy` monta a cena com cerca de 88 mil pontos 3D: copa, festão, bolas, estrela e presentes.
2. Para cada um dos 240 quadros, o código gira os pontos, calcula a luz e escolhe uma letra e um tom para cada posição da tela. Quanto mais luz, mais "cheia" a letra.
3. No Databricks, os quadros são compactados e enviados ao navegador com `displayHTML`. Um trecho curto de JavaScript só os reproduz a 30 quadros por segundo.

No notebook, os quadros são calculados antes porque redesenhar a saída da célula a cada quadro não daria uma animação fluida. O notebook não usa Spark.

No PC, a cena é a mesma, mas a janela é desenhada em Python com `pygame-ce`, sem navegador nem JavaScript.

## Inspiração

A ideia veio de um [vídeo de luca_radez](https://www.instagram.com/reel/DhTy-PFA0Lq/). O código deste repositório foi escrito do zero, com ajuda do Claude.
