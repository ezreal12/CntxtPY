# CntxtPY

Last updated: 2026-12-20

**Fork note**: 이 저장소는 [brandondocusen/CntxtPY](https://github.com/brandondocusen/CntxtPY) (MIT License, Copyright (c) 2024 Brandon Docusen)의 README와 코드를 기반으로 하며, `ezreal12`가 실행 결과물(`compression/`의 샘플 JSON/TXT)과 한국어 분석 문서(`etc_docs/`), `kg_analyzer/`, `main.py`, `test_knowledge_graph.py`를 추가한 저장소입니다. 원문의 핵심 내용과 attribution은 이 문서에 보존했습니다.

Python 코드베이스를 정적으로 분석해 LLM 컨텍스트로 사용할 수 있는 지식 그래프(`python_code_knowledge_graph.json`)와 약어 기반 압축 텍스트(`compressed_knowledge_graph.txt`)를 생성하는 도구입니다.

## 주요 기능 / 용도

- Python 파일에서 파일, import, 클래스, 함수(시그니처·타입 힌트), 변수, 주석 등을 추출해 NetworkX 방향 그래프(`DiGraph`)로 구성합니다.
- `requirements.txt`, `pyproject.toml`, `setup.py` 등 빌드/설정 파일과 문서·로깅·버전·현지화 패턴을 분석합니다 (`regex_components/`).
- 그래프를 `compression/python_code_knowledge_graph.json`으로 저장하고, 고유 용어를 `T1`, `T2`, … 약어로 바꿔 코드북과 LLM용 안내 문구를 포함한 `compression/compressed_knowledge_graph.txt`로 직렬화합니다 (`compression/compression.py`).
- 실행 중 선택에 따라 matplotlib으로 지식 그래프를 시각화합니다.
- 생성된 JSON 그래프를 조회·분석하는 `kg_analyzer/` 패키지와 데모 CLI `main.py`, 테스트 스크립트 `test_knowledge_graph.py`를 포함합니다.
- 지식 그래프 JSON 구조와 활용 예시는 `json_knowledge_graph_usage_guide.md`, 한국어 분석 문서는 `etc_docs/`에 있습니다.

## 사용법 / 실행 방법

### 1) 지식 그래프 생성

```bash
git clone https://github.com/ezreal12/CntxtPY.git
cd CntxtPY

pip install -r requirements.txt
pip install pyyaml toml chardet

python CntxtPY.py
```

- 실행하면 `Enter the path to the codebase directory:` 프롬프트에서 분석할 Python 코드베이스 경로를 입력합니다.
- 분석 결과는 `compression/python_code_knowledge_graph.json`에 저장됩니다.
- 이어서 `Would you like to visualize the knowledge graph? (y/n):` 질문이 나오고, `y`를 입력하면 matplotlib으로 시각화합니다.
- 마지막으로 `compression/compression.py`가 자동 실행되어 `compression/compressed_knowledge_graph.txt`를 생성합니다. 이때 `python` 명령이 PATH에서 실행 가능해야 합니다.
- `compression/`에 들어 있는 기존 샘플 JSON/TXT는 새 분석 결과로 덮어써집니다.

### 2) 압축만 다시 실행

```bash
python compression/compression.py compression/python_code_knowledge_graph.json
```

현재 작업 디렉터리 기준 `compression/compressed_knowledge_graph.txt`를 생성합니다.

### 3) 생성된 그래프 분석

```bash
python main.py --graph-file compression/python_code_knowledge_graph.json --test all
```

`--test`에는 `all`, `stats`, `classes`, `functions`, `dependencies`, `calls`, `lines`, `patterns`를 지정할 수 있습니다.

```bash
python test_knowledge_graph.py
```

`test_knowledge_graph.py`는 `compression/python_code_knowledge_graph.json`을 사용해 `kg_analyzer` 기능을 확인합니다.

### LLM 활용 예시 (upstream 원문)

```text
Based on the knowledge graph, explain how dependency injection is implemented in this application, including which classes use the dependency container and how services are registered.
```

```text
Based on the knowledge graph, map out the core package structure - starting from __main__.py through to the different modules and their interactions.
```

```text
Using the knowledge graph, analyze the decorator usage in this application. Which decorators exist, what do they modify, and how do they interact with functions/classes?
```

```text
From the knowledge graph data, break down this application's API route structure, focusing on endpoints and their implementation patterns.
```

```text
According to the knowledge graph, identify all error handling patterns in this codebase - where are exceptions caught, how are they processed, and what custom exceptions exist?
```

```text
Based on the knowledge graph's dependency analysis, outline the key pip/poetry dependencies this project relies on and their primary use cases in the application.
```

```text
Using the knowledge graph's type hint analysis, explain how the application handles data validation and type checking across different services.
```

## 저장소 구조

```text
CntxtPY/
├── CntxtPY.py                         # 지식 그래프 생성 메인 스크립트
├── main.py                            # kg_analyzer 데모 CLI
├── test_knowledge_graph.py            # kg_analyzer 기능 확인 스크립트
├── requirements.txt
├── json_knowledge_graph_usage_guide.md
├── regex_components/                  # 정규식 기반 파일/코드 분석 컴포넌트
├── kg_analyzer/                       # 생성된 그래프 조회·분석·시각화 패키지
├── compression/
│   ├── compression.py                 # 약어 기반 압축 스크립트
│   ├── compression_explained.md       # 압축 방식 설명
│   ├── python_code_knowledge_graph.json
│   └── compressed_knowledge_graph.txt
├── etc_docs/                          # 한국어 분석/활용 문서
├── CONTRIBUTING.md
├── CODE_OF_CONDUCT.md
└── LICENSE
```

- 출력 형식: ① JSON 지식 그래프(`python_code_knowledge_graph.json`), ② 압축 텍스트 지식 그래프(`compressed_knowledge_graph.txt`), ③ 선택적 matplotlib 시각화.
- 지식 그래프 JSON은 `graph`(`nodes`, `links`)와 `metadata`(통계, 빌드 정보, 문서 경로, 분석 시각, 분석 디렉터리, 의존성 등)로 구성됩니다(`kg_analyzer/core.py`, `compression/compression.py`).

## 요구사항 / 주의사항

- `requirements.txt`에는 `networkx>=2.6.0`, `matplotlib>=3.4.0`만 선언되어 있습니다.
- 코드는 추가로 `yaml`, `toml`, `chardet`을 import합니다(`regex_components/BuildConfigExtractor.py`, `ConfigFileParser.py`, `DependencyMapper.py`, `FileTypeProcessor.py`). `requirements.txt`만 설치하면 해당 모듈 import에서 실패할 수 있으므로 `pyyaml`, `toml`, `chardet`도 설치해야 합니다.
- `CntxtPY.py`는 압축 단계에서 `subprocess.run(['python', ...])`을 호출하므로 실행 환경에 `python` 명령이 있어야 합니다.
- 정적 분석 기반이므로 동적 코드 구성은 완전히 반영되지 않을 수 있습니다(`json_knowledge_graph_usage_guide.md`).
- `compression/python_code_knowledge_graph.json`, `compression/compressed_knowledge_graph.txt`는 이 저장소 자체를 분석한 샘플 결과물이며, 새로 실행하면 덮어써집니다.

## License / Attribution

- MIT License, Copyright (c) 2024 Brandon Docusen (`LICENSE`).
- 원본 프로젝트: [brandondocusen/CntxtPY](https://github.com/brandondocusen/CntxtPY)
- 기여 안내: `CONTRIBUTING.md`, 행동 강령: `CODE_OF_CONDUCT.md`
