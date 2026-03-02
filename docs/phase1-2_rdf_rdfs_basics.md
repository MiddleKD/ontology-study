# Phase 1.2: RDF & RDFS 기초

## 1. RDF란 무엇인가?

**RDF (Resource Description Framework)** = 웹에서 정보를 표현하기 위한 **데이터 모델**

### 핵심 아이디어: Triple (삼원조)

모든 정보를 **"주어-술어-목적어"** 형태로 표현합니다.

```
주어(Subject) - 술어(Predicate) - 목적어(Object)
```

### Neo4j와 비교

**Neo4j Cypher**:
```cypher
(Excalibur:Sword)-[:DROPPED_BY]->(Dragon:Monster)
```

**RDF Triple**:
```
:Excalibur  :droppedBy  :Dragon
   ↑            ↑          ↑
 주어        술어       목적어
```

**핵심 차이**:
- Neo4j: 노드(개체) + 관계(엣지) → 그래프 구조
- RDF: Triple들의 집합 → 트리플이 모여서 그래프 구조

---

## 2. Triple 구조 깊이 파기

### 2.1 Triple의 구성 요소

| 요소 | 설명 | Neo4j 대응 | 예시 |
|------|------|-----------|------|
| **Subject** | 주어 (누가/무엇이) | 노드 | `:Excalibur` |
| **Predicate** | 술어 (어떤 관계/속성) | 관계 또는 속성 키 | `:droppedBy` |
| **Object** | 목적어 (무엇을/값) | 노드 또는 속성 값 | `:Dragon` 또는 `"Excalibur"` |

### 2.2 Object의 두 가지 타입

#### 타입 1: 다른 리소스 (URI)
```turtle
:Excalibur :droppedBy :Dragon .
```
→ Neo4j: `(Excalibur)-[:DROPPED_BY]->(Dragon)`

#### 타입 2: 리터럴 값 (문자열, 숫자 등)
```turtle
:Excalibur :hasName "Excalibur" .
:Excalibur :hasLevel 50 .
:Excalibur :hasAttack 150 .
```
→ Neo4j: `(Excalibur {name: "Excalibur", level: 50, attack: 150})`

---

## 3. Turtle 문법 기초

**Turtle** = "Terse RDF Triple Language" (간결한 RDF 트리플 언어)

### 3.1 기본 문법

```turtle
# 주석은 #으로 시작

# Prefix 선언 (네임스페이스)
@prefix : <http://example.org/game#> .
@prefix rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .

# Triple 작성
:Excalibur :droppedBy :Dragon .
```

**구조**:
```
주어  술어  목적어 .
  ↑    ↑     ↑   ↑
        마침표 필수!
```

### 3.2 같은 주어를 반복할 때: 세미콜론 사용

**일반 방식**:
```turtle
:Excalibur :hasName "Excalibur" .
:Excalibur :hasLevel 50 .
:Excalibur :hasAttack 150 .
```

**세미콜론으로 간결하게**:
```turtle
:Excalibur :hasName "Excalibur" ;
           :hasLevel 50 ;
           :hasAttack 150 .
```

**Neo4j 비교**:
```cypher
CREATE (e:Sword {
  name: "Excalibur",
  level: 50,
  attack: 150
})
```

### 3.3 같은 술어를 반복할 때: 콤마 사용

**일반 방식**:
```turtle
:Dragon :drops :Excalibur .
:Dragon :drops :DragonScale .
:Dragon :drops :DragonHeart .
```

**콤마로 간결하게**:
```turtle
:Dragon :drops :Excalibur ,
               :DragonScale ,
               :DragonHeart .
```

**Neo4j 비교**:
```cypher
CREATE (d:Monster {name: "Dragon"})
CREATE (e:Item {name: "Excalibur"})
CREATE (s:Item {name: "DragonScale"})
CREATE (h:Item {name: "DragonHeart"})
CREATE (d)-[:DROPS]->(e)
CREATE (d)-[:DROPS]->(s)
CREATE (d)-[:DROPS]->(h)
```

---

## 4. 데이터 타입과 리터럴

### 4.1 문자열

```turtle
# 기본 문자열
:Excalibur :hasName "Excalibur" .

# 다국어 태그
:Excalibur :hasName "엑스칼리버"@ko .
:Excalibur :hasName "Excalibur"@en .
:Excalibur :hasName "エクスカリバー"@ja .
```

### 4.2 숫자

```turtle
# 정수
:Excalibur :hasLevel 50 .
:Excalibur :hasAttack "150"^^xsd:integer .  # 명시적 타입

# 실수
:Dragon :dropRate 0.01 .
:Dragon :dropRate "0.01"^^xsd:double .
```

### 4.3 불리언

```turtle
:Excalibur :isTradeable true .
:Excalibur :isTradeable "true"^^xsd:boolean .
```

**Neo4j 비교**:
```cypher
CREATE (e:Item {
  name: "Excalibur",
  level: 50,           // 숫자
  attack: 150,
  isTradeable: true    // 불리언
})
```

---

## 5. URI와 네임스페이스

### 5.1 왜 URI를 사용하나?

**문제**: "Dragon"이라는 이름이 여러 게임에 존재할 수 있음
- 게임A의 Dragon
- 게임B의 Dragon
- 영화의 Dragon

**해결**: URI로 고유하게 식별
```turtle
<http://example.org/game/monster/Dragon>
<http://another-game.com/monsters/Dragon>
<http://movies.com/characters/Dragon>
```

### 5.2 Prefix로 간결하게

**전체 URI** (길고 불편):
```turtle
<http://example.org/game#Excalibur> <http://example.org/game#droppedBy> <http://example.org/game#Dragon> .
```

**Prefix 사용** (간결):
```turtle
@prefix game: <http://example.org/game#> .

game:Excalibur game:droppedBy game:Dragon .
```

**더 간결하게** (기본 prefix):
```turtle
@prefix : <http://example.org/game#> .

:Excalibur :droppedBy :Dragon .
```

---

## 6. 실습: 게임 데이터를 Turtle로 표현하기

### 6.1 시나리오

```
아이템: Excalibur (엑스칼리버)
- 타입: 검 (Sword)
- 레벨: 50
- 공격력: 150
- 드랍처: Dragon (1% 확률)
- 판매처: WeaponShop (10,000 골드)
```

### 6.2 Neo4j Cypher로 표현

```cypher
CREATE (e:Item:Weapon:Sword {
  name: "Excalibur",
  level: 50,
  attack: 150
})

CREATE (d:Monster {name: "Dragon", level: 55})
CREATE (s:Shop {name: "Weapon Shop"})

CREATE (e)-[:DROPPED_BY {rate: 0.01}]->(d)
CREATE (e)-[:SOLD_AT {price: 10000}]->(s)
```

### 6.3 RDF/Turtle로 표현

```turtle
@prefix : <http://example.org/game#> .
@prefix rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .

# 아이템 정의
:Excalibur rdf:type :Sword ;
           :hasName "Excalibur"@en ;
           :hasName "엑스칼리버"@ko ;
           :hasLevel 50 ;
           :hasAttack 150 ;
           :droppedBy :Dragon ;
           :soldAt :WeaponShop .

# 드랍 관계에 확률 추가 (Reification 사용 - 나중에 설명)
:DropEvent1 rdf:type :DropEvent ;
            :item :Excalibur ;
            :monster :Dragon ;
            :dropRate 0.01 .

# 판매 정보
:SaleInfo1 rdf:type :SaleInfo ;
           :item :Excalibur ;
           :shop :WeaponShop ;
           :price 10000 .

# 몬스터 정의
:Dragon rdf:type :Monster ;
        :hasName "Dragon"@en ;
        :hasName "드래곤"@ko ;
        :hasLevel 55 .

# 상점 정의
:WeaponShop rdf:type :Shop ;
            :hasName "Weapon Shop"@en .
```

---

## 7. RDFS - RDF를 위한 기본 어휘

**RDFS (RDF Schema)** = RDF 데이터를 설명하기 위한 **기본 어휘 집합**

### 7.1 주요 RDFS 용어

#### `rdf:type` - 타입 지정

```turtle
:Excalibur rdf:type :Sword .
```

**의미**: "엑스칼리버는 검이다"

**Neo4j 대응**: 노드 레이블
```cypher
CREATE (e:Sword)
```

**축약형** (Turtle에서만):
```turtle
:Excalibur a :Sword .  # 'a'는 rdf:type의 축약
```

#### `rdfs:subClassOf` - 클래스 계층

```turtle
:Sword rdfs:subClassOf :Weapon .
:Weapon rdfs:subClassOf :Equipment .
:Equipment rdfs:subClassOf :Item .
```

**의미**: "검은 무기의 하위 타입이다"

**Neo4j에는 직접 대응 개념 없음** (쿼리에서 수동 처리)

#### `rdfs:domain` - 속성의 주어 제약

```turtle
:hasAttack rdfs:domain :Weapon .
```

**의미**: "hasAttack 속성은 무기에만 사용된다"

**효과**:
```turtle
:Excalibur :hasAttack 150 .
# → Reasoner가 자동 추론: :Excalibur rdf:type :Weapon
```

#### `rdfs:range` - 속성의 목적어 제약

```turtle
:hasAttack rdfs:range xsd:integer .
:droppedBy rdfs:range :Monster .
```

**의미**:
- "hasAttack의 값은 정수다"
- "droppedBy의 목적어는 Monster다"

#### `rdfs:label` - 사람이 읽을 수 있는 이름

```turtle
:Excalibur rdfs:label "Excalibur"@en ;
           rdfs:label "엑스칼리버"@ko .
```

#### `rdfs:comment` - 설명

```turtle
:Excalibur rdfs:comment "전설의 검으로, 드래곤을 처치하면 드랍된다."@ko .
```

---

## 8. 실습: 클래스 계층 정의

### 8.1 게임 아이템 온톨로지 스키마

```turtle
@prefix : <http://example.org/game#> .
@prefix rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .

# === 클래스 계층 ===

# 최상위 클래스
:Item a rdfs:Class ;
      rdfs:label "아이템"@ko ;
      rdfs:label "Item"@en ;
      rdfs:comment "게임 내 모든 아이템의 상위 클래스"@ko .

# 장비
:Equipment rdfs:subClassOf :Item ;
           rdfs:label "장비"@ko ;
           rdfs:label "Equipment"@en .

# 무기
:Weapon rdfs:subClassOf :Equipment ;
        rdfs:label "무기"@ko ;
        rdfs:label "Weapon"@en .

# 검
:Sword rdfs:subClassOf :Weapon ;
       rdfs:label "검"@ko ;
       rdfs:label "Sword"@en .

# 활
:Bow rdfs:subClassOf :Weapon ;
     rdfs:label "활"@ko ;
     rdfs:label "Bow"@en .

# 방어구
:Armor rdfs:subClassOf :Equipment ;
       rdfs:label "방어구"@ko ;
       rdfs:label "Armor"@en .

# 소비 아이템
:Consumable rdfs:subClassOf :Item ;
            rdfs:label "소비 아이템"@ko ;
            rdfs:label "Consumable"@en .

# 포션
:Potion rdfs:subClassOf :Consumable ;
        rdfs:label "포션"@ko ;
        rdfs:label "Potion"@en .

# === 다른 엔티티 ===

:Monster a rdfs:Class ;
         rdfs:label "몬스터"@ko ;
         rdfs:label "Monster"@en .

:Shop a rdfs:Class ;
      rdfs:label "상점"@ko ;
      rdfs:label "Shop"@en .

# === 속성 정의 ===

# Object Properties (객체 간 관계)
:droppedBy a rdf:Property ;
           rdfs:label "드랍처"@ko ;
           rdfs:label "dropped by"@en ;
           rdfs:domain :Item ;
           rdfs:range :Monster .

:soldAt a rdf:Property ;
        rdfs:label "판매처"@ko ;
        rdfs:label "sold at"@en ;
        rdfs:domain :Item ;
        rdfs:range :Shop .

# Data Properties (값 속성)
:hasName a rdf:Property ;
         rdfs:label "이름"@ko ;
         rdfs:label "name"@en ;
         rdfs:range xsd:string .

:hasLevel a rdf:Property ;
          rdfs:label "레벨"@ko ;
          rdfs:label "level"@en ;
          rdfs:range xsd:integer .

:hasAttack a rdf:Property ;
           rdfs:label "공격력"@ko ;
           rdfs:label "attack"@en ;
           rdfs:domain :Weapon ;
           rdfs:range xsd:integer .

:hasDefense a rdf:Property ;
            rdfs:label "방어력"@ko ;
            rdfs:label "defense"@en ;
            rdfs:domain :Armor ;
            rdfs:range xsd:integer .
```

### 8.2 인스턴스 데이터

```turtle
# === 아이템 인스턴스 ===

:Excalibur a :Sword ;
           :hasName "Excalibur"@en ;
           :hasName "엑스칼리버"@ko ;
           :hasLevel 50 ;
           :hasAttack 150 ;
           :droppedBy :Dragon ;
           :soldAt :WeaponShop .

:DragonBow a :Bow ;
           :hasName "Dragon Bow"@en ;
           :hasName "드래곤의 활"@ko ;
           :hasLevel 45 ;
           :hasAttack 120 ;
           :droppedBy :Dragon .

:HealthPotion a :Potion ;
              :hasName "Health Potion"@en ;
              :hasName "체력 물약"@ko ;
              :soldAt :GeneralStore .

# === 몬스터 인스턴스 ===

:Dragon a :Monster ;
        :hasName "Dragon"@en ;
        :hasName "드래곤"@ko ;
        :hasLevel 55 ;
        :hasHP 5000 .

:Slime a :Monster ;
       :hasName "Slime"@en ;
       :hasName "슬라임"@ko ;
       :hasLevel 5 ;
       :hasHP 50 .

# === 상점 인스턴스 ===

:WeaponShop a :Shop ;
            :hasName "Weapon Shop"@en ;
            :hasName "무기 상점"@ko .

:GeneralStore a :Shop ;
              :hasName "General Store"@en ;
              :hasName "잡화점"@ko .
```

---

## 9. Cypher vs Turtle - 실전 비교

### 시나리오: "모든 무기 조회"

**Neo4j Cypher**:
```cypher
MATCH (w)
WHERE w:Weapon OR w:Sword OR w:Bow  // 하위 타입 수동 나열
RETURN w
```

**SPARQL (RDF 쿼리)**:
```sparql
SELECT ?weapon
WHERE {
  ?weapon rdf:type :Weapon .  # 하위 클래스 자동 포함!
}
```

**결과**: Excalibur (Sword), DragonBow (Bow) 모두 반환 (Reasoner 사용 시)

---

## 10. 다양한 RDF 직렬화 포맷

RDF는 **추상 모델**이고, 여러 방식으로 파일에 저장할 수 있습니다.

### 10.1 Turtle (우리가 지금 배운 것)

```turtle
:Excalibur a :Sword ;
           :hasName "Excalibur" ;
           :hasLevel 50 .
```

**특징**: 사람이 읽기 쉬움

### 10.2 N-Triples (가장 단순)

```ntriples
<http://example.org/game#Excalibur> <http://www.w3.org/1999/02/22-rdf-syntax-ns#type> <http://example.org/game#Sword> .
<http://example.org/game#Excalibur> <http://example.org/game#hasName> "Excalibur" .
<http://example.org/game#Excalibur> <http://example.org/game#hasLevel> "50"^^<http://www.w3.org/2001/XMLSchema#integer> .
```

**특징**: 한 줄에 하나의 triple, 파싱 간단

### 10.3 RDF/XML (전통적, 장황함)

```xml
<?xml version="1.0"?>
<rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#"
         xmlns="http://example.org/game#">
  <Sword rdf:about="http://example.org/game#Excalibur">
    <hasName>Excalibur</hasName>
    <hasLevel rdf:datatype="http://www.w3.org/2001/XMLSchema#integer">50</hasLevel>
  </Sword>
</rdf:RDF>
```

### 10.4 JSON-LD (웹 개발자 친화적)

```json
{
  "@context": {
    "@vocab": "http://example.org/game#",
    "rdf": "http://www.w3.org/1999/02/22-rdf-syntax-ns#"
  },
  "@id": "Excalibur",
  "@type": "Sword",
  "hasName": "Excalibur",
  "hasLevel": 50
}
```

**추천**: Turtle (가독성) 또는 JSON-LD (웹 통합)

---

## 11. Triple의 그래프 표현

### 11.1 시각화

RDF Triple들이 모이면 그래프 구조가 됩니다:

```turtle
:Excalibur a :Sword ;
           :hasName "Excalibur" ;
           :droppedBy :Dragon .

:Dragon a :Monster ;
        :hasName "Dragon" .
```

**그래프로 표현**:
```
┌──────────┐  rdf:type   ┌────────┐
│Excalibur │────────────▶│ Sword  │
└──────────┘             └────────┘
     │
     │ hasName
     ▼
  "Excalibur"
     │
     │ droppedBy
     ▼
┌──────────┐  rdf:type   ┌─────────┐
│ Dragon   │────────────▶│ Monster │
└──────────┘             └─────────┘
     │
     │ hasName
     ▼
  "Dragon"
```

### 11.2 Neo4j와의 차이

**Neo4j**: 관계가 방향성 엣지
```
(Excalibur:Sword)-[:DROPPED_BY]->(Dragon:Monster)
```

**RDF**: 모든 것이 노드 (타입도 노드)
```
Excalibur → rdf:type → Sword (Sword도 노드!)
Excalibur → droppedBy → Dragon
```

---

## 요약 및 체크리스트

### 핵심 개념

- ✅ **RDF = Triple의 집합** (주어-술어-목적어)
- ✅ **Turtle 문법**: 세미콜론(;), 콤마(,), Prefix
- ✅ **URI로 고유 식별**, Prefix로 간결하게
- ✅ **RDFS 어휘**: `rdf:type`, `rdfs:subClassOf`, `rdfs:domain`, `rdfs:range`
- ✅ **Neo4j와 비교**: 노드→주어, 관계→술어, 속성→Data Property

### Neo4j vs RDF 매핑

| Neo4j | RDF/Turtle |
|-------|-----------|
| `CREATE (e:Sword)` | `:Excalibur a :Sword .` |
| `(e {name: "Excalibur"})` | `:Excalibur :hasName "Excalibur" .` |
| `(e)-[:DROPPED_BY]->(d)` | `:Excalibur :droppedBy :Dragon .` |
| 레이블 계층 (없음) | `:Sword rdfs:subClassOf :Weapon .` |

### 실습 체크리스트

- [ ] Turtle 파일 작성해보기
- [ ] 게임 아이템 3개를 Turtle로 표현
- [ ] 클래스 계층 정의 (Item > Equipment > Weapon > Sword)
- [ ] 속성 정의 (domain, range 포함)
- [ ] 다국어 레이블 추가 (한국어, 영어)

---

## 다음 단계

Phase 2로 넘어가서 Protégé로 실제 온톨로지를 만들어봅시다!
