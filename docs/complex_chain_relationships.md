# 복잡한 체인 관계: 아이템 → 드랍테이블 → 몬스터 → 등급 → 보상

## 시나리오: 실제 게임 데이터 구조

```
아이템
  ↓ (포함됨)
드랍테이블
  ↓ (속함)
몬스터
  ↓ (등급 가짐)
몬스터 등급
  ↓ (보상 부여)
등급 보상
```

### 구체적 예시

```
엑스칼리버
  ↓ inDropTable (1% 확률)
드랍테이블#123
  ↓ droppedBy
드래곤
  ↓ hasRank
보스 등급
  ↓ grantsReward
보스 처치 보상 (골드 +50%, 경험치 +100%)
```

---

## 1. Neo4j에서의 처리

### 1.1 데이터 모델링

```cypher
// 노드 생성
CREATE (item:Item {name: "Excalibur", level: 50, attack: 150})
CREATE (dt:DropTable {id: "DT_123", name: "Dragon Drop Table"})
CREATE (monster:Monster {name: "Dragon", level: 55, hp: 5000})
CREATE (rank:MonsterRank {name: "Boss", tier: 3})
CREATE (reward:RankReward {
  goldBonus: 0.5,
  expBonus: 1.0,
  description: "Boss Kill Bonus"
})

// 관계 생성 (5단계 체인)
CREATE (item)-[:IN_DROP_TABLE {rate: 0.01}]->(dt)
CREATE (dt)-[:BELONGS_TO]->(monster)
CREATE (monster)-[:HAS_RANK]->(rank)
CREATE (rank)-[:GRANTS_REWARD]->(reward)
```

**그래프 시각화**:
```
(Excalibur) --[IN_DROP_TABLE]-> (DropTable#123)
                                      |
                                      | [BELONGS_TO]
                                      ↓
                                 (Dragon) --[HAS_RANK]-> (BossRank)
                                                              |
                                                              | [GRANTS_REWARD]
                                                              ↓
                                                         (BossReward)
```

### 1.2 쿼리: "엑스칼리버를 드랍하는 몬스터는?"

#### 쿼리 1: 기본 (2-hop)
```cypher
MATCH (item:Item {name: "Excalibur"})
      -[:IN_DROP_TABLE]->(dt:DropTable)
      -[:BELONGS_TO]->(monster:Monster)
RETURN
  monster.name as monsterName,
  monster.level as monsterLevel,
  dt.id as dropTableId
```

**문제**: 중간 노드(`DropTable`)가 노출됨

#### 쿼리 2: 전체 체인 (4-hop)
```cypher
MATCH (item:Item {name: "Excalibur"})
      -[:IN_DROP_TABLE {rate: rate}]->(dt:DropTable)
      -[:BELONGS_TO]->(monster:Monster)
      -[:HAS_RANK]->(rank:MonsterRank)
      -[:GRANTS_REWARD]->(reward:RankReward)
RETURN
  monster.name as monsterName,
  monster.level as monsterLevel,
  rank.name as rankName,
  reward.goldBonus as goldBonus,
  reward.expBonus as expBonus,
  rate as dropRate
```

**문제점**:
- ❌ **경로가 고정됨**: 정확히 이 순서대로만 탐색
- ❌ **관계 타입을 정확히 알아야 함**: `IN_DROP_TABLE`, `BELONGS_TO`, `HAS_RANK`, `GRANTS_REWARD`
- ❌ **중간 노드 노출**: `DropTable`은 내부 구현 디테일인데 쿼리에 드러남
- ❌ **구조 변경 시 쿼리 수정 필요**: 드랍테이블 제거하면 모든 쿼리 변경

### 1.3 쿼리: "보스 몬스터가 드랍하는 모든 아이템은?"

```cypher
// 역방향 탐색 (4-hop 역순)
MATCH (item:Item)
      -[:IN_DROP_TABLE]->(dt:DropTable)
      -[:BELONGS_TO]->(monster:Monster)
      -[:HAS_RANK]->(rank:MonsterRank {name: "Boss"})
RETURN item.name, monster.name
```

**문제**: 경로가 복잡해질수록 쿼리 가독성 저하

### 1.4 실무에서의 해결책 (Neo4j)

#### 해결책 A: 직접 관계 추가 (비정규화)

```cypher
// 중간 노드를 건너뛰는 직접 관계 추가
CREATE (item)-[:DROPPED_BY {rate: 0.01}]->(monster)

// 이제 간단한 쿼리 가능
MATCH (item:Item {name: "Excalibur"})-[:DROPPED_BY]->(monster)
RETURN monster.name
```

**장점**: 쿼리 간단
**단점**: 데이터 중복, 동기화 문제

#### 해결책 B: 가변 길이 경로 (Variable Length Path)

```cypher
// 1~5 hop 사이의 모든 경로 탐색
MATCH path = (item:Item {name: "Excalibur"})-[*1..5]->(monster:Monster)
RETURN monster.name
```

**장점**: 유연함
**단점**: 성능 저하, 관련 없는 경로도 포함

#### 해결책 C: 애플리케이션 레벨 처리

```python
# 여러 번 쿼리
item = get_item("Excalibur")
drop_tables = get_drop_tables(item.id)
monsters = [get_monster(dt.monster_id) for dt in drop_tables]
ranks = [get_rank(m.rank_id) for m in monsters]
```

**단점**: N+1 쿼리 문제, 네트워크 오버헤드

---

## 2. 온톨로지에서의 처리

### 2.1 데이터 모델링

```turtle
@prefix : <http://example.org/game#> .
@prefix rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .

# === 클래스 정의 ===
:Item a owl:Class .
:DropTable a owl:Class .
:Monster a owl:Class .
:MonsterRank a owl:Class .
:RankReward a owl:Class .

# === 기본 속성 (저수준) ===
:inDropTable a owl:ObjectProperty ;
             rdfs:domain :Item ;
             rdfs:range :DropTable .

:droppedBy a owl:ObjectProperty ;
           rdfs:domain :DropTable ;
           rdfs:range :Monster .

:hasRank a owl:ObjectProperty ;
         rdfs:domain :Monster ;
         rdfs:range :MonsterRank .

:grantsReward a owl:ObjectProperty ;
              rdfs:domain :MonsterRank ;
              rdfs:range :RankReward .

# === 핵심: Property Chain (속성 체인) ===
# "아이템 → 드랍테이블 → 몬스터" 를 "아이템 → 몬스터"로 간소화
:obtainedFromMonster a owl:ObjectProperty ;
                     rdfs:domain :Item ;
                     rdfs:range :Monster ;
                     owl:propertyChainAxiom (
                       :inDropTable
                       :droppedBy
                     ) .

# "아이템 → ... → 몬스터등급"으로 간소화
:droppedByRank a owl:ObjectProperty ;
               rdfs:domain :Item ;
               rdfs:range :MonsterRank ;
               owl:propertyChainAxiom (
                 :inDropTable
                 :droppedBy
                 :hasRank
               ) .

# "아이템 → ... → 보상"으로 간소화
:earnedWithReward a owl:ObjectProperty ;
                  rdfs:domain :Item ;
                  rdfs:range :RankReward ;
                  owl:propertyChainAxiom (
                    :inDropTable
                    :droppedBy
                    :hasRank
                    :grantsReward
                  ) .

# === 인스턴스 데이터 ===
:Excalibur a :Item ;
           :hasName "Excalibur" ;
           :hasLevel 50 ;
           :hasAttack 150 ;
           :inDropTable :DropTable123 .

:DropTable123 a :DropTable ;
              :hasName "Dragon Drop Table" ;
              :dropRate 0.01 ;
              :droppedBy :Dragon .

:Dragon a :Monster ;
        :hasName "Dragon" ;
        :hasLevel 55 ;
        :hasHP 5000 ;
        :hasRank :BossRank .

:BossRank a :MonsterRank ;
          :hasName "Boss" ;
          :tier 3 ;
          :grantsReward :BossKillBonus .

:BossKillBonus a :RankReward ;
               :goldBonus 0.5 ;
               :expBonus 1.0 ;
               rdfs:comment "Boss 처치 시 골드 +50%, 경험치 +100%" .
```

### 2.2 Property Chain Axiom의 마법

**정의**:
```turtle
:obtainedFromMonster owl:propertyChainAxiom (
  :inDropTable
  :droppedBy
) .
```

**의미**:
```
IF   X :inDropTable Y
AND  Y :droppedBy Z
THEN X :obtainedFromMonster Z  ← 자동 추론!
```

**적용**:
```turtle
# 입력 (명시적)
:Excalibur :inDropTable :DropTable123 .
:DropTable123 :droppedBy :Dragon .

# Reasoner 추론 결과 (자동)
:Excalibur :obtainedFromMonster :Dragon .  ← 자동 생성!
```

### 2.3 쿼리: "엑스칼리버를 드랍하는 몬스터는?"

#### SPARQL 쿼리 (간단!)

```sparql
PREFIX : <http://example.org/game#>

SELECT ?monster ?monsterName ?monsterLevel
WHERE {
  :Excalibur :obtainedFromMonster ?monster .  # 2-hop을 1-hop처럼!
  ?monster :hasName ?monsterName ;
           :hasLevel ?monsterLevel .
}
```

**Reasoner 없이 실행**:
```json
[]  // 빈 결과 (명시적 :obtainedFromMonster 관계가 없음)
```

**Reasoner 실행 후**:
```json
[
  {
    "monster": ":Dragon",
    "monsterName": "Dragon",
    "monsterLevel": 55
  }
]
```

**핵심**:
- ✅ **중간 노드(`DropTable`)가 숨겨짐** - 구현 디테일 은닉
- ✅ **쿼리가 간단함** - 2-hop 체인이 1-hop처럼 보임
- ✅ **구조 변경에 강함** - Property Chain만 수정하면 쿼리는 그대로

### 2.4 쿼리: "엑스칼리버 획득 시 받는 보상은?"

```sparql
PREFIX : <http://example.org/game#>

SELECT ?reward ?goldBonus ?expBonus
WHERE {
  :Excalibur :earnedWithReward ?reward .  # 4-hop 체인을 1-hop처럼!
  ?reward :goldBonus ?goldBonus ;
          :expBonus ?expBonus .
}
```

**Reasoner 추론**:
```
:Excalibur :inDropTable :DropTable123 .
:DropTable123 :droppedBy :Dragon .
:Dragon :hasRank :BossRank .
:BossRank :grantsReward :BossKillBonus .

→ :Excalibur :earnedWithReward :BossKillBonus .  ← 자동!
```

**결과**:
```json
[
  {
    "reward": ":BossKillBonus",
    "goldBonus": 0.5,
    "expBonus": 1.0
  }
]
```

### 2.5 쿼리: "보스 몬스터가 드랍하는 모든 아이템"

```sparql
PREFIX : <http://example.org/game#>

SELECT ?item ?itemName
WHERE {
  ?item :droppedByRank :BossRank ;  # 3-hop 체인을 1-hop처럼!
        :hasName ?itemName .
}
```

**장점**:
- ✅ 역방향 탐색도 자동
- ✅ 복잡한 체인을 간단한 관계처럼 쿼리
- ✅ Property Chain 추가로 새로운 "뷰" 생성 가능

---

## 3. 구조 변경 시나리오

### 시나리오: 드랍테이블 시스템 제거 (직접 연결로 변경)

**기존**:
```
아이템 → 드랍테이블 → 몬스터
```

**변경 후**:
```
아이템 → 몬스터 (직접 연결)
```

### 3.1 Neo4j에서의 마이그레이션

```cypher
// 1. 새 관계 생성
MATCH (item:Item)-[:IN_DROP_TABLE]->(dt:DropTable)-[:BELONGS_TO]->(monster:Monster)
CREATE (item)-[:DROPPED_BY {rate: dt.rate}]->(monster)

// 2. 기존 관계 및 노드 삭제
MATCH (item:Item)-[r:IN_DROP_TABLE]->(dt:DropTable)
DELETE r, dt

// 3. 모든 쿼리 수정 필요!
// 변경 전:
MATCH (item)-[:IN_DROP_TABLE]->(dt)-[:BELONGS_TO]->(monster)

// 변경 후:
MATCH (item)-[:DROPPED_BY]->(monster)
```

**영향받는 부분**:
- ❌ 모든 쿼리 수정
- ❌ 애플리케이션 코드 수정
- ❌ LLM 프롬프트 업데이트 (스키마 변경)

### 3.2 온톨로지에서의 마이그레이션

```turtle
# 1. Property Chain 수정만 하면 됨!
# 변경 전:
:obtainedFromMonster owl:propertyChainAxiom (
  :inDropTable
  :droppedBy
) .

# 변경 후:
:obtainedFromMonster rdf:type owl:ObjectProperty ;
                     rdfs:domain :Item ;
                     rdfs:range :Monster .
# (이제 직접 관계이므로 Property Chain 불필요)

# 2. 데이터 마이그레이션
# 변경 전:
:Excalibur :inDropTable :DropTable123 .
:DropTable123 :droppedBy :Dragon .

# 변경 후:
:Excalibur :obtainedFromMonster :Dragon .

# 3. 쿼리는 수정 불필요!
SELECT ?monster WHERE {
  :Excalibur :obtainedFromMonster ?monster .  # 그대로 작동!
}
```

**영향받는 부분**:
- ✅ 쿼리 수정 불필요
- ✅ 애플리케이션 코드 그대로
- ✅ LLM 프롬프트 그대로 (추상적 개념은 동일)

---

## 4. 추론 규칙 추가 예시

### 4.1 규칙: "보스가 드랍하는 아이템은 희귀 아이템이다"

```turtle
# 클래스 정의
:RareItem a owl:Class .

# 규칙: 보스 등급 몬스터가 드랍하는 아이템은 희귀함
:RareItem owl:equivalentClass [
  a owl:Restriction ;
  owl:onProperty :droppedByRank ;
  owl:someValuesFrom [
    a owl:Restriction ;
    owl:onProperty :tier ;
    owl:someValuesFrom [
      a rdfs:Datatype ;
      owl:onDatatype xsd:integer ;
      owl:withRestrictions ([ xsd:minInclusive 3 ])  # tier >= 3
    ]
  ]
] .

# Reasoner 추론 결과
:Excalibur rdf:type :RareItem .  ← 자동 분류!
```

**쿼리**:
```sparql
# "모든 희귀 아이템은?"
SELECT ?item WHERE {
  ?item rdf:type :RareItem .  # Excalibur 자동 포함!
}
```

### 4.2 규칙: "같은 드랍테이블에 있는 아이템은 관련 아이템이다"

```turtle
# Symmetric Property (대칭 관계)
:relatedItem a owl:SymmetricProperty .

# 추론 규칙
?item1 :inDropTable ?dt .
?item2 :inDropTable ?dt .
?item1 != ?item2 .
→ ?item1 :relatedItem ?item2 .
→ ?item2 :relatedItem ?item1 .  ← 자동 추가!
```

**활용**:
```sparql
# "엑스칼리버와 관련된 아이템은?"
SELECT ?related WHERE {
  :Excalibur :relatedItem ?related .
}
# 결과: 같은 드랍테이블에 있는 모든 아이템
```

---

## 5. 복잡한 실전 예시

### 시나리오: "레벨 50 플레이어가 얻을 수 있는 보스 드랍 아이템"

**조건**:
1. 아이템 레벨 ≤ 50
2. 보스 몬스터가 드랍 (tier ≥ 3)
3. 몬스터 레벨 ≤ 55 (플레이어가 잡을 수 있음)

#### Neo4j Cypher

```cypher
MATCH (item:Item)
      -[:IN_DROP_TABLE]->(dt:DropTable)
      -[:BELONGS_TO]->(monster:Monster)
      -[:HAS_RANK]->(rank:MonsterRank)
WHERE item.level <= 50
  AND rank.tier >= 3
  AND monster.level <= 55
RETURN
  item.name,
  monster.name,
  rank.name
```

**문제**:
- 경로 구조를 정확히 알아야 함
- 조건이 여러 노드에 분산

#### SPARQL (온톨로지)

```sparql
PREFIX : <http://example.org/game#>

SELECT ?item ?itemName ?monster ?monsterName
WHERE {
  # 추상적 관계 사용
  ?item :obtainedFromMonster ?monster ;
        :droppedByRank ?rank ;
        :hasLevel ?itemLevel ;
        :hasName ?itemName .

  ?monster :hasLevel ?monsterLevel ;
           :hasName ?monsterName .

  ?rank :tier ?rankTier .

  # 조건
  FILTER (?itemLevel <= 50 && ?rankTier >= 3 && ?monsterLevel <= 55)
}
```

**장점**:
- ✅ 복잡한 체인이 간단한 속성으로 표현됨
- ✅ 조건 로직만 집중

**추가 추론 활용**:
```turtle
# 클래스로 미리 정의
:PlayerLevel50Obtainable owl:equivalentClass [
  a owl:Class ;
  owl:intersectionOf (
    :RareItem
    [ a owl:Restriction ;
      owl:onProperty :hasLevel ;
      owl:someValuesFrom [ ... <= 50 ]
    ]
    [ a owl:Restriction ;
      owl:onProperty :obtainedFromMonster ;
      owl:someValuesFrom [ ... level <= 55 ]
    ]
  )
] .

# 쿼리
SELECT ?item WHERE {
  ?item rdf:type :PlayerLevel50Obtainable .  # 자동 분류됨!
}
```

---

## 6. LLM 통합 비교

### 6.1 Neo4j + LLM (복잡한 체인)

```python
# LLM 프롬프트 (복잡함)
prompt = """
스키마:
- Item -[:IN_DROP_TABLE]-> DropTable -[:BELONGS_TO]-> Monster -[:HAS_RANK]-> MonsterRank
- MonsterRank -[:GRANTS_REWARD]-> RankReward

질문: 엑스칼리버를 드랍하는 몬스터는?

Cypher 쿼리를 생성하세요.
"""

# LLM 생성 쿼리 (실수 가능)
query = """
MATCH (item:Item {name: "Excalibur"})
      -[:IN_DROP_TABLE]->(dt)
      -[:BELONGS_TO]->(monster)
RETURN monster.name
"""

# 문제: 경로를 정확히 알아야 함
```

### 6.2 온톨로지 + LLM (간단함)

```python
# LLM 프롬프트 (간단함)
prompt = """
스키마:
- Item :obtainedFromMonster Monster
- Item :droppedByRank MonsterRank
- Item :earnedWithReward RankReward

질문: 엑스칼리버를 드랍하는 몬스터는?

SPARQL 쿼리를 생성하세요.
"""

# LLM 생성 쿼리 (간단하고 정확)
query = """
SELECT ?monster WHERE {
  :Excalibur :obtainedFromMonster ?monster .
}
"""

# 장점: 추상화된 관계만 알면 됨
```

---

## 7. 요약 비교표

### 복잡한 체인 처리

| 측면 | Neo4j | 온톨로지 |
|------|-------|---------|
| **체인 표현** | 명시적 경로 필요 | Property Chain으로 간소화 |
| **쿼리 복잡도** | 높음 (hop 수만큼) | 낮음 (추상화됨) |
| **중간 노드** | 노출됨 | 숨길 수 있음 |
| **구조 변경** | 모든 쿼리 수정 | Property Chain만 수정 |
| **LLM 통합** | 상세한 스키마 필요 | 추상적 개념만 필요 |
| **추론** | 수동 (쿼리에 로직) | 자동 (Reasoner) |

### 성능

| 작업 | Neo4j | 온톨로지 |
|------|-------|---------|
| 단순 체인 탐색 | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ |
| Property Chain 추론 | N/A | ⭐⭐⭐⭐ (Reasoner 필요) |
| 대용량 체인 | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ |
| 구조 변경 대응 | ⭐⭐ | ⭐⭐⭐⭐⭐ |

---

## 8. 당신의 사용 사례 권장사항

### 현재 데이터 구조
```
아이템 → 드랍테이블 → 몬스터 → 몬스터등급 → 등급보상
```

### 권장 접근

#### 옵션 1: 하이브리드 (추천!)

```python
# 온톨로지: 스키마 정의
"""
:obtainedFromMonster owl:propertyChainAxiom (
  :inDropTable :droppedBy
) .
"""

# Neo4j: 대용량 데이터 저장
# + Property Chain 기반 뷰 추가
"""
CREATE (item)-[:OBTAINED_FROM_MONSTER]->(monster)  // 미리 계산된 경로
"""

# LLM: 온톨로지 스키마 참조, Neo4j 쿼리
```

#### 옵션 2: 온톨로지 우선

```turtle
# Property Chain으로 복잡도 숨기기
:obtainedFromMonster owl:propertyChainAxiom (...) .
:droppedByRank owl:propertyChainAxiom (...) .
:earnedWithReward owl:propertyChainAxiom (...) .

# LLM이 간단한 관계만 알면 됨
```

---

## 다음 단계

실제로 Protégé에서 Property Chain Axiom을 설정하고 Reasoner로 추론 결과를 확인해볼까요?
