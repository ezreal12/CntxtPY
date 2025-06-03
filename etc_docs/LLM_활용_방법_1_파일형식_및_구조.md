# CntxtPY 생성 파일의 형식 및 구조 분석 보고서

## 1. 개요

CntxtPY 프로그램은 Python 코드베이스를 분석하여 지식 그래프를 생성하고, 이를 JSON 형식(`python_code_knowledge_graph.json`)으로 저장한 뒤 특별한 압축 알고리즘을 통해 더 작은 크기의 텍스트 파일(`compressed_knowledge_graph.txt`)로 변환합니다. 이 보고서는 생성된 두 파일의 형식, 구조, 크기 및 특성에 대해 상세히 분석합니다.

## 2. 파일 크기 및 기본 정보

```
파일명: python_code_knowledge_graph.json
크기: 198KB (원본)
형식: JSON
인코딩: UTF-8

파일명: compressed_knowledge_graph.txt
크기: 88KB (압축)
형식: 사용자 정의 텍스트 형식
인코딩: UTF-8
압축률: 약 56% (원본 대비 44% 크기)
```

## 3. python_code_knowledge_graph.json 파일 형식 분석

### 3.1 기본 구조

JSON 파일은 다음과 같은 최상위 구조를 가지고 있습니다:

```json
{
  "graph": {
    "directed": true,
    "multigraph": false,
    "nodes": [ ... ],
    "links": [ ... ]
  },
  "metadata": {
    "stats": { ... },
    "build_info": { ... },
    "documentation": { ... },
    "analysis_timestamp": "...",
    "analyzed_directory": "...",
    "modules": [ ... ],
    "dependencies": [ ... ]
  }
}
```

### 3.2 노드(Nodes) 구조

각 노드는 다음과 같은 구조를 가집니다:

```json
{
  "id": "노드의 고유 식별자",
  "type": "노드 유형(파일, 클래스, 함수, 변수 등)",
  "name": "노드 이름(있는 경우)",
  "path": "파일 경로(파일 노드의 경우)",
  ...기타 노드 유형별 속성...
}
```

노드 유형은 다음과 같이 다양합니다:
- file: 파일 노드
- class: 클래스 노드
- function: 함수 노드
- method: 메소드 노드
- variable: 변수 노드
- import: 임포트 노드
- dependency: 의존성 노드
- decorator: 데코레이터 노드
- comment: 주석 노드
- log_statement: 로그 노드
- api_integration: API 통합 노드
- version: 버전 노드
- localization: 지역화 노드
- build_script: 빌드 스크립트 노드
- documentation: 문서 노드
- project: 프로젝트 노드
- config: 설정 노드

### 3.3 링크(Links) 구조

링크는 노드 간의 관계를 나타내며 다음 구조를 가집니다:

```json
{
  "source": "출발 노드 ID",
  "target": "도착 노드 ID",
  "relation": "관계 유형(CONTAINS, USES, IMPORTS 등)"
}
```

주요 관계 유형은 다음과 같습니다:
- CONTAINS: 포함 관계
- USES: 사용 관계
- IMPORTS: 임포트 관계
- CALLS: 함수/메소드 호출 관계
- INHERITS_FROM: 상속 관계
- IMPLEMENTS: 구현 관계
- DEPENDS_ON: 의존성 관계
- DECORATED_BY: 데코레이터 관계

### 3.4 메타데이터(Metadata) 구조

메타데이터는 분석된 코드베이스에 대한 종합적인 통계 정보를 제공합니다:

```json
"metadata": {
  "stats": {
    "total_files": 파일 수,
    "files_processed": 처리된 파일 수,
    "files_with_errors": 오류가 발생한 파일 수,
    "total_classes": 클래스 수,
    "total_functions": 함수 수,
    "total_variables": 변수 수,
    ...기타 통계...
  },
  "build_info": {
    "python_version": "Python 버전",
    "build_tool": "빌드 도구",
    "main_module": "메인 모듈"
  },
  "documentation": {
    "readme_path": "README 경로",
    "api_docs": "API 문서 경로",
    "coverage_threshold": 문서화 커버리지 임계값
  },
  "analysis_timestamp": "분석 타임스탬프",
  "analyzed_directory": "분석된 디렉토리 경로",
  "modules": ["모듈 목록"],
  "dependencies": ["의존성 목록"]
}
```

## 4. compressed_knowledge_graph.txt 파일 형식 분석

### 4.1 기본 구조

압축된 파일은 다음과 같은 독특한 텍스트 형식을 사용합니다:

```
CB|key=value
T0|string_value
T1|another_string_value
...
N|T123|T456=T789;T234=T567;...
```

각 줄은 다음 요소 중 하나를 나타냅니다:
- `CB|`: 코드북 항목 (키-값 매핑)
- `T숫자|`: 텍스트 토큰 (문자열 값을 숫자 ID로 매핑)
- `N|T숫자|속성_매핑`: 노드 정보 (노드 ID와 속성 값들의 매핑)

### 4.2 코드북(Codebook) 항목

코드북 항목은 JSON 구조를 효율적으로 인코딩하기 위한 키-값 매핑을 제공합니다:

```
CB|id=T1095
CB|type=T980
CB|name=T817
CB|file_path=T943
CB|line_number=T865
CB|import_path=T819
```

이는 노드의 속성명을 숫자로 된 토큰 ID로 매핑합니다.

### 4.3 텍스트 토큰(Text Token) 항목

텍스트 토큰은 자주 반복되는 문자열 값을 숫자 ID로 매핑합니다:

```
T0|file
T1|class
T2|function
...
T123|/path/to/some/file.py
```

### 4.4 노드(Node) 항목

노드 항목은 각 노드의 ID와 속성-값 매핑을 보여줍니다:

```
N|T703|T1095=T1109;T980=T1014;T1108=T921;T1096=T559
```

이는 다음과 같이 해석됩니다:
- `N|T703`: 노드 ID가 T703임을 나타냅니다.
- `T1095=T1109`: 노드의 id 속성이 T1109 값을 가짐
- `T980=T1014`: 노드의 type 속성이 T1014 값을 가짐
- 이하 동일한 방식으로 속성과 값의 매핑이 계속됩니다.

## 5. 압축 메커니즘 특징

### 5.1 주요 압축 기법

1. **토큰화**: 반복되는 문자열을 숫자 ID로 대체
2. **코드북**: 자주 사용되는 키와 값을 효율적으로 매핑
3. **효율적인 표현 형식**: 불필요한 구조적 오버헤드 제거
4. **속성 압축**: 속성명도 토큰화하여 저장 공간 절약
5. **일관성 있는 형식**: 단순하고 일관된 형식으로 파싱 효율성 확보

### 5.2 압축 효과 분석

- **크기 감소**: 198KB에서 88KB로 약 56%의 압축률 달성
- **의미적 보존**: 압축 과정에서 모든 의미론적 정보 유지
- **구조적 단순화**: 복잡한 중첩 JSON 구조를 평탄한 형식으로 단순화
- **반복 제거**: 중복 정보를 효율적으로 제거하면서도 데이터 일관성 유지

## 6. 결론

CntxtPY가 생성하는 두 파일 형식은 각각 다른 목적에 최적화되어 있습니다:

1. **python_code_knowledge_graph.json**: 
   - 사람이 읽기 쉬운 형식
   - 표준 JSON 파서로 접근 용이
   - 데이터 구조의 전체 컨텍스트 제공
   - 시각화 도구 및 분석 도구와의 호환성 높음

2. **compressed_knowledge_graph.txt**: 
   - 효율적인 저장 공간 활용
   - 네트워크 전송 시 대역폭 절약
   - LLM에 직접 전달하기에 최적화된 크기
   - 특수 파서를 통한 빠른 접근 가능

이 두 파일은 함께 작동하여 코드베이스를 더 깊이 이해하고 분석할 수 있는 강력한 기반을 제공합니다.
