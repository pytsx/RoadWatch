# RoadWatch V2 — Monitoramento Inteligente de Tráfego

Sistema de visão computacional para detecção, classificação e
monitoramento de veículos utilizando YOLO11n, FastAPI e React.

## Integrantes

- Henrique Augusto
- Henrique de Lima

**Disciplina:** Processamento Digital de Imagens  
**Avaliação:** V2  
**Professor:** Gabriel

## 1. Sobre o projeto

O RoadWatch é um sistema de monitoramento inteligente de tráfego
rodoviário que utiliza técnicas de visão computacional e aprendizado
profundo para identificar e contabilizar veículos.

A aplicação permite analisar imagens, vídeos e capturas de câmeras
rodoviárias disponibilizadas pela Caltrans, oferecendo informações
sobre a concentração de veículos em uma região de interesse.

A segunda versão do projeto aprimora o modelo de detecção original,
adiciona indicadores de desempenho, histórico de monitoramento,
exportação de dados e testes automatizados.

## 2. Funcionalidades

- Detecção de veículos utilizando YOLO11n.
- Processamento de imagens JPEG, PNG e WebP.
- Processamento de vídeos.
- Integração com câmeras rodoviárias da Caltrans.
- Seleção de região de interesse (ROI).
- Ajuste do limite de confiança das detecções.
- Contagem de veículos por categoria.
- Alertas de concentração de veículos.
- Dashboard de desempenho.
- Monitoramento do tempo de inferência.
- Distribuição de veículos por categoria.
- Histórico de análises com armazenamento local.
- Exportação de histórico em CSV.
- Limpeza do histórico.
- API REST documentada com Swagger.
- Testes automatizados de lógica de negócio e API.

## 3. Tecnologias utilizadas

| Tecnologia | Finalidade |
|---|---|
| Python | Backend e treinamento |
| YOLO11n | Detecção de objetos |
| Ultralytics | Treinamento e inferência |
| PyTorch | Aprendizado profundo |
| FastAPI | Desenvolvimento da API REST |
| Uvicorn | Servidor ASGI |
| Pillow | Processamento de imagens |
| React | Interface gráfica |
| TypeScript | Desenvolvimento frontend |
| Tailwind CSS | Estilização |
| Vite | Compilação do frontend |
| Pytest | Testes automatizados |
| Google Colab | Treinamento com GPU |
| Git e GitHub | Controle de versão |

## 4. Escolha do modelo

O YOLO11n foi escolhido por apresentar uma arquitetura compacta,
adequada a aplicações que necessitam de inferência rápida e menor
consumo de recursos computacionais.

Foi utilizado transfer learning a partir dos pesos pré-treinados
do YOLO11n, seguido de treinamento específico para as cinco classes
de veículos selecionadas.

A escolha permite executar o sistema em computadores convencionais,
inclusive sem uma GPU dedicada.

## 5. Dataset

### 5.1 Origem e preparação

O dataset foi construído a partir de imagens e anotações públicas
do COCO 2017.

Foi desenvolvido um processo de seleção, filtragem, conversão de
anotações e divisão dos dados por meio do script `training/prepare.py`.

As anotações originais do COCO foram convertidas para o formato YOLO.
Não foi realizada anotação manual das imagens.

O conjunto personalizado possui 700 imagens, incluindo exemplos
positivos e negativos.

### 5.2 Classes

| ID YOLO | Classe |
|---|---|
| 0 | Bicicleta |
| 1 | Carro |
| 2 | Motocicleta |
| 3 | Ônibus |
| 4 | Caminhão |

### 5.3 Divisão do dataset

| Conjunto | Imagens | Positivas | Negativas |
|---|---:|---:|---:|
| Treinamento | 500 | 450 | 50 |
| Validação | 100 | 90 | 10 |
| Teste | 100 | 90 | 10 |
| Total | 700 | 630 | 70 |

A divisão foi realizada utilizando seed 42, permitindo reproduzir
a seleção das imagens.

### 5.4 Imagens por classe

| Classe | Treino | Validação | Teste | Total |
|---|---:|---:|---:|---:|
| Bicicleta | 77 | 13 | 13 | 103 |
| Carro | 271 | 63 | 53 | 387 |
| Motocicleta | 80 | 16 | 12 | 108 |
| Ônibus | 97 | 17 | 17 | 131 |
| Caminhão | 129 | 24 | 31 | 184 |

Uma mesma imagem pode conter mais de uma classe. Portanto,
a soma das ocorrências por classe pode superar o número de imagens.

### 5.5 Quantidade de objetos anotados

| Classe | Treino | Validação | Teste |
|---|---:|---:|---:|
| Bicicleta | 153 | 27 | 23 |
| Carro | 856 | 177 | 212 |
| Motocicleta | 156 | 17 | 28 |
| Ônibus | 148 | 22 | 23 |
| Caminhão | 217 | 33 | 55 |
| Total | 1530 | 276 | 341 |

## 6. Treinamento do modelo

O projeto possui duas versões do modelo: uma versão inicial,
utilizada como baseline, e uma versão aprimorada.

### 6.1 Configurações

| Parâmetro | Baseline | RoadWatch V2 |
|---|---|---|
| Modelo base | YOLO11n | YOLO11n |
| Épocas | 6 | 50 |
| Resolução | 320 | 640 |
| Batch size | 12 | 16 |
| Hardware | CPU | NVIDIA Tesla T4 |
| Ambiente | Local | Google Colab |
| Imagens de treinamento | 500 | 500 |
| Imagens de validação | 100 | 100 |
| Imagens de teste | 100 | 100 |

O treinamento V2 utilizou GPU NVIDIA Tesla T4 com aproximadamente
15 GB de memória de vídeo.

Os pesos selecionados após o treinamento foram integrados à aplicação
para utilização durante a inferência.

### 6.2 Curvas de treinamento

![Resultados do treinamento](docs/evidencias/v2/treinamento/results.png)

As curvas permitem acompanhar a evolução das funções de perda
e das métricas de desempenho durante as épocas.

### 6.3 Matriz de confusão

![Matriz de confusão](docs/evidencias/v2/treinamento/confusion_matrix.png)

### 6.4 Curva Precision-Recall

![Curva PR](docs/evidencias/v2/treinamento/BoxPR_curve.png)

### 6.5 Distribuição das anotações

![Distribuição](docs/evidencias/v2/treinamento/labels.jpg)

## 7. Avaliação e resultados

A comparação entre os modelos foi realizada utilizando o mesmo
conjunto de 100 imagens de teste, resolução de 640 pixels,
batch size 4 e processamento em CPU.

### 7.1 Comparação dos modelos

| Métrica | Baseline | V2 | Ganho |
|---|---:|---:|---:|
| Precision | 39,90% | 53,35% | +13,45 p.p. |
| Recall | 32,98% | 44,11% | +11,14 p.p. |
| mAP50 | 29,94% | 42,61% | +12,67 p.p. |
| mAP50-95 | 16,23% | 26,09% | +9,86 p.p. |

Os ganhos foram calculados a partir dos valores originais,
antes do arredondamento.

### 7.2 Avaliação do V2 no Google Colab

| Métrica | Resultado |
|---|---:|
| Precision | 58,73% |
| Recall | 42,17% |
| mAP50 | 43,36% |
| mAP50-95 | 26,16% |

Esses resultados correspondem à avaliação realizada no ambiente
Google Colab e são apresentados separadamente da comparação em CPU.

### 7.3 Interpretação das métricas

- Precision: proporção de detecções positivas corretas.
- Recall: proporção de objetos reais identificados pelo modelo.
- mAP50: precisão média das classes considerando IoU de 0,50.
- mAP50-95: precisão média considerando diferentes limiares de IoU.

### 7.4 Análise dos resultados

O modelo V2 apresentou evolução em todas as métricas da comparação
controlada.

O aumento da resolução e da quantidade de épocas contribuiu
potencialmente para a melhoria observada. Como os dois parâmetros
foram alterados simultaneamente, não é possível atribuir o ganho
isoladamente a apenas um deles.

Apesar da evolução, o modelo ainda apresenta dificuldades em cenas
noturnas, veículos distantes, objetos parcialmente ocultos e imagens
com baixa resolução.

### 7.5 Matriz de confusão do conjunto de teste

![Matriz de teste](docs/evidencias/v2/avaliacao/confusion_matrix.png)

## 8. Arquitetura do sistema

```mermaid
flowchart TD
    A[Usuário] --> B[Frontend React e TypeScript]

    C[Imagem] --> B
    D[Vídeo] --> B
    E[Câmeras Caltrans] --> F[FastAPI]
    F --> B

    B -->|HTTP Multipart| F
    F --> G[Validação da imagem]
    G --> H[Processamento da ROI]
    H --> I[YOLO11n - best.pt]
    I --> J[Detecção e classificação]
    J --> K[Contagem e alertas]
    K -->|Resposta JSON| B

    B --> L[Dashboard]
    B --> M[Visualização das detecções]
    B --> N[Histórico LocalStorage]
    N --> O[Exportação CSV]
```

O frontend é responsável pela interação com o usuário,
visualização das detecções e armazenamento do histórico.

O backend realiza a validação dos arquivos, processamento da
região de interesse, inferência e aplicação das regras de negócio.

## 9. API REST

### Endpoints

| Método | Endpoint | Finalidade |
|---|---|---|
| GET | `/api/health` | Verificar disponibilidade do modelo |
| POST | `/api/analyze` | Processar uma imagem |
| GET | `/api/providers` | Listar provedores de câmeras |
| GET | `/api/providers/{provider}/{group}/cameras` | Listar câmeras |
| GET | `/api/providers/{provider}/{group}/cameras/{camera_id}/snapshot` | Obter captura da câmera |
| GET | `/docs` | Documentação Swagger |
| GET | `/openapi.json` | Especificação OpenAPI |

### POST /api/analyze

Entrada: arquivo de imagem enviado como multipart/form-data.

Parâmetros de consulta:

| Parâmetro | Descrição | Padrão |
|---|---|---|
| left | Limite esquerdo da ROI | 0 |
| top | Limite superior da ROI | 0 |
| right | Limite direito da ROI | 1 |
| bottom | Limite inferior da ROI | 1 |
| limit | Limite de alerta | 5 |
| confidence | Confiança mínima | 0.35 |

As coordenadas da ROI são normalizadas entre 0 e 1.

A resposta JSON contém os objetos detectados, classes,
coordenadas, níveis de confiança, contagem por categoria,
total de veículos, alerta e tempo de inferência.

### Tratamento de erros

| Código HTTP | Descrição |
|---|---|
| 200 | Processamento bem-sucedido |
| 413 | Imagem excede os limites permitidos |
| 422 | Arquivo ou parâmetros inválidos |
| 503 | Modelo indisponível |

O sistema aceita imagens de até 8 MiB e 16 megapixels.

## 10. Instalação

### Pré-requisitos

- Python 3.12 ou versão compatível com as dependências.
- Node.js LTS.
- npm.
- Navegador web moderno.

O projeto também foi executado e testado em Ubuntu com Python 3.14.4.

### Linux

```bash
python3 -m venv .venv
source .venv/bin/activate

python3 -m pip install -r requirements.txt

cd frontend
npm install
npm run build
cd ..
```

### Windows

```powershell
py -3.12 -m venv .venv

.\.venv\Scripts\python.exe -m pip install -r requirements.txt

cd frontend
npm install
npm run build
cd ..
```

## 11. Executando o sistema

### Linux

```bash
python3 -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

### Windows

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Acesse no navegador:

- Aplicação: http://127.0.0.1:8000
- Swagger: http://127.0.0.1:8000/docs

Caso a porta esteja ocupada, utilize outra porta disponível.

O modelo utilizado pela aplicação está localizado em:

`runs/train/weights/best.pt`

Não é necessário realizar um novo treinamento para utilizar
a aplicação quando os pesos já estiverem disponíveis.

## 12. Reprodução do treinamento

Baixe os arquivos originais do COCO 2017:

- https://images.cocodataset.org/zips/val2017.zip
- https://images.cocodataset.org/annotations/annotations_trainval2017.zip

Armazene os arquivos em `datasets/raw/`.

### Preparação do dataset

```bash
python3 -m training.coco.prepare
```

Os caminhos dos arquivos COCO e os parâmetros de divisão ficam em
`COCO`, em `config/coco.py`.

### Treinamento

O notebook utilizado no treinamento V2 está disponível em:

`docs/notebooks/RoadWatch_Training_V2.ipynb`

O notebook registra o procedimento de treinamento realizado
no Google Colab.

Para executar os pipelines locais por provedor:

```bash
python3 -m training.coco.train
python3 -m training.mio_tcd.prepare
python3 -m training.mio_tcd.train
python3 -m training.mio_tcd.test
```

### Avaliação local

```bash
python3 -m training.coco.test
```

As configurações específicas do COCO ficam em `COCO`, em `config/coco.py`;
dispositivo, batch, threads, workers e plots compartilhados ficam em `CONFIG.training`.

O pipeline MIO-TCD usa os módulos `training.mio_tcd.prepare`,
`training.mio_tcd.train` e `training.mio_tcd.test`; seu código reutiliza os tipos
e a montagem de opções em `training.shared`.

## 13. Testes automatizados

Foram implementados 19 testes automatizados utilizando Pytest.

| Categoria | Testes | Resultado |
|---|---:|---|
| Lógica de negócio | 8 | Aprovados |
| API REST | 11 | Aprovados |
| Total | 19 | 100% de aprovação |

Os testes verificam:

- Disponibilidade do modelo.
- Funcionamento da API.
- Validação de arquivos.
- Validação de parâmetros.
- Limites de tamanho.
- Contagem de veículos.
- Região de interesse.
- Acionamento de alertas.
- Processamento de cenas sem detecções.

### Executar os testes

```bash
python3 -m pip install -r requirements-dev.txt
python3 -m pytest tests/ -v
```

Resultado registrado:

`19 passed, 1 warning in 1.98s`

O aviso corresponde à depreciação de uma dependência do TestClient
e não impediu a execução dos testes.

[Evidência dos testes](docs/evidencias/testes/pytest_results.txt)

## 14. Interface gráfica

### Monitoramento rodoviário

![RoadWatch](docs/evidencias/screenshots/rodovia.png)

![Monitoramento](docs/evidencias/screenshots/rodovia2.png)

![Detecção](docs/evidencias/screenshots/rodovia3.png)

### Histórico de análises

![Histórico](docs/evidencias/screenshots/historico.png)

### Exportação CSV

![Exportação](docs/evidencias/screenshots/csv.png)

## 15. Estrutura do projeto

```text
RoadWatch/
├── app/
│   ├── main.py
│   ├── model.py
│   ├── domain.py
│   ├── cameras.py
│   ├── providers.py
│   └── ...
├── config/
│   ├── __init__.py
│   ├── coco.py
│   └── miotcd.py
├── datasets/
├── docs/
│   ├── evidencias/
│   ├── notebooks/
│   └── apresentacao.md
├── frontend/
├── runs/
│   └── train/
│       └── weights/
│           └── best.pt
├── tests/
│   ├── test_api.py
│   └── test_domain.py
??? training/
?   ??? __init__.py
?   ??? shared/
?   ?   ??? adapter.py
?   ?   ??? config.py
?   ?   ??? geometry.py
?   ?   ??? prepare.py
?   ?   ??? registry.py
?   ?   ??? sampling.py
?   ?   ??? stats.py
?   ?   ??? types.py
?   ?   ??? writer.py
?   ??? coco/
?   ?   ??? adapter.py
?   ?   ??? config.py
?   ?   ??? prepare.py
?   ?   ??? sampling.py
?   ?   ??? train.py
?   ?   ??? types.py
?   ?   ??? test.py
?   ??? mio_tcd/
?       ??? adapter.py
?       ??? config.py
?       ??? prepare.py
?       ??? sampling.py
?       ??? train.py
?       ??? types.py
?       ??? test.py
├── requirements.txt
├── requirements-dev.txt
└── README.md
```

## 16. Limitações e trabalhos futuros

- Ampliação e balanceamento do dataset.
- Melhoria das detecções em condições noturnas.
- Identificação de veículos distantes e parcialmente ocultos.
- Implementação futura de rastreamento individual de veículos.
- Persistência do histórico em banco de dados.
- Otimização da inferência em dispositivos de baixo desempenho.

O sistema realiza contagem de veículos detectados por cena ou
quadro, não representando uma contagem acumulada de veículos únicos.

Os alertas representam um limite configurável de concentração
de veículos, não um diagnóstico definitivo de congestionamento.

## 17. Conclusão

O RoadWatch V2 demonstra a aplicação prática de processamento
digital de imagens, visão computacional e aprendizado profundo
em um cenário de monitoramento rodoviário.

O projeto integra um modelo YOLO11n treinado para classes específicas
de veículos, uma API REST e uma interface gráfica interativa.

A evolução do modelo original apresentou melhorias em todas as
métricas avaliadas na comparação controlada.

A implementação de testes automatizados, indicadores de desempenho
e histórico de monitoramento contribuiu para a robustez e
usabilidade da aplicação.

## 18. Referências

- COCO Dataset — https://cocodataset.org/
- Ultralytics — https://docs.ultralytics.com/
- FastAPI — https://fastapi.tiangolo.com/
- PyTorch — https://pytorch.org/
- React — https://react.dev/
- Caltrans — https://dot.ca.gov/

---

Projeto acadêmico desenvolvido por Henrique Augusto e Henrique de Lima.
