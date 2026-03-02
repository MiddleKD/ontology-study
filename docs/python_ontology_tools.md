# Python으로 온톨로지 다루기

## Python 온톨로지 라이브러리 비교

### 1. Owlready2 ⭐ (추천!)

**가장 Pythonic하고 사용하기 쉬운 라이브러리**

#### 장점
- ✅ **Python 클래스처럼 온톨로지 정의** - 매우 직관적
- ✅ **Reasoner 내장** (Pellet, HermiT 지원)
- ✅ **SPARQL 쿼리 지원**
- ✅ **Protégé와 100% 호환** - 같은 OWL 파일 사용
- ✅ **초보자 친화적** - 배우기 쉬움

#### 설치
```bash
pip install owlready2
```

#### 기본 예시
```python
from owlready2 import *

# 온톨로지 생성
onto = get_ontology("http://example.org/game.owl")

with onto:
    # 클래스 정의 (Python 클래스처럼!)
    class Item(Thing):
        pass

    class Weapon(Item):
        pass

    class Monster(Thing):
        pass

    # 속성 정의
    class droppedBy(ObjectProperty):
        domain = [Item]
        range = [Monster]

    class hasLevel(DataProperty, FunctionalProperty):
        domain = [Item]
        range = [int]

    # 인스턴스 생성
    excalibur = Weapon("Excalibur")
    excalibur.hasLevel = [50]

    dragon = Monster("Dragon")
    dragon.hasLevel = [55]

    excalibur.droppedBy = [dragon]

# 저장
onto.save(file="game.owl", format="rdfxml")

# Reasoner 실행
sync_reasoner_pellet(infer_property_values=True, infer_data_property_values=True)

# 추론 결과 확인
print(f"Excalibur types: {excalibur.is_a}")  # [Weapon, Item]
```

---

### 2. RDFLib

**저수준 RDF 처리 라이브러리**

#### 장점
- ✅ 순수 Python (외부 의존성 적음)
- ✅ 다양한 RDF 포맷 지원 (Turtle, JSON-LD, RDF/XML 등)
- ✅ SPARQL 쿼리 지원
- ✅ 유연한 Triple 조작

#### 단점
- ❌ 저수준 API (코드가 장황함)
- ❌ Reasoner 미포함
- ❌ OWL 지원이 제한적

#### 설치
```bash
pip install rdflib
```

#### 기본 예시
```python
from rdflib import Graph, Namespace, Literal, URIRef
from rdflib.namespace import RDF, RDFS, OWL, XSD

# 그래프 생성
g = Graph()

# 네임스페이스
GAME = Namespace("http://example.org/game#")
g.bind("game", GAME)

# Triple 추가 (장황함)
g.add((GAME.Weapon, RDF.type, OWL.Class))
g.add((GAME.Weapon, RDFS.subClassOf, GAME.Item))

g.add((GAME.Excalibur, RDF.type, GAME.Weapon))
g.add((GAME.Excalibur, GAME.hasLevel, Literal(50, datatype=XSD.integer)))
g.add((GAME.Excalibur, GAME.droppedBy, GAME.Dragon))

# SPARQL 쿼리
query = """
SELECT ?item ?level
WHERE {
    ?item rdf:type game:Weapon .
    ?item game:hasLevel ?level .
}
"""
for row in g.query(query):
    print(f"{row.item}: Level {row.level}")

# 저장
g.serialize(destination="game.ttl", format="turtle")
```

---

### 3. 하이브리드 접근 (추천!)

**Owlready2 + Protégé**

#### 개발 워크플로우
```
1. Python (Owlready2)로 온톨로지 작성 및 로직 구현
   ↓
2. OWL 파일로 저장
   ↓
3. Protégé로 시각화 및 검증 (선택적)
   ↓
4. 다시 Python으로 불러와서 사용
```

#### 장점
- ✅ 코드로 개발 (버전 관리 용이)
- ✅ 필요할 때만 GUI 사용
- ✅ 자동화 가능

---

## Owlready2 상세 가이드

### 클래스 정의

```python
from owlready2 import *

onto = get_ontology("http://example.org/game.owl")

with onto:
    # 기본 클래스
    class Item(Thing):
        """게임 아이템 상위 클래스"""
        pass

    # 계층 구조
    class Equipment(Item):
        pass

    class Weapon(Equipment):
        pass

    class Sword(Weapon):
        pass

    # 여러 상위 클래스 (다중 상속)
    class MagicSword(Sword):
        is_a = [Sword]  # 나중에 추가할 수 있음
```

### Object Property 정의

```python
with onto:
    class droppedBy(ObjectProperty):
        """아이템이 드랍되는 몬스터"""
        domain = [Item]
        range = [Monster]

    class soldAt(ObjectProperty):
        domain = [Item]
        range = [Shop]

    # 속성 특성
    class partOf(ObjectProperty, TransitiveProperty):
        """전이적 관계"""
        pass

    class hasParent(ObjectProperty):
        inverse_property = "hasChild"  # 역관계
```

### Data Property 정의

```python
with onto:
    class hasLevel(DataProperty, FunctionalProperty):
        """레벨 (정수, 하나만 가능)"""
        domain = [Item]
        range = [int]

    class hasName(DataProperty):
        """이름 (문자열, 다국어 가능)"""
        range = [str]

    class hasPrice(DataProperty):
        domain = [Item]
        range = [float]
```

### 인스턴스 생성

```python
with onto:
    # 방법 1: 클래스 호출
    excalibur = Sword("Excalibur")
    excalibur.hasLevel = [50]
    excalibur.hasName = ["Excalibur", "엑스칼리버"]

    # 방법 2: 생성자 파라미터
    dragon = Monster("Dragon",
                     hasLevel=[55],
                     hasHP=[5000])

    # 관계 설정
    excalibur.droppedBy = [dragon]

    # 여러 관계
    excalibur.soldAt = [weapon_shop]
```

### 제약 조건 (Restrictions)

```python
with onto:
    class Boss(Monster):
        """보스 몬스터 - 레벨 50 이상"""
        equivalent_to = [
            Monster &
            (hasLevel.some(ConstrainedDatatype(int, min_inclusive=50)))
        ]

    class RareItem(Item):
        """희귀 아이템 - 보스가 드랍"""
        equivalent_to = [
            Item & droppedBy.some(Boss)
        ]
```

### Property Chain Axiom

```python
with onto:
    # 아이템 → 드랍테이블 → 몬스터 를 간소화
    class obtainedFromMonster(ObjectProperty):
        property_chain = [inDropTable, droppedBy]
```

### SPARQL 쿼리

```python
# 쿼리 실행
results = list(default_world.sparql("""
    PREFIX game: <http://example.org/game#>

    SELECT ?item ?monster
    WHERE {
        ?item game:droppedBy ?monster .
        ?item game:hasLevel ?level .
        FILTER (?level >= 40)
    }
"""))

for item, monster in results:
    print(f"{item.name} is dropped by {monster.name}")
```

### Reasoner 실행

```python
# Pellet Reasoner (추천)
sync_reasoner_pellet(
    infer_property_values=True,
    infer_data_property_values=True
)

# HermiT Reasoner
sync_reasoner_hermit()

# 추론 결과 확인
print(f"Excalibur inferred types: {excalibur.INDIRECT_is_a}")
```

### 파일 저장 및 로드

```python
# 저장
onto.save(file="game.owl", format="rdfxml")
onto.save(file="game.ttl", format="ntriples")  # Turtle은 직접 지원 안 함

# 로드
onto = get_ontology("file://game.owl").load()
```

---

## 비교표

| 기능 | Owlready2 | RDFLib | Protégé (GUI) |
|------|-----------|--------|---------------|
| **사용성** | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐⭐ |
| **Pythonic** | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ | N/A |
| **Reasoner** | ⭐⭐⭐⭐⭐ | ❌ | ⭐⭐⭐⭐⭐ |
| **SPARQL** | ⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ |
| **시각화** | ❌ | ❌ | ⭐⭐⭐⭐⭐ |
| **버전 관리** | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐ |
| **자동화** | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐ |
| **학습 곡선** | 낮음 | 중간 | 낮음 |

---

## 권장 워크플로우

### 초기 개발 (Owlready2)

```python
# 1. 온톨로지 정의
from owlready2 import *

onto = get_ontology("http://example.org/game.owl")

with onto:
    # 클래스, 속성, 인스턴스 정의
    class Item(Thing): pass
    class Weapon(Item): pass
    # ...

# 2. 저장
onto.save(file="game.owl")

# 3. Reasoner 실행
sync_reasoner_pellet()

# 4. 테스트
assert Weapon in excalibur.is_a
```

### 시각화가 필요할 때 (Protégé)

```bash
# Protégé로 game.owl 열기
# - 클래스 계층 시각화
# - 복잡한 제약 조건 GUI로 확인
# - OntoGraf 플러그인으로 그래프 보기
```

### 프로덕션 (Python)

```python
# 1. 온톨로지 로드
onto = get_ontology("file://game.owl").load()

# 2. 데이터 추가 (XML에서 변환)
with onto:
    for item_data in xml_data:
        item = Weapon(item_data['name'])
        item.hasLevel = [item_data['level']]
        # ...

# 3. Reasoner 실행
sync_reasoner_pellet()

# 4. 쿼리
results = onto.search(type=RareItem)

# 5. LLM 통합
# ...
```

---

## 설치 및 시작하기

### 1. Owlready2 설치

```bash
# UV 사용
uv add owlready2

# 또는 pip
pip install owlready2
```

### 2. Java 설치 (Reasoner용)

```bash
# Ubuntu/Debian
sudo apt install default-jre

# macOS
brew install openjdk

# 확인
java -version
```

### 3. 첫 번째 온톨로지 작성

`examples/simple_game_ontology.py`:
```python
from owlready2 import *

# 온톨로지 생성
onto = get_ontology("http://example.org/game.owl")

with onto:
    # 클래스 정의
    class Item(Thing):
        pass

    class Weapon(Item):
        pass

    class Monster(Thing):
        pass

    # 속성 정의
    class droppedBy(ObjectProperty):
        domain = [Item]
        range = [Monster]

    class hasLevel(DataProperty, FunctionalProperty):
        domain = [Thing]
        range = [int]

    # 인스턴스
    excalibur = Weapon("Excalibur")
    excalibur.hasLevel = [50]

    dragon = Monster("Dragon")
    dragon.hasLevel = [55]

    excalibur.droppedBy = [dragon]

# 저장
onto.save(file="game.owl", format="rdfxml")

# Reasoner
sync_reasoner_pellet()

# 확인
print(f"Excalibur is a: {excalibur.is_a}")
print(f"Dropped by: {excalibur.droppedBy}")

# SPARQL
results = list(default_world.sparql("""
    SELECT ?item WHERE { ?item rdf:type <http://example.org/game.owl#Weapon> }
"""))
print(f"All weapons: {results}")
```

---

## 다음 단계

1. **Owlready2로 시작** - Python 코드로 온톨로지 작성
2. **간단한 게임 온톨로지 만들기** - 아이템 3개, 몬스터 2개
3. **Reasoner 실행 체험** - 자동 추론 확인
4. **SPARQL 쿼리 연습** - 데이터 조회
5. **(선택) Protégé 설치** - 시각화가 필요할 때만

---

## 참고 자료

- [Owlready2 공식 문서](https://owlready2.readthedocs.io/)
- [Owlready2 튜토리얼](https://owlready2.readthedocs.io/en/latest/intro.html)
- [RDFLib 문서](https://rdflib.readthedocs.io/)
