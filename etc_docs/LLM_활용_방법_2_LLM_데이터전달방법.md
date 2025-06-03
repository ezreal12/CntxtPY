# CntxtPY 생성 파일의 LLM 전달 방법 보고서

## 1. 개요

이 보고서는 CntxtPY에 의해 생성된 지식 그래프 파일(`python_code_knowledge_graph.json` 및 `compressed_knowledge_graph.txt`)을 대규모 언어 모델(LLM)에 효과적으로 전달하는 방법을 설명합니다. 적절한 전달 방법은 LLM이 코드베이스를 이해하고 유용한 인사이트를 제공하는 능력을 크게 향상시킵니다.

## 2. LLM에 데이터 전달 시 고려사항

### 2.1 토큰 제한

모든 LLM은 프롬프트에 포함할 수 있는 토큰 수에 제한이 있습니다:

- **GPT-3.5**: 약 4,096 토큰 (약 16KB 텍스트)
- **GPT-4**: 약 8,192 토큰 (약 32KB 텍스트)
- **GPT-4 Turbo**: 약 128,000 토큰 (약 512KB 텍스트)
- **Claude 2**: 약 100,000 토큰 (약 400KB 텍스트)

현재 CntxtPY의 압축 파일은 88KB로, 최신 모델들의 컨텍스트 윈도우에 완전히 맞출 수는 있지만 다른 프롬프트 내용을 위한 공간이 제한됩니다.

### 2.2 포맷 호환성

LLM은 일반적으로 텍스트 기반 입력을 받으므로 두 파일 모두 기술적으로는 입력할 수 있지만, 일반 텍스트 형식인 `compressed_knowledge_graph.txt`가 LLM에게 전달하기에 더 적합합니다.

### 2.3 정보 밀도

압축된 형식(`compressed_knowledge_graph.txt`)은 더 높은 정보 밀도를 제공하므로, 제한된 토큰 내에서 더 많은 코드베이스 정보를 전달할 수 있습니다.

## 3. 전달 방법

### 3.1 직접 프롬프트 삽입

가장 기본적인 방법은 압축 파일의 내용을 직접 프롬프트에 포함시키는 것입니다.

```
다음은 Python 코드베이스의 압축된 지식 그래프입니다. 이 정보를 바탕으로 코드베이스의 구조와 관계를 파악하고 분석해주세요:

CB|id=T1095
CB|type=T980
...
[압축 파일의 나머지 내용]

위 지식 그래프를 분석하여 다음 질문에 답해주세요: [질문 내용]
```

**장점**:
- 구현이 간단하고 추가 도구가 필요 없음
- LLM이 전체 컨텍스트에 직접 접근 가능

**단점**:
- 토큰 수 제한으로 인해 대규모 코드베이스에 적합하지 않음
- 모든 내용을 전송하므로 비효율적일 수 있음

### 3.2 전처리 및 지시사항

압축 파일을 전송하기 전에 LLM에게 파일 형식을 이해하는 방법에 대한 지시사항을 제공합니다:

```
다음은 압축된 코드 지식 그래프입니다. 형식은 다음과 같습니다:
- CB|로 시작하는 줄은 코드북 항목입니다 (예: CB|id=T1095)
- T숫자|로 시작하는 줄은 텍스트 토큰입니다 (예: T0|file)
- N|로 시작하는 줄은 노드입니다 (예: N|T703|T1095=T1109;...)

이 형식을 해석하여 지식 그래프를 이해하고 분석해주세요:

[압축 파일 내용]
```

**장점**:
- LLM이 데이터 형식을 더 잘 이해할 수 있음
- 구조적 이해를 통해 더 정확한 분석 가능

**단점**:
- 여전히 토큰 제한 문제가 존재함

### 3.3 청크 기반 접근법

압축 파일을 더 작은 청크로 나누어 필요에 따라 전송합니다:

```python
def send_knowledge_graph_in_chunks(compressed_file_path, chunk_size=4000):
    with open(compressed_file_path, 'r') as f:
        content = f.read()
    
    # 코드북과 주요 토큰은 항상 첫 번째 청크에 포함
    lines = content.split('\n')
    codebook_lines = [l for l in lines if l.startswith('CB|')]
    token_lines = [l for l in lines if l.startswith('T') and not l.startswith('CB')]
    node_lines = [l for l in lines if l.startswith('N|')]
    
    # 첫 번째 메시지: 코드북 + 주요 토큰
    first_chunk = '\n'.join(codebook_lines + token_lines[:200])  # 주요 토큰만 포함
    yield first_chunk
    
    # 나머지 노드 정보는 청크로 나누어 전송
    current_chunk = []
    current_size = 0
    
    for line in node_lines:
        line_size = len(line)
        if current_size + line_size > chunk_size:
            yield '\n'.join(current_chunk)
            current_chunk = [line]
            current_size = line_size
        else:
            current_chunk.append(line)
            current_size += line_size
    
    if current_chunk:
        yield '\n'.join(current_chunk)
```

**장점**:
- 토큰 제한을 우회하여 대규모 코드베이스 처리 가능
- 필요한 부분만 선택적으로 전송 가능

**단점**:
- 구현 복잡성 증가
- 여러 API 호출 필요

### 3.4 선택적 정보 추출

특정 분석 작업에 필요한 정보만 추출하여 전송합니다:

```python
def extract_relevant_nodes(compressed_file_path, node_types=None, keywords=None):
    # 코드북과 토큰 정보 로드
    codebook = {}
    tokens = {}
    nodes = []
    
    with open(compressed_file_path, 'r') as f:
        for line in f:
            if line.startswith('CB|'):
                key, value = line[3:].split('=')
                codebook[key] = value.strip()
            elif line.startswith('T') and '|' in line:
                token_id, value = line.split('|', 1)
                tokens[token_id] = value.strip()
            elif line.startswith('N|'):
                nodes.append(line.strip())
    
    # 노드 타입이나 키워드에 따라 관련 노드 필터링
    relevant_nodes = []
    
    if node_types or keywords:
        for node in nodes:
            parts = node.split('|')
            if len(parts) >= 3:
                node_id = parts[1]
                attributes = parts[2].split(';')
                
                # 노드 속성을 딕셔너리로 변환
                node_attrs = {}
                for attr in attributes:
                    if '=' in attr:
                        key, value = attr.split('=')
                        node_attrs[key] = value
                
                # 타입 필터링 (codebook['type']은 보통 'T980'과 같은 값)
                if node_types and codebook['type'] in node_attrs:
                    type_token = node_attrs[codebook['type']]
                    if type_token in tokens and tokens[type_token] in node_types:
                        relevant_nodes.append(node)
                        continue
                
                # 키워드 필터링
                if keywords:
                    for attr_key, attr_value in node_attrs.items():
                        if attr_value in tokens:
                            token_value = tokens[attr_value]
                            if any(kw.lower() in token_value.lower() for kw in keywords):
                                relevant_nodes.append(node)
                                break
    else:
        relevant_nodes = nodes
    
    # 관련 코드북과 토큰과 함께 결과 반환
    return {
        'codebook': codebook,
        'tokens': {k: v for k, v in tokens.items() if any(k in node for node in relevant_nodes)},
        'nodes': relevant_nodes
    }
```

**장점**:
- 토큰 사용 효율성 극대화
- 특정 분석 작업에 집중 가능

**단점**:
- 전체 컨텍스트 손실 가능성
- 사전 처리 로직 복잡성 증가

## 4. LLM과의 상호작용 프로토콜

### 4.1 초기 프롬프트 설계

```
당신은 코드베이스 분석을 위한 AI 어시스턴트입니다. 압축된 지식 그래프를 기반으로 코드 구조를 이해하고 분석합니다.

압축된 지식 그래프는 다음 형식을 따릅니다:
1. CB|key=value: 코드북 항목으로, 속성 이름을 토큰 ID로 매핑합니다.
2. T숫자|value: 텍스트 토큰으로, 자주 사용되는 문자열을 토큰 ID로 매핑합니다.
3. N|노드ID|속성=값;속성=값...: 노드 정보를 저장합니다.

이 형식을 해석하는 과정:
1. 먼저 CB| 항목을 통해 속성 이름과 토큰 ID 매핑을 파악합니다.
2. T| 항목을 통해 토큰 ID와 실제 값의 매핑을 파악합니다.
3. N| 항목에서 각 노드의 ID와 속성들을 해석합니다.

지식 그래프 내용:

[압축 파일 내용]

이 정보를 바탕으로 다음 질문에 답해주세요: [질문 내용]
```

### 4.2 대화식 탐색 프로토콜

LLM과 대화식으로 코드베이스를 탐색하는 프로토콜을 설계합니다:

1. **초기화**: 코드북과 주요 토큰 정보 전송
2. **질의**: 사용자가 특정 코드 구조나 관계에 대해 질문
3. **검색**: 필요한 노드 정보 추출 및 전송
4. **응답**: LLM이 분석 결과 제공
5. **반복**: 사용자의 후속 질문에 따라 2-4단계 반복

```python
def interactive_code_exploration(compressed_file_path):
    # 코드북과 토큰 로드
    codebook, tokens = load_codebook_and_tokens(compressed_file_path)
    
    # 초기 프롬프트 작성
    system_prompt = """
    당신은 코드베이스 분석 전문가입니다. 압축된 지식 그래프를 통해 코드 구조와 관계를 분석할 수 있습니다.
    사용자의 질문에 따라 관련 정보를 검색하고 분석 결과를 제공해주세요.
    """
    
    # 사용자와의 대화 시작
    messages = [{"role": "system", "content": system_prompt}]
    
    # 코드북과 토큰 정보 전송
    codebook_prompt = "코드북 및 주요 토큰 정보:\n\n" + format_codebook_and_tokens(codebook, tokens)
    messages.append({"role": "system", "content": codebook_prompt})
    
    while True:
        # 사용자 질문 받기
        user_query = input("질문: ")
        if user_query.lower() == "종료":
            break
            
        messages.append({"role": "user", "content": user_query})
        
        # 질문에 관련된 노드 검색
        relevant_info = search_relevant_nodes(compressed_file_path, user_query, codebook, tokens)
        
        # 관련 정보가 있으면 LLM에 전송
        if relevant_info:
            context_prompt = "관련 코드 구조 정보:\n\n" + relevant_info
            messages.append({"role": "system", "content": context_prompt})
        
        # LLM API 호출 및 응답 표시
        response = call_llm_api(messages)
        print("\n답변:", response)
        messages.append({"role": "assistant", "content": response})
```

## 5. LLM 프롬프트 최적화 전략

### 5.1 압축 파일 이해를 위한 프롬프트 가이드

```
# 압축된 지식 그래프 해석 가이드

이 데이터는 코드베이스의 압축된 지식 그래프입니다. 다음 단계로 해석하세요:

## 1단계: 코드북 해석
'CB|' 접두사로 시작하는 줄은 속성 이름과 토큰 ID 매핑입니다:
예: CB|id=T1095는 'id'라는 속성이 'T1095' 토큰으로 표현됨을 의미합니다.

## 2단계: 토큰 값 해석
'T숫자|' 형식의 줄은 토큰 ID와 실제 값의 매핑입니다:
예: T0|file은 'T0' 토큰이 'file'이라는 값을 나타냄을 의미합니다.

## 3단계: 노드 정보 해석
'N|' 접두사로 시작하는 줄은 노드 정보입니다:
예: N|T703|T1095=T1109;T980=T1014;...
  - T703은 노드 ID입니다.
  - T1095=T1109는 이 노드의 'id' 속성(T1095가 'id'에 매핑됨)이 T1109 값을 가짐을 의미합니다.
  - T980=T1014는 이 노드의 'type' 속성이 T1014 값을 가짐을 의미합니다.

## 4단계: 관계 구축
노드 간의 관계는 속성 값을 통해 추적할 수 있습니다. 예를 들어, 'source'와 'target' 속성을 가진 노드는 두 노드 간의 관계를 나타냅니다.
```

### 5.2 특정 분석 작업을 위한 프롬프트 템플릿

**코드 구조 분석:**

```
다음 압축된 지식 그래프를 분석하여 코드베이스의 주요 구조를 파악해주세요:

[압축 파일 내용]

특히 다음 사항에 초점을 맞춰주세요:
1. 주요 모듈과 그 역할
2. 클래스 계층 구조
3. 핵심 함수와 그 관계
4. 의존성 구조

다이어그램과 함께 설명해주세요.
```

**문제 해결:**

```
다음은 코드베이스의 압축된 지식 그래프입니다:

[압축 파일 내용]

이 코드베이스에서 [특정 오류/문제]가 발생하고 있습니다. 지식 그래프를 분석하여 다음 질문에 답해주세요:

1. 문제가 발생할 수 있는 잠재적 원인은 무엇인가요?
2. 관련된 코드 구조와 의존성은 어떻게 되나요?
3. 문제를 해결하기 위한 접근 방법을 제안해주세요.
```

**코드 개선:**

```
다음은 코드베이스의 압축된 지식 그래프입니다:

[압축 파일 내용]

이 코드베이스를 개선하기 위한 리팩토링 제안을 해주세요. 특히 다음 측면을 고려해주세요:

1. 코드 구조의 개선점
2. 잠재적인 기술적 부채
3. 모듈화 및 재사용성 향상 방안
4. 성능 최적화 가능성
```

## 6. 결론

CntxtPY가 생성하는 압축된 지식 그래프는 LLM에 효과적으로 전달하여 다양한 코드 분석 작업에 활용할 수 있습니다. 이 보고서에서 제시한 방법들은 토큰 제한, 포맷 호환성, 정보 밀도와 같은 주요 고려사항을 해결하는 데 도움이 됩니다.

가장 효과적인 접근법은 코드베이스의 크기와 특성, 그리고 수행하려는 분석 작업의 유형에 따라 달라질 수 있습니다. 작은 코드베이스의 경우 직접 프롬프트 삽입이 간단하고 효과적일 수 있지만, 대규모 코드베이스의 경우 청크 기반 접근법이나 선택적 정보 추출이 더 적합할 수 있습니다.

어떤 방법을 선택하든, 명확한 지시사항과 최적화된 프롬프트를 통해 LLM이 압축된 지식 그래프를 효과적으로 이해하고 분석할 수 있도록 돕는 것이 중요합니다.
