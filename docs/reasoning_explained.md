# 추론(Reasoning)이란? - LLM과의 차이

## TL;DR

❌ **온톨로지 추론은 LLM을 돌리는 게 아닙니다!**

✅ **온톨로지 추론 = 수학적 논리 규칙을 자동으로 적용하는 것**

---

## 1. 온톨로지 추론 vs LLM - 근본적 차이

| 측면 | 온톨로지 Reasoner | LLM (GPT, Claude 등) |
|------|------------------|---------------------|
| **원리** | 논리적 규칙 (Deductive Logic) | 통계적 패턴 (Statistical Learning) |
| **결과** | 100% 결정론적 | 확률적 (같은 질문에 다른 답) |
| **정확도** | 규칙 내에서 100% 정확 | 할루시네이션 가능 |
| **속도** | 매우 빠름 (밀리초) | 느림 (초 단위) |
| **리소스** | CPU 최소, GPU 불필요 | GPU 필요, 메모리 많이 사용 |
| **근거** | 논리적으로 증명 가능 | "왜 그렇게 답했는지" 설명 어려움 |
| **범위** | 정의된 규칙만 적용 | 학습한 모든 지식 활용 |
| **신뢰성** | 미션 크리티컬 시스템 사용 가능 | 보조 도구로 적합 |

---

## 2. 온톨로지 추론의 원리

### 2.1 기본 원리: 삼단논법 (Syllogism)

**고전적인 예**:
```
규칙 1: 모든 사람은 죽는다
규칙 2: 소크라테스는 사람이다
추론 결과: 소크라테스는 죽는다  ← 자동으로 도출!
```

**온톨로지 표현**:
```turtle
# 입력 (개발자가 정의)
:Human rdfs:subClassOf :Mortal .
:Socrates rdf:type :Human .

# 추론 (Reasoner가 자동 계산)
:Socrates rdf:type :Mortal .  # 자동으로 추가됨!
```

### 2.2 게임 예시로 이해하기

**입력 (온톨로지에 정의한 것)**:
```turtle
# 규칙
:Sword rdfs:subClassOf :Weapon .
:Weapon rdfs:subClassOf :Equipment .
:Equipment rdfs:subClassOf :Item .

# 데이터
:Excalibur rdf:type :Sword .
```

**Reasoner 실행 → 자동 추론 결과**:
```turtle
:Excalibur rdf:type :Sword .       # (원래 입력)
:Excalibur rdf:type :Weapon .      # ← 추론됨!
:Excalibur rdf:type :Equipment .   # ← 추론됨!
:Excalibur rdf:type :Item .        # ← 추론됨!
```

**과정**:
1. Reasoner가 `rdfs:subClassOf` 규칙을 읽음
2. "엑스칼리버는 검" + "검은 무기" → "엑스칼리버는 무기" (논리적 결론)
3. "엑스칼리버는 무기" + "무기는 장비" → "엑스칼리버는 장비"
4. 반복...

**LLM이었다면?**
- 매번 "엑스칼리버가 무기인가요?"라고 물어봐야 함
- 답변이 학습 데이터에 따라 달라질 수 있음
- "잘 모르겠지만 아마도 무기일 것 같습니다" 같은 불확실한 답

---

## 3. 추론의 실용적 예시

### 예시 1: 계층 구조 자동 추론

**시나리오**: 새로운 아이템 타입 "마법검" 추가

**온톨로지 추론**:
```turtle
# 1. 새 클래스 정의만 추가
:MagicSword rdfs:subClassOf :Sword .

# 2. 인스턴스 생성
:Excalibur rdf:type :MagicSword .

# 3. Reasoner가 자동으로 추론
:Excalibur rdf:type :MagicSword .  # 명시적
:Excalibur rdf:type :Sword .       # 추론
:Excalibur rdf:type :Weapon .      # 추론
:Excalibur rdf:type :Equipment .   # 추론
:Excalibur rdf:type :Item .        # 추론
```

**쿼리**:
```sparql
# "모든 무기는?" 쿼리
SELECT ?item WHERE { ?item rdf:type :Weapon }

# 결과: Excalibur가 자동으로 포함됨!
# 쿼리를 수정할 필요가 전혀 없음
```

**LLM으로 한다면?**
- 매번 "엑스칼리버는 무기인가요?" 물어봐야 함
- 프롬프트에 계층 구조를 매번 설명해야 함
- 비용과 시간이 많이 듦

---

### 예시 2: 복잡한 제약 조건 추론

**시나리오**: "레벨 50 이상 몬스터는 보스다"

**온톨로지**:
```turtle
# 규칙 정의 (한 번만)
:Boss owl:equivalentClass [
  rdf:type owl:Class ;
  owl:intersectionOf (
    :Monster
    [ rdf:type owl:Restriction ;
      owl:onProperty :hasLevel ;
      owl:someValuesFrom [
        rdf:type rdfs:Datatype ;
        owl:onDatatype xsd:integer ;
        owl:withRestrictions ([ xsd:minInclusive 50 ])
      ]
    ]
  )
] .

# 데이터 입력
:Dragon rdf:type :Monster ;
        :hasLevel 55 .

:Slime rdf:type :Monster ;
       :hasLevel 5 .

# Reasoner 실행 → 자동 추론
:Dragon rdf:type :Boss .   # ← 자동으로 분류됨!
:Slime rdf:type :Boss .    # ← 추론되지 않음 (레벨 조건 미충족)
```

**쿼리**:
```sparql
SELECT ?boss WHERE { ?boss rdf:type :Boss }
# 결과: Dragon (자동 분류됨)
```

**LLM으로 한다면?**
```python
# 매번 이런 코드 필요
for monster in monsters:
    prompt = f"이 몬스터 {monster.name} (레벨 {monster.level})는 보스인가요?"
    answer = llm.ask(prompt)  # 비용 발생, 느림, 불확실
```

---

### 예시 3: 전이적 관계 (Transitive Property)

**시나리오**: "A가 B를 포함하고, B가 C를 포함하면, A는 C를 포함한다"

**온톨로지**:
```turtle
# 규칙 정의
:contains rdf:type owl:TransitiveProperty .

# 데이터
:QuestChain1 :contains :Quest1 .
:Quest1 :contains :SubQuest1A .
:SubQuest1A :contains :Task1 .

# Reasoner가 자동 추론
:QuestChain1 :contains :SubQuest1A .  # ← 추론됨!
:QuestChain1 :contains :Task1 .       # ← 추론됨!
:Quest1 :contains :Task1 .            # ← 추론됨!
```

**쿼리**:
```sparql
# "QuestChain1이 포함하는 모든 것은?"
SELECT ?item WHERE { :QuestChain1 :contains ?item }

# 결과: Quest1, SubQuest1A, Task1 (모두 자동 포함)
```

---

## 4. Reasoner의 작동 방식

### 4.1 Reasoner는 소프트웨어 엔진입니다

**Reasoner의 종류**:
- **HermiT** (Java 기반, Hypertableau 알고리즘)
- **Pellet** (Java 기반, Tableau 알고리즘)
- **ELK** (OWL EL 프로파일 특화)
- **FaCT++** (C++ 기반, 빠름)

**작동 과정**:
```
1. 온톨로지 로드 (클래스, 속성, 규칙, 데이터)
     ↓
2. 논리 규칙 적용 (rdfs:subClassOf, owl:TransitiveProperty 등)
     ↓
3. 모순 검사 (일관성 검증)
     ↓
4. 추론된 사실 추가 (inferred axioms)
     ↓
5. 결과 반환
```

### 4.2 추론 예시 - 실제로 어떻게 계산되는가?

**입력**:
```turtle
:Sword rdfs:subClassOf :Weapon .
:Weapon rdfs:subClassOf :Equipment .
:Excalibur rdf:type :Sword .
```

**Reasoner 내부 처리** (의사 코드):
```python
# RDFS Subclass 추론 규칙
for triple in ontology:
    if triple.predicate == "rdf:type":
        instance = triple.subject
        class_a = triple.object

        # Class hierarchy 탐색
        for ancestor in find_all_superclasses(class_a):
            infer(f"{instance} rdf:type {ancestor}")

# 결과:
# find_all_superclasses(:Sword) → [:Weapon, :Equipment, :Item]
# 따라서 추론:
#   :Excalibur rdf:type :Weapon
#   :Excalibur rdf:type :Equipment
#   :Excalibur rdf:type :Item
```

**핵심**: 정해진 알고리즘이 **확실하게** 실행됨. 추측이나 확률 없음!

---

## 5. LLM과의 비교 - 구체적 예시

### 시나리오: "엑스칼리버는 장비인가?"

#### 온톨로지 Reasoner 방식

**입력**:
```turtle
:Sword rdfs:subClassOf :Weapon .
:Weapon rdfs:subClassOf :Equipment .
:Excalibur rdf:type :Sword .
```

**쿼리**:
```sparql
ASK { :Excalibur rdf:type :Equipment }
```

**결과**: `true` (0.001초, 100% 확실)

**근거**:
```
:Excalibur rdf:type :Sword         (명시적 입력)
:Sword rdfs:subClassOf :Weapon      (명시적 입력)
→ :Excalibur rdf:type :Weapon       (추론 1)
:Weapon rdfs:subClassOf :Equipment  (명시적 입력)
→ :Excalibur rdf:type :Equipment    (추론 2, 답)
```

---

#### LLM 방식

**프롬프트**:
```
다음 정보를 기반으로 질문에 답해주세요:
- 검은 무기입니다
- 무기는 장비입니다
- 엑스칼리버는 검입니다

질문: 엑스칼리버는 장비인가요?
```

**결과**: "네, 엑스칼리버는 검이고, 검은 무기이며, 무기는 장비이므로 엑스칼리버는 장비입니다." (1-2초, 확률적)

**문제점**:
- 매번 프롬프트에 모든 정보를 넣어야 함
- 비용 발생 (API 호출)
- 같은 질문에 다르게 답할 수 있음
- 복잡한 계층에서는 실수 가능
- "왜 그렇게 답했는지" 명확한 논리 추적 어려움

---

## 6. 언제 무엇을 사용해야 하나?

### 온톨로지 Reasoner 사용 케이스

✅ **사용하기 좋은 경우**:
- 명확한 규칙이 있는 도메인 (게임 아이템 분류, 의료 진단 규칙 등)
- 100% 정확성이 필요한 경우
- 빠른 응답이 필요한 경우
- 규칙이 자주 바뀌는 경우 (규칙만 수정하면 자동 적용)
- 데이터베이스 쿼리 최적화

**예시**:
- "이 플레이어가 이 아이템을 장착할 수 있나?"
- "이 퀘스트의 선행 조건을 모두 만족했나?"
- "모든 희귀 아이템 목록"

### LLM 사용 케이스

✅ **사용하기 좋은 경우**:
- 자연어 이해가 필요한 경우
- 명확한 규칙을 정의하기 어려운 경우
- 창의적인 답변이 필요한 경우
- 맥락 이해가 중요한 경우

**예시**:
- "이 아이템 조합이 시너지가 좋나요?" (주관적)
- "초보자에게 추천할 빌드는?" (경험 기반)
- 자연어 쿼리 → SPARQL 변환
- 추론 결과를 자연어로 설명

---

## 7. 하이브리드 접근: 온톨로지 + LLM

**가장 강력한 방법**: 두 가지를 결합!

### 파이프라인 예시

```
1. 사용자 질문 (자연어)
   "엑스칼리버 얻으려면 뭐 해야 해?"
      ↓
2. LLM: 의도 파악 + SPARQL 생성
   "아이템 획득 경로 질의"
   → SPARQL 쿼리 생성
      ↓
3. 온톨로지 Reasoner: 정확한 데이터 추론 및 쿼리
   SELECT ?method ?location WHERE {
     :Excalibur :obtainedFrom ?location .
     ...
   }
   → 결과: [드래곤 처치, 무기상점 구매, ...]
      ↓
4. LLM: 결과를 자연어로 변환
   "엑스칼리버는 두 가지 방법으로 얻을 수 있어요:
    1. 레벨 55 드래곤을 처치하면 1% 확률로 드랍
    2. 무기 상점에서 10,000 골드에 구매"
```

**장점**:
- LLM: 자연어 인터페이스
- 온톨로지: 정확한 데이터와 추론
- 둘의 장점을 모두 활용

---

## 8. 실습: 추론 체험하기 (다음 단계에서)

Protégé를 설치하면 직접 체험할 수 있습니다:

1. 클래스 계층 정의 (Sword → Weapon → Equipment)
2. 인스턴스 생성 (Excalibur: Sword)
3. **Reasoner 실행** (메뉴 → Reasoner → Start)
4. Excalibur를 보면 자동으로 Weapon, Equipment 타입이 추가된 것 확인!

**시각적으로 확인 가능**:
- Asserted (명시적 입력): 노란색
- Inferred (추론 결과): 연한 파란색

---

## 요약

### 핵심 정리

| 질문 | 답변 |
|------|------|
| 추론이 LLM인가? | ❌ 아니요. 논리 규칙 기반 계산입니다 |
| 얼마나 빠른가? | ✅ 밀리초 단위 (LLM보다 1000배 빠름) |
| 얼마나 정확한가? | ✅ 100% 정확 (규칙 내에서) |
| 비용이 드나? | ✅ 무료 (로컬에서 실행) |
| GPU가 필요한가? | ❌ CPU만으로 충분 |
| 할루시네이션이 있나? | ❌ 없음 (정의된 규칙만 적용) |

### 비유

- **온톨로지 Reasoner** = 수학 공식 계산기
  - "2 + 2 = ?" → 항상 "4"
  - 빠르고 정확함

- **LLM** = 똑똑한 친구
  - "2 + 2 = ?" → 보통 "4"라고 답하지만, 가끔 실수하거나 "음... 아마도 4일 것 같은데..."

### 당신의 게임 챗봇에서

- **온톨로지**: 아이템 분류, 획득 경로, 레벨 제한 → 정확하게 추론
- **LLM**: 자연어 대화, 추천, 설명 → 사용자 친화적

**결론**: 둘 다 "추론"이라는 단어를 쓰지만, **완전히 다른 메커니즘**입니다!

---

## 다음 단계

Phase 1.2에서 RDF/RDFS 문법을 배우면, 이런 추론 규칙을 직접 작성할 수 있습니다!
