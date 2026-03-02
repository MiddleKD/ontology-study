# Phase 1.1: 온톨로지 vs 그래프 DB 이해

## 1. 온톨로지란 무엇인가?

**간단한 정의**: 온톨로지는 **"어떤 도메인에 존재하는 개념들과 그 관계를 형식적으로 정의한 것"**입니다.

### 게임 예시로 이해하기

당신이 Neo4j로 만든 것:
```
(Excalibur:Item)-[:DROPPED_BY]->(Dragon:Monster)
(Excalibur)-[:SOLD_AT]->(WeaponShop:Shop)
```

이건 **"데이터"**입니다. "엑스칼리버라는 특정 아이템이 드래곤이 드랍한다"는 **사실**이죠.

온톨로지는 이보다 **한 단계 위의 개념**을 정의합니다:
```
"아이템이란 무엇인가?"
"무기와 방어구의 차이는 무엇인가?"
"드랍한다는 것의 의미는 무엇인가?"
"모든 무기는 장비다" ← 이런 규칙
```

---

## 2. Neo4j vs 온톨로지 - 구체적 비교

### 시나리오: 게임 아이템 "엑스칼리버"

#### Neo4j에서 표현하면:
```cypher
CREATE (e:Item:Weapon {
  name: "Excalibur",
  level: 50,
  type: "Sword",
  attack: 150
})

CREATE (d:Monster {name: "Dragon", level: 55})
CREATE (e)-[:DROPPED_BY {rate: 0.01}]->(d)
```

**특징**:
- 엑스칼리버가 아이템이고 무기라는 걸 레이블로 표현
- `type: "Sword"`는 단순 문자열 속성
- "무기"와 "검"의 관계는 코드나 쿼리에서 처리해야 함

#### 온톨로지에서 표현하면:
```turtle
# 클래스 정의 (개념 정의)
:Weapon rdfs:subClassOf :Equipment .
:Equipment rdfs:subClassOf :Item .
:Sword rdfs:subClassOf :Weapon .

# 속성 정의
:droppedBy rdf:type owl:ObjectProperty ;
           rdfs:domain :Item ;
           rdfs:range :Monster .

# 제약 조건
:Weapon owl:disjointWith :Consumable .  # 무기는 소비 아이템이 아니다

# 인스턴스 (실제 데이터)
:Excalibur rdf:type :Sword ;
           :hasLevel 50 ;
           :hasAttack 150 ;
           :droppedBy :Dragon .

:Dragon rdf:type :Monster ;
        :hasLevel 55 .
```

**특징**:
- "검은 무기다", "무기는 장비다", "장비는 아이템이다"가 **명시적으로 정의됨**
- Reasoner가 자동으로 추론: "엑스칼리버는 검이다" → "엑스칼리버는 무기다" → "엑스칼리버는 장비다" → "엑스칼리버는 아이템이다"
- "무기와 소비 아이템은 동시에 될 수 없다" 같은 제약을 표현 가능

---

## 3. 왜 온톨로지가 필요한가?

### 문제 상황: Neo4j에서 겪을 수 있는 어려움

**질문**: "모든 장비 아이템을 찾아줘"

```cypher
// Neo4j에서는 이렇게 해야 함
MATCH (i:Item)
WHERE i:Weapon OR i:Armor OR i:Accessory  // 수동으로 모든 하위 타입 나열
RETURN i
```

만약 나중에 "방패(Shield)"라는 새 장비 타입을 추가하면? → **쿼리를 수정**해야 함!

**온톨로지에서는**:
```sparql
SELECT ?item
WHERE {
  ?item rdf:type :Equipment .  # Equipment의 모든 하위 클래스 자동 포함
}
```

새로운 타입(`Shield`)을 추가하고 `Shield rdfs:subClassOf :Equipment`만 정의하면 → **쿼리 수정 불필요**!

---

### 또 다른 예: 복잡한 추론

**시나리오**: "레벨 제한 검증"

Neo4j:
```cypher
// 플레이어가 아이템을 장착할 수 있는지 수동 검증
MATCH (p:Player {id: 123}), (i:Item {name: "Excalibur"})
WHERE p.level >= i.requiredLevel
RETURN "Can equip" as result
```

온톨로지:
```turtle
# 규칙 정의
:EquippableItem owl:equivalentClass [
  rdf:type owl:Class ;
  owl:intersectionOf (
    :Item
    [ rdf:type owl:Restriction ;
      owl:onProperty :requiredLevel ;
      owl:someValuesFrom [ rdf:type rdfs:Datatype ;
                          owl:onDatatype xsd:integer ;
                          owl:withRestrictions ([xsd:maxInclusive 50])  # 플레이어 레벨
                        ]
    ]
  )
] .

# Reasoner가 자동으로 판단
:Excalibur rdf:type :EquippableItem .  # 자동 추론됨!
```

---

## 4. 온톨로지의 핵심 구성 요소

### 4.1 Class (개념)

**Neo4j의 레이블**과 유사하지만, **계층 구조**가 명시적입니다.

```
Item (최상위)
├── Equipment
│   ├── Weapon
│   │   ├── Sword
│   │   ├── Bow
│   │   └── Staff
│   ├── Armor
│   └── Accessory
└── Consumable
    ├── Potion
    └── Food
```

온톨로지에서:
```turtle
:Equipment rdfs:subClassOf :Item .
:Weapon rdfs:subClassOf :Equipment .
:Sword rdfs:subClassOf :Weapon .
```

### 4.2 Property (관계/속성)

**두 가지 종류**:

1. **Object Property** (객체 간 관계) - Neo4j의 관계와 유사
   ```turtle
   :droppedBy rdf:type owl:ObjectProperty ;
              rdfs:domain :Item ;      # 주어는 Item
              rdfs:range :Monster .    # 목적어는 Monster
   ```

2. **Data Property** (속성 값) - Neo4j의 노드 속성과 유사
   ```turtle
   :hasLevel rdf:type owl:DatatypeProperty ;
             rdfs:domain :Item ;
             rdfs:range xsd:integer .
   ```

### 4.3 Instance (개체)

**Neo4j의 노드**와 동일한 개념입니다.

```turtle
:Excalibur rdf:type :Sword .
:Dragon rdf:type :Monster .
```

### 4.4 Axiom (공리/규칙)

**Neo4j에는 없는 개념** - 온톨로지의 핵심 차별점!

```turtle
# 1. 제약 조건
:Weapon owl:disjointWith :Consumable .  # 무기는 소비템이 될 수 없음

# 2. 동치 관계
:Boss owl:equivalentClass [
  rdf:type owl:Restriction ;
  owl:onProperty :hasLevel ;
  owl:someValuesFrom [xsd:minInclusive 50]
] .  # 레벨 50 이상인 몬스터는 보스다

# 3. 속성 특성
:droppedBy rdf:type owl:TransitiveProperty .  # 전이적 관계
```

---

## 5. Neo4j 경험을 온톨로지로 매핑하기

### 당신의 Neo4j 모델 (추정)

```cypher
// 노드
(Item {name, level, type, ...})
(Monster {name, level, hp, ...})
(Shop {name, location, ...})

// 관계
(Item)-[:DROPPED_BY {rate}]->(Monster)
(Item)-[:SOLD_AT {price}]->(Shop)
(Item)-[:CRAFTED_FROM]->(Item)
```

### 온톨로지로 변환

| Neo4j | 온톨로지 | 설명 |
|-------|---------|------|
| `노드 레이블 (Item, Monster)` | `Class (:Item, :Monster)` | 개념 정의 |
| `특정 노드 (Excalibur)` | `Instance (:Excalibur)` | 실제 개체 |
| `관계 (DROPPED_BY)` | `Object Property (:droppedBy)` | 객체 간 관계 |
| `노드 속성 (name, level)` | `Data Property (:hasName, :hasLevel)` | 값 속성 |
| `레이블 계층 (Item > Weapon)` | `rdfs:subClassOf` | 명시적 계층 |
| `비즈니스 로직 (쿼리에 하드코딩)` | `Axiom (owl:Restriction 등)` | 선언적 규칙 |

---

## 6. 의미론(Semantics)과 추론(Reasoning)

### 의미론이란?

**Neo4j**: "DROPPED_BY"는 단순히 레이블일 뿐, 그 의미는 개발자만 알고 있음.

**온톨로지**: "droppedBy"의 의미를 형식적으로 정의:
```turtle
:droppedBy rdfs:domain :Item ;      # 드랍되는 것은 아이템이다
           rdfs:range :Monster ;     # 드랍하는 주체는 몬스터다
           rdfs:comment "몬스터를 처치하면 아이템을 획득한다"@ko .
```

### 추론이란?

**입력 (개발자가 정의한 것)**:
```turtle
:Sword rdfs:subClassOf :Weapon .
:Weapon rdfs:subClassOf :Equipment .
:Excalibur rdf:type :Sword .
```

**추론 결과 (Reasoner가 자동으로 도출)**:
```turtle
:Excalibur rdf:type :Weapon .      # 추론됨!
:Excalibur rdf:type :Equipment .   # 추론됨!
:Excalibur rdf:type :Item .        # 추론됨!
```

### 실용적인 예: 복잡한 쿼리

**질문**: "레벨 10 이하 몬스터가 드랍하는 장비 아이템은?"

**Neo4j**:
```cypher
MATCH (i:Item)-[:DROPPED_BY]->(m:Monster)
WHERE m.level <= 10
  AND (i:Weapon OR i:Armor OR i:Accessory)  // 수동 나열
RETURN i
```

**온톨로지 + SPARQL**:
```sparql
SELECT ?item
WHERE {
  ?item :droppedBy ?monster .
  ?monster :hasLevel ?level .
  ?item rdf:type :Equipment .  # 하위 클래스 자동 포함
  FILTER (?level <= 10)
}
```

---

## 7. 실습: 간단한 매핑 연습

당신의 게임 데이터 중 일부를 가져와서 함께 매핑해볼까요?

**예시 데이터** (XML에서 추출했다고 가정):
```xml
<item id="001" name="Excalibur" type="sword" level="50" attack="150">
  <drop_source monster="Dragon" rate="0.01"/>
  <shop_source shop="WeaponShop" price="10000"/>
</item>

<monster id="101" name="Dragon" level="55" hp="5000"/>
```

이걸 온톨로지로 표현하면:

```turtle
# 클래스 정의
:Sword rdfs:subClassOf :Weapon .
:Weapon rdfs:subClassOf :Equipment .
:Equipment rdfs:subClassOf :Item .

# 속성 정의
:droppedBy rdf:type owl:ObjectProperty ;
           rdfs:domain :Item ;
           rdfs:range :Monster .

:soldAt rdf:type owl:ObjectProperty ;
        rdfs:domain :Item ;
        rdfs:range :Shop .

:hasLevel rdf:type owl:DatatypeProperty ;
          rdfs:range xsd:integer .

:hasAttack rdf:type owl:DatatypeProperty ;
           rdfs:domain :Weapon ;
           rdfs:range xsd:integer .

# 인스턴스
:Excalibur rdf:type :Sword ;
           :hasName "Excalibur" ;
           :hasLevel 50 ;
           :hasAttack 150 ;
           :droppedBy :Dragon ;
           :soldAt :WeaponShop .

:Dragon rdf:type :Monster ;
        :hasName "Dragon" ;
        :hasLevel 55 ;
        :hasHP 5000 .

:WeaponShop rdf:type :Shop ;
            :hasName "Weapon Shop" .
```

---

## 요약

### 핵심 개념 정리

1. **온톨로지 = 개념 정의 + 관계 정의 + 규칙**
2. **Neo4j = 데이터 저장 및 그래프 쿼리에 최적화**
3. **온톨로지의 강점 = 자동 추론 + 의미 명시 + 표준화**
4. **두 시스템은 상호보완적**: 온톨로지로 스키마 정의, Neo4j로 대용량 쿼리

### 체크리스트

- [ ] 온톨로지가 "개념의 형식적 정의"라는 것 이해
- [ ] Neo4j와의 차이점 (추론, 의미론) 이해
- [ ] Class, Property, Instance, Axiom 개념 이해
- [ ] Neo4j 모델을 온톨로지로 매핑하는 방법 이해

---

## 다음 단계

**Phase 1.2: RDF & RDFS 기초**로 넘어가기
