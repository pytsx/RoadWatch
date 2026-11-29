# RoadWatch

O RoadWatch detecta e conta veículos em imagens, vídeos e câmeras rodoviárias da Caltrans. Este guia explica como baixar, instalar, executar, testar e treinar o projeto.

## 1. Baixe o projeto

Na página do projeto no GitHub, clique em **Code → Download ZIP**. Extraia o arquivo e abra a pasta do RoadWatch.

Confira se a pasta contém `requirements.txt` e `runs/train/weights/best.pt`. Na barra de endereço da pasta, digite `powershell` e pressione **Enter**.

## 2. Instale

Instale o [Python 3.12](https://www.python.org/downloads/). No PowerShell aberto na pasta do projeto, execute:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

A instalação é feita uma vez. Aguarde o comando terminar.

## 3. (Opcional) Prepare os dados e treine o modelo

Se quiser apenas usar o RoadWatch, pule esta etapa. O projeto já inclui o modelo treinado em `runs/train/weights/best.pt`.

Baixe os dois arquivos do COCO 2017:

- [Imagens val2017.zip (816 MB)](https://images.cocodataset.org/zips/val2017.zip)
- [Anotações annotations_trainval2017.zip (241 MB)](https://images.cocodataset.org/annotations/annotations_trainval2017.zip)

Salve os arquivos ZIP, sem extraí-los, na pasta Downloads do Windows. Prepare o conjunto de dados:

```powershell
.\.venv\Scripts\python.exe -m training.prepare --annotations "$env:USERPROFILE\Downloads\annotations_trainval2017.zip" --images "$env:USERPROFILE\Downloads\val2017.zip"
```

Treine o modelo YOLO11n por 6 épocas usando CPU:

```powershell
.\.venv\Scripts\python.exe -m training.run train --epochs 6 --imgsz 320 --batch 12 --device cpu
```

O treino baixa automaticamente o arquivo inicial `yolo11n.pt`. O novo modelo será salvo em `runs/train/weights/best.pt`. Se já existir um treino nessa pasta, o Ultralytics poderá salvar o novo resultado em `runs/train2` ou em outra pasta numerada.

Avalie o modelo no conjunto de teste:

```powershell
.\.venv\Scripts\python.exe -m training.run test --weights runs/train/weights/best.pt --imgsz 320 --batch 12 --device cpu
```

Os resultados ficam em `runs/test`. O treino em CPU pode levar alguns minutos. Para usar uma GPU NVIDIA, instale a versão CUDA do PyTorch pelo [seletor oficial](https://pytorch.org/get-started/locally/) e substitua `--device cpu` por `--device 0`.

## 4. Inicie o RoadWatch

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Abra [http://127.0.0.1:8000](http://127.0.0.1:8000) no Chrome ou Edge. A página deve indicar **Modelo carregado**. Deixe o PowerShell aberto enquanto usa o sistema.

## 5. Teste com o vídeo incluído

O projeto inclui `demo/cars-passing-at-night.webm`. Não é necessário baixar esse vídeo separadamente.

1. Na página do RoadWatch, selecione o vídeo dentro da pasta `demo`.
2. Arraste sobre a imagem para marcar a área da pista.
3. Defina o limite de alerta e a confiança, ou mantenha os valores iniciais.
4. Clique em **Processar** e confira as caixas, a contagem e o alerta.

## 6. Teste com uma imagem ou câmera Caltrans

Carregue uma imagem JPEG, PNG ou WebP salva no computador ou use uma câmera da Caltrans:

1. Em **Câmeras rodoviárias**, selecione a rede e o distrito.
2. Escolha uma câmera e clique em **Carregar imagem atual**.
3. Marque a zona da pista e clique em **Processar**.

Câmeras podem estar temporariamente indisponíveis.

## 7. Compare os modos

Com a mesma imagem e a mesma zona, execute **Padrão** e **Veículos distantes** com a mesma confiança para comparar as detecções. O modo Veículos distantes recorta a zona antes da análise. O resultado depende da resolução e da nitidez da imagem.

## 8. Encerre

Volte ao PowerShell e pressione **Ctrl+C**. Para iniciar o RoadWatch novamente, repita a etapa 4 e abra o endereço local no navegador.
