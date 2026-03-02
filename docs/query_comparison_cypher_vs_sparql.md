# Cypher vs SPARQL - 실전 쿼리 비교

## 사용 사례: "엑스칼리버 얻는 방법 알려줘"

### 현재 시스템 (Neo4j + LLM)

```
사용자 질문: "엑스칼리버 얻는 방법 알려줘"
    ↓
1. LLM이 의도 파악
    ↓
2. Cypher 쿼리 생성 및 실행
    ↓
3. 결과를 LLM에 전달
    ↓
4. LLM이 자연어로 답변
```

---

## 1. 데이터 구조 비교

### Neo4j 그래프 모델

```cypher
// 노드
(e:Item:Weapon:Sword {name: "Excalibur", level: 50, attack: 150})
(d:Monster {name: "Dragon", level: 55, location: "Dragon's Lair"})
(s:Shop {name: "Weapon Shop", location: "Town Square"})
(q:Quest {name: "Dragon Slayer", rewardType: "drop"})

// 관계 (엣지)
(e)-[:DROPPED_BY {rate: 0.01}]->(d)
(e)-[:SOLD_AT {price: 10000}]->(s)
(e)-[:QUEST_REWARD]->(q)
```

**그래프 시각화**:
```
(Excalibur) --[DROPPED_BY]--> (Dragon)
     |
     +------[SOLD_AT]-------> (WeaponShop)
     |
     +----[QUEST_REWARD]----> (DragonSlayerQuest)
```

### 온톨로지 모델 (RDF)

```turtle
@prefix : <http://example.org/game#> .
@prefix rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .

# 클래스 계층 (스키마)
:ObtainMethod a rdfs:Class .
:MonsterDrop rdfs:subClassOf :ObtainMethod .
:ShopPurchase rdfs:subClassOf :ObtainMethod .
:QuestReward rdfs:subClassOf :ObtainMethod .

# 속성 정의
:obtainedFrom a rdf:Property ;
              rdfs:domain :Item ;
              rdfs:range :ObtainMethod .

# 인스턴스 데이터
:Excalibur a :Sword ;
           :hasName "Excalibur" ;
           :hasLevel 50 ;
           :hasAttack 150 ;
           :obtainedFrom :DragonDrop ,
                         :WeaponShopPurchase ,
                         :DragonSlayerReward .

# 획득 방법 상세
:DragonDrop a :MonsterDrop ;
            :monster :Dragon ;
            :dropRate 0.01 ;
            :location :DragonsLair .

:WeaponShopPurchase a :ShopPurchase ;
                    :shop :WeaponShop ;
                    :price 10000 ;
                    :location :TownSquare .

:DragonSlayerReward a :QuestReward ;
                    :quest :DragonSlayerQuest .

# 장소와 몬스터
:Dragon a :Monster ;
        :hasName "Dragon" ;
        :hasLevel 55 ;
        :spawnsAt :DragonsLair .

:DragonsLair a :Location ;
             :hasName "Dragon's Lair" .

:WeaponShop a :Shop ;
            :hasName "Weapon Shop" ;
            :locatedAt :TownSquare .

:TownSquare a :Location ;
            :hasName "Town Square" .
```

---

## 2. 쿼리 비교: "엑스칼리버 얻는 방법"

### 2.1 Neo4j Cypher 쿼리

#### 단계 1: 아이템 찾기 → 획득 방법 찾기

```cypher
// 방법 1: 모든 획득 경로 찾기 (관계 타입 수동 나열)
MATCH (item:Item {name: "Excalibur"})-[r]->(location)
WHERE type(r) IN ["DROPPED_BY", "SOLD_AT", "QUEST_REWARD"]
RETURN
  type(r) as method,
  location.name as locationName,
  CASE
    WHEN type(r) = "DROPPED_BY" THEN location.location
    WHEN type(r) = "SOLD_AT" THEN location.location
    ELSE null
  END as place,
  r.rate as dropRate,
  r.price as price
```

**결과**:
```json
[
  {
    "method": "DROPPED_BY",
    "locationName": "Dragon",
    "place": "Dragon's Lair",
    "dropRate": 0.01,
    "price": null
  },
  {
    "method": "SOLD_AT",
    "locationName": "Weapon Shop",
    "place": "Town Square",
    "dropRate": null,
    "price": 10000
  },
  {
    "method": "QUEST_REWARD",
    "locationName": "Dragon Slayer",
    "place": null,
    "dropRate": null,
    "price": null
  }
]
```

#### 단계 2: 더 구체적인 정보 (2단계 쿼리)

```cypher
// 몬스터 드랍 상세 정보
MATCH (item:Item {name: "Excalibur"})-[r:DROPPED_BY]->(monster:Monster)
RETURN
  monster.name as monsterName,
  monster.level as monsterLevel,
  monster.location as location,
  r.rate as dropRate

UNION

// 상점 구매 상세 정보
MATCH (item:Item {name: "Excalibur"})-[r:SOLD_AT]->(shop:Shop)
RETURN
  shop.name as shopName,
  shop.location as location,
  r.price as price,
  null as dropRate

UNION

// 퀘스트 보상 상세 정보
MATCH (item:Item {name: "Excalibur"})-[r:QUEST_REWARD]->(quest:Quest)
RETURN
  quest.name as questName,
  null as location,
  null as price,
  null as dropRate
```

**문제점**:
- ❌ 관계 타입을 수동으로 나열해야 함 (`DROPPED_BY`, `SOLD_AT`, `QUEST_REWARD`)
- ❌ 새로운 획득 방법 추가 시 쿼리 수정 필요
- ❌ UNION으로 여러 쿼리를 합쳐야 함
- ❌ 결과 구조가 불균일 (null 값 많음)

---

### 2.2 SPARQL 쿼리 (온톨로지)

#### 단계 1: 기본 쿼리 (모든 획득 방법)

```sparql
PREFIX : <http://example.org/game#>
PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

SELECT ?method ?methodType ?details
WHERE {
  :Excalibur :obtainedFrom ?method .
  ?method rdf:type ?methodType .

  # 획득 방법별 상세 정보 (OPTIONAL로 유연하게)
  OPTIONAL { ?method :monster ?monster . ?monster :hasName ?monsterName }
  OPTIONAL { ?method :shop ?shop . ?shop :hasName ?shopName }
  OPTIONAL { ?method :quest ?quest . ?quest :hasName ?questName }
  OPTIONAL { ?method :location ?loc . ?loc :hasName ?locationName }
  OPTIONAL { ?method :dropRate ?dropRate }
  OPTIONAL { ?method :price ?price }

  BIND(CONCAT(
    COALESCE(?monsterName, ""),
    COALESCE(?shopName, ""),
    COALESCE(?questName, "")
  ) as ?details)
}
```

**결과**:
```json
[
  {
    "method": ":DragonDrop",
    "methodType": ":MonsterDrop",
    "details": "Dragon",
    "locationName": "Dragon's Lair",
    "dropRate": 0.01
  },
  {
    "method": ":WeaponShopPurchase",
    "methodType": ":ShopPurchase",
    "details": "Weapon Shop",
    "locationName": "Town Square",
    "price": 10000
  },
  {
    "method": ":DragonSlayerReward",
    "methodType": ":QuestReward",
    "details": "Dragon Slayer"
  }
]
```

**장점**:
- ✅ 관계 타입을 나열할 필요 없음 (`:obtainedFrom`만 사용)
- ✅ 새로운 획득 방법 추가 시 쿼리 수정 불필요
- ✅ 하나의 쿼리로 모든 정보 조회
- ✅ OPTIONAL로 유연한 스키마

---

#### 단계 2: Reasoner를 활용한 추론 쿼리

**시나리오**: "모든 몬스터 드랍 아이템 찾기"

**추가 온톨로지 정의**:
```turtle
# 규칙 추가
:MonsterDrop rdfs:subClassOf :ObtainMethod .
:BossDrop rdfs:subClassOf :MonsterDrop .  # 보스도 몬스터의 일종

# 보스 드랍 추가
:DragonKingDrop a :BossDrop ;
                :monster :DragonKing ;
                :dropRate 0.05 .

:LegendarySword :obtainedFrom :DragonKingDrop .
```

**Neo4j Cypher** (수동 처리):
```cypher
MATCH (item:Item)-[r]->(monster:Monster)
WHERE type(r) IN ["DROPPED_BY", "BOSS_DROP"]  // 수동 나열 필요!
RETURN item.name, monster.name
```

**SPARQL** (자동 추론):
```sparql
SELECT ?item ?monster
WHERE {
  ?item :obtainedFrom ?method .
  ?method rdf:type :MonsterDrop .  # MonsterDrop의 하위 클래스 자동 포함!
  ?method :monster ?monster .
}
```

**Reasoner 실행 후 결과**:
- Excalibur (MonsterDrop)
- LegendarySword (BossDrop ⊆ MonsterDrop) ← **자동으로 포함됨!**

---

## 3. LLM 통합 비교

### 3.1 Neo4j + LLM 파이프라인

```python
# 1. 사용자 질문
user_query = "엑스칼리버 얻는 방법 알려줘"

# 2. LLM이 Cypher 생성
prompt = f"""
다음 질문을 Cypher 쿼리로 변환하세요:
질문: {user_query}

스키마:
- 노드: Item, Monster, Shop, Quest
- 관계: DROPPED_BY, SOLD_AT, QUEST_REWARD
"""

cypher_query = llm.generate(prompt)
# 결과: MATCH (i:Item {{name: "Excalibur"}})-[r]->(loc)
#       WHERE type(r) IN ["DROPPED_BY", "SOLD_AT", "QUEST_REWARD"]
#       RETURN ...

# 3. Neo4j 쿼리 실행
results = neo4j.run(cypher_query)

# 4. 결과를 자연어로 변환
answer_prompt = f"""
다음 데이터를 바탕으로 자연어로 답변하세요:
데이터: {results}
질문: {user_query}
"""

answer = llm.generate(answer_prompt)
# 결과: "엑스칼리버는 세 가지 방법으로 얻을 수 있습니다:
#        1. 드래곤을 처치하면 1% 확률로 드랍 (위치: Dragon's Lair)
#        2. 무기 상점에서 10,000골드에 구매 (위치: Town Square)
#        3. 드래곤 슬레이어 퀘스트 보상"
```

**문제점**:
- LLM이 스키마(관계 타입)를 정확히 알아야 함
- 스키마 변경 시 프롬프트 수정 필요
- 복잡한 쿼리는 LLM이 생성하기 어려움

---

### 3.2 온톨로지 + LLM 파이프라인

```python
# 1. 사용자 질문
user_query = "엑스칼리버 얻는 방법 알려줘"

# 2. LLM이 SPARQL 생성 (더 추상적)
prompt = f"""
다음 질문을 SPARQL 쿼리로 변환하세요:
질문: {user_query}

온톨로지 스키마:
- 클래스: Item, ObtainMethod (하위: MonsterDrop, ShopPurchase, QuestReward)
- 속성: obtainedFrom
"""

sparql_query = llm.generate(prompt)
# 결과: SELECT ?method ?type WHERE {{
#         :Excalibur :obtainedFrom ?method .
#         ?method rdf:type ?type .
#       }}

# 3. SPARQL 쿼리 실행 (Reasoner 자동 추론)
results = sparql_endpoint.query(sparql_query)

# 4. 추론된 정보 포함
# Reasoner가 자동으로:
# - MonsterDrop의 하위 타입(BossDrop) 포함
# - 계층 구조 추론
# - 제약 조건 검증

# 5. 결과를 자연어로 변환
answer = llm.generate(f"다음 데이터로 답변: {results}")
```

**장점**:
- ✅ LLM이 개별 관계 타입을 몰라도 됨 (`:obtainedFrom` 하나만)
- ✅ 스키마 변경 시 온톨로지만 수정, 쿼리는 그대로
- ✅ Reasoner가 자동 추론해서 누락 방지

---

## 4. 실전 시나리오 비교

### 시나리오 1: "레벨 50 이하로 얻을 수 있는 아이템은?"

**Neo4j Cypher**:
```cypher
MATCH (item:Item)-[r]->(source)
WHERE type(r) IN ["DROPPED_BY", "SOLD_AT", "QUEST_REWARD"]
  AND (
    (type(r) = "DROPPED_BY" AND source.level <= 50) OR
    (type(r) = "SOLD_AT") OR
    (type(r) = "QUEST_REWARD" AND source.requiredLevel <= 50)
  )
RETURN item.name
```

**SPARQL** (온톨로지):
```sparql
SELECT ?item
WHERE {
  ?item :obtainedFrom ?method .
  ?method :requiredLevel ?level .
  FILTER (?level <= 50)
}
```

**추론 활용**:
```turtle
# 온톨로지에 규칙 추가
:EasyObtain owl:equivalentClass [
  a owl:Restriction ;
  owl:onProperty :obtainedFrom ;
  owl:someValuesFrom [
    a owl:Restriction ;
    owl:onProperty :requiredLevel ;
    owl:someValuesFrom [
      a rdfs:Datatype ;
      owl:onDatatype xsd:integer ;
      owl:withRestrictions ([ xsd:maxInclusive 50 ])
    ]
  ]
] .

# 쿼리
SELECT ?item
WHERE {
  ?item rdf:type :EasyObtain .  # Reasoner가 자동 분류!
}
```

---

### 시나리오 2: "새로운 획득 방법 추가" (제작 Crafting)

**Neo4j 변경사항**:
```cypher
// 1. 새 관계 타입 추가
(Excalibur)-[:CRAFTED_FROM {materials: ["Iron", "MagicStone"]}]->(Recipe)

// 2. 모든 쿼리 수정 필요!
MATCH (item:Item {name: "Excalibur"})-[r]->(location)
WHERE type(r) IN ["DROPPED_BY", "SOLD_AT", "QUEST_REWARD", "CRAFTED_FROM"]  // ← 추가
RETURN ...
```

**온톨로지 변경사항**:
```turtle
# 1. 새 클래스만 추가
:Crafting rdfs:subClassOf :ObtainMethod .

:ExcaliburCrafting a :Crafting ;
                   :materials :IronOre, :MagicStone ;
                   :recipe :ExcaliburRecipe .

:Excalibur :obtainedFrom :ExcaliburCrafting .

# 2. 쿼리는 수정 불필요!
# 기존 쿼리가 자동으로 새 획득 방법 포함
SELECT ?item ?method
WHERE {
  ?item :obtainedFrom ?method .
  ?method rdf:type :ObtainMethod .  # Crafting도 자동 포함!
}
```

---

### 시나리오 3: "엑스칼리버와 비슷한 방법으로 얻는 아이템은?"

**Neo4j Cypher**:
```cypher
// 1. 엑스칼리버의 획득 방법 찾기
MATCH (e:Item {name: "Excalibur"})-[r1]->(source1)

// 2. 같은 타입의 관계를 가진 다른 아이템 찾기
MATCH (other:Item)-[r2]->(source2)
WHERE type(r1) = type(r2)
  AND other.name <> "Excalibur"
RETURN DISTINCT other.name
```

**SPARQL** (온톨로지):
```sparql
SELECT DISTINCT ?otherItem
WHERE {
  # 엑스칼리버의 획득 방법 타입
  :Excalibur :obtainedFrom ?exMethod .
  ?exMethod rdf:type ?methodType .

  # 같은 타입의 획득 방법을 가진 다른 아이템
  ?otherItem :obtainedFrom ?otherMethod .
  ?otherMethod rdf:type ?methodType .

  FILTER (?otherItem != :Excalibur)
}
```

**추론 활용**:
```sparql
# "몬스터 드랍으로 얻는 아이템"
SELECT ?item
WHERE {
  ?item :obtainedFrom ?method .
  ?method rdf:type :MonsterDrop .  # BossDrop도 자동 포함!
}
```

---

## 5. 성능 비교

### 5.1 단순 쿼리 (1-hop)

| | Neo4j | 온톨로지 (SPARQL) |
|---|-------|------------------|
| **속도** | 매우 빠름 (ms) | 빠름 (ms~수십ms) |
| **확장성** | 수백만 노드 OK | 수십만~백만 트리플 |
| **메모리** | 효율적 | Reasoner 사용 시 더 많이 필요 |

**결론**: 단순 그래프 탐색은 Neo4j가 우세

### 5.2 복잡한 추론 쿼리

| | Neo4j | 온톨로지 (SPARQL + Reasoner) |
|---|-------|------------------------------|
| **쿼리 복잡도** | 높음 (수동 로직) | 낮음 (선언적 규칙) |
| **유지보수** | 어려움 (쿼리 수정) | 쉬움 (온톨로지만 수정) |
| **정확성** | 개발자 책임 | Reasoner 보장 |

**결론**: 복잡한 추론은 온톨로지가 우세

---

## 6. 하이브리드 접근: Neo4j + 온톨로지

### 권장 아키텍처

```
┌─────────────────────────────────────────┐
│          사용자 질문 (자연어)              │
└──────────────┬──────────────────────────┘
               ↓
        ┌──────────────┐
        │     LLM      │ ← 온톨로지 스키마 참조
        │  (의도 파악) │
        └──────┬───────┘
               ↓
        ┌──────────────┐
        │ 쿼리 분류     │
        └──┬────────┬──┘
           ↓        ↓
    [단순 조회]  [복잡한 추론]
           ↓        ↓
    ┌──────────┐ ┌──────────────┐
    │  Neo4j   │ │ 온톨로지      │
    │  Cypher  │ │ SPARQL       │
    │          │ │ + Reasoner   │
    └────┬─────┘ └──────┬───────┘
         ↓              ↓
    ┌────────────────────────┐
    │   결과 통합 & 캐싱      │
    └───────────┬────────────┘
                ↓
         ┌──────────────┐
         │     LLM      │
         │ (자연어 생성) │
         └──────────────┘
```

### 역할 분담

**Neo4j 담당**:
- 대용량 그래프 쿼리 (수백만 노드)
- 실시간 경로 탐색
- 복잡한 그래프 알고리즘 (최단 경로, PageRank 등)
- 예: "엑스칼리버를 가장 빨리 얻는 퀘스트 체인은?"

**온톨로지 담당**:
- 스키마 정의 (개념 계층, 제약 조건)
- 추론 규칙 적용
- 데이터 검증 및 일관성 체크
- 예: "이 장비를 플레이어가 착용할 수 있나?" (레벨, 클래스 제약)

**동기화**:
```python
# 온톨로지에서 스키마 정의
# → Neo4j에 스키마 적용 (constraint, index)

# Neo4j에서 데이터 변경
# → 주기적으로 온톨로지 동기화 (일관성 체크)
```

---

## 7. 실제 구현 예시

### 7.1 Python 코드 - Neo4j

```python
from neo4j import GraphDatabase

# 연결
driver = GraphDatabase.driver("bolt://localhost:7687")

def get_obtain_methods_cypher(item_name):
    with driver.session() as session:
        query = """
        MATCH (item:Item {name: $name})-[r]->(source)
        WHERE type(r) IN ["DROPPED_BY", "SOLD_AT", "QUEST_REWARD"]
        RETURN
          type(r) as method,
          source.name as sourceName,
          r.rate as dropRate,
          r.price as price
        """
        result = session.run(query, name=item_name)
        return [record.data() for record in result]

# 사용
methods = get_obtain_methods_cypher("Excalibur")
print(methods)
```

### 7.2 Python 코드 - SPARQL (Owlready2)

```python
from owlready2 import *

# 온톨로지 로드
onto = get_ontology("http://example.org/game.owl").load()

def get_obtain_methods_sparql(item_name):
    query = f"""
    PREFIX : <http://example.org/game#>
    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>

    SELECT ?method ?methodType ?details
    WHERE {{
      :{item_name} :obtainedFrom ?method .
      ?method rdf:type ?methodType .
      OPTIONAL {{ ?method :monster ?m . ?m :hasName ?details }}
      OPTIONAL {{ ?method :shop ?s . ?s :hasName ?details }}
      OPTIONAL {{ ?method :quest ?q . ?q :hasName ?details }}
    }}
    """

    results = list(default_world.sparql(query))
    return results

# Reasoner 실행 (추론)
with onto:
    sync_reasoner_pellet(infer_property_values=True)

# 사용
methods = get_obtain_methods_sparql("Excalibur")
print(methods)
```

### 7.3 LLM 통합 (하이브리드)

```python
import openai

def answer_question(user_query):
    # 1. 의도 분류
    classification = llm_classify(user_query)
    # 결과: {"type": "obtain_method", "item": "Excalibur"}

    if classification["type"] == "obtain_method":
        # 2-A. 단순 조회 → Neo4j
        if is_simple_query(user_query):
            data = get_obtain_methods_cypher(classification["item"])

        # 2-B. 복잡한 추론 → 온톨로지
        else:
            data = get_obtain_methods_sparql(classification["item"])

    # 3. 자연어 생성
    prompt = f"""
    다음 데이터를 바탕으로 친절하게 답변하세요:
    질문: {user_query}
    데이터: {data}
    """
    answer = openai.ChatCompletion.create(
        model="gpt-4",
        messages=[{"role": "user", "content": prompt}]
    )

    return answer.choices[0].message.content

# 사용
print(answer_question("엑스칼리버 얻는 방법 알려줘"))
```

---

## 8. 요약 비교표

### 쿼리 작성

| 측면 | Neo4j Cypher | SPARQL (온톨로지) |
|------|-------------|------------------|
| **문법** | 그래프 패턴 매칭 | Triple 패턴 매칭 |
| **가독성** | 높음 (ASCII art) | 중간 |
| **확장성** | 하드코딩 많음 | 선언적, 유연함 |
| **추론** | 수동 (쿼리에 로직 포함) | 자동 (Reasoner) |
| **스키마 의존** | 높음 (관계 타입 명시) | 낮음 (계층 자동 탐색) |

### LLM 통합

| 측면 | Neo4j + LLM | 온톨로지 + LLM |
|------|------------|----------------|
| **쿼리 생성** | LLM이 스키마 알아야 함 | 추상적 개념만 알아도 됨 |
| **유지보수** | 스키마 변경 시 프롬프트 수정 | 온톨로지만 수정 |
| **정확성** | LLM 의존 | Reasoner 검증 |
| **복잡도** | 복잡한 쿼리 생성 어려움 | 선언적 규칙으로 간단 |

### 성능

| 작업 | Neo4j | 온톨로지 |
|------|-------|---------|
| 단순 조회 | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ |
| 복잡한 추론 | ⭐⭐⭐ | ⭐⭐⭐⭐⭐ |
| 대용량 데이터 | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ |
| 스키마 변경 | ⭐⭐ | ⭐⭐⭐⭐⭐ |

---

## 9. 결론 및 권장 사항

### 당신의 사용 사례에 대한 권장

**현재**: Neo4j + LLM
**→ 단계적 전환**:

#### Phase 1: 하이브리드 시작
1. **온톨로지로 스키마 정의** (개념, 계층, 제약)
2. **Neo4j는 데이터 저장소로 유지**
3. **LLM이 온톨로지 스키마 참조**해서 쿼리 생성

#### Phase 2: 점진적 이전
1. **복잡한 추론 쿼리**부터 SPARQL로 전환
2. **단순 조회**는 Neo4j 유지
3. 두 시스템 동기화

#### Phase 3: 완전 전환 (선택)
1. 모든 데이터를 RDF로 마이그레이션
2. GraphDB 또는 Stardog 같은 전문 트리플스토어 사용
3. Neo4j 폐기

### 권장 도구

**온톨로지 개발**:
- Protégé (에디터)
- Owlready2 (Python 라이브러리)

**트리플스토어** (RDF 데이터베이스):
- Apache Jena Fuseki (오픈소스)
- GraphDB (무료/상용)
- Stardog (상용, 강력한 추론)

**하이브리드**:
- Neo4j (그래프 DB)
- + RDF4J / Jena (RDF 처리)
- + 동기화 스크립트

---

## 다음 단계

실제로 Protégé에서 온톨로지를 만들고 SPARQL 쿼리를 실행해볼까요?
