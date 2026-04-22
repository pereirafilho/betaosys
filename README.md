# Aplicação de Controlo de Obra de Betão (Offline)

Esta é uma aplicação desktop desenvolvida em Python com PySide6 para o controlo diário de obras de betão. A aplicação funciona 100% offline e armazena todos os dados num ficheiro SQLite local.

## Funcionalidades
- **Planeamento Semanal**: Registo de previsões de volume e locais.
- **Registo de Caminhões**: Controlo detalhado de guias, tempos, slump e temperaturas.
- **Controlo de Amostras**: Geração automática de datas de ensaio (7 e 28 dias) e alerta de volume (50m³).
- **Controlo de Tanque**: Registo de temperatura da água dos provetes.
- **Registo de Ponto**: Controlo pessoal de horas de trabalho.
- **Fotos**: Armazenamento local de fotos associadas à obra.
- **Exportação**: Geração de ficheiros Excel (.xlsx) e relatórios diários em PDF.

## Como Executar (Ambiente de Desenvolvimento)
1. Instale o Python 3.
2. Instale as dependências:
   ```bash
   pip install PySide6 pandas openpyxl fpdf2
   ```
3. Execute a aplicação:
   ```bash
   python main.py
   ```

## Como Gerar o Executável (.exe para Windows)
Para transformar o código num programa único que não requer Python instalado:
1. Instale o PyInstaller:
   ```bash
   pip install pyinstaller
   ```
2. Gere o executável:
   ```bash
   pyinstaller --noconsole --onefile --add-data "database.py;." main.py
   ```
   *Nota: O ficheiro .exe será criado na pasta `dist`.*

## Segurança e Dados
- Todos os dados são guardados no ficheiro `betao_obra.db`.
- As fotos são guardadas na pasta `assets/photos`.
- **Faça cópias de segurança (backup) regulares destes ficheiros/pastas.**
