# Roteiro técnico da apresentação

| Etapa | O que mostrar | Decisão para explicar |
| --- | --- | --- |
| Problema | Uma cena viária no painel | A localização das caixas permite acompanhar uma região específica |
| Preparação | Manifesto, estatísticas e um par JPG/TXT | O script converte caixas COCO e separa IDs e hashes antes do treino |
| Treino | Curvas, matriz de confusão e checkpoint | A validação seleciona o checkpoint. O teste reservado estima o desempenho depois da seleção |
| API | Swagger e uma resposta real de análise | A API carrega os pesos uma vez e serializa a chamada ao detector para preservar o estado de inferência |
| Demonstração | Vídeo, seleção da zona e alteração do limite | A regra usa o centro inferior da caixa. A contagem representa cada quadro amostrado |

## Estrutura do código

- `training/prepare.py` adapta os dados e publica a pasta após concluir as três divisões.
- `training/run.py` executa treino e avaliação. Os resultados ficam em `runs/`.
- `app/model.py` adapta a saída do Ultralytics para uma lista de detecções com coordenadas normalizadas.
- `app/domain.py` aplica a regra de zona. A mesma entrada sempre produz a mesma contagem, independentemente de FastAPI ou YOLO.
- `app/main.py` recebe arquivos, valida a entrada e conecta o adaptador à regra.
- `app/static/` contém a interface, que desenha as caixas e envia imagens ou quadros para a API.

Antes da apresentação, ensaiem o fluxo sem internet, com o vídeo e o checkpoint locais. Revisem como explicar os falsos positivos e negativos, o que muda quando se altera a confiança mínima e por que o mesmo veículo pode ser contado em quadros diferentes.
