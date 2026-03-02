# 온톨로지 시각화 도구

## 시각화 도구 비교

| 도구 | 타입 | 설치 | 장점 | 단점 |
|------|------|------|------|------|
| **WebVOWL** | 웹 기반 | 불필요 (온라인) | 설치 없음, 인터랙티브 | 온라인 필요 |
| **Protégé OntoGraf** | GUI 플러그인 | Protégé 필요 | 강력함, 다양한 레이아웃 | Protégé 설치 필요 |
| **pyLODE** | Python CLI | pip install | 문서 생성, HTML | 정적 페이지 |
| **Graphviz (Python)** | Python 라이브러리 | pip install | 코드로 제어 | 커스터마이징 필요 |
| **WIDOCO** | Java CLI | Java 필요 | 완전한 문서화 | 복잡함 |

---

## 1. WebVOWL ⭐ (가장 추천!)

**웹 기반 인터랙티브 시각화 도구**

### 특징
- ✅ **설치 불필요** - 브라우저에서 바로 사용
- ✅ **인터랙티브** - 드래그, 줌, 필터링
- ✅ **직관적** - 클래스를 원으로, 관계를 화살표로
- ✅ **무료 오픈소스**

### 사용 방법

#### 방법 1: 온라인 버전 (가장 쉬움)

1. http://www.visualdataweb.de/webvowl/ 접속
2. 왼쪽 메뉴에서 "Ontology" 클릭
3. "Upload ontology file" 클릭
4. `game.owl` 파일 업로드

#### 방법 2: 로컬 실행 (추천)

```bash
# 1. 저장소 클론
git clone https://github.com/VisualDataWeb/WebVOWL.git
cd WebVOWL

# 2. 서버 실행 (Python 3)
python -m http.server 8000

# 3. 브라우저에서 열기
# http://localhost:8000/
```

#### 방법 3: Docker

```bash
docker run -d -p 8080:8080 ghcr.io/visualdataweb/webvowl:latest

# http://localhost:8080/ 접속
```

### 예상 출력 (우리 game.owl)

```
[Item] ──────> [Equipment] ──────> [Weapon] ──────> [Sword]
                    │                  │
                    └──> [Armor]       └──> [Bow]

[Excalibur] ──droppedBy──> [Dragon]
     │
     └──soldAt──> [WeaponShop]
```

---

## 2. Python으로 시각화 (코드 기반)

### 2.1 Graphviz (추천)

**Python으로 DOT 그래프 생성**

#### 설치
```bash
# Graphviz 설치 (시스템)
sudo apt install graphviz  # Ubuntu/Debian
brew install graphviz      # macOS

# Python 라이브러리
uv add graphviz
```

#### 예제 코드
```python
from owlready2 import *
from graphviz import Digraph

# 온톨로지 로드
onto = get_ontology("file://examples/game.owl").load()

# Graphviz 그래프 생성
dot = Digraph(comment='Game Ontology', format='png')
dot.attr(rankdir='TB')  # Top to Bottom

# 클래스 추가
for cls in onto.classes():
    dot.node(cls.name, cls.name, shape='box', style='filled', fillcolor='lightblue')

# 상속 관계
for cls in onto.classes():
    for parent in cls.is_a:
        if isinstance(parent, ThingClass) and parent != Thing:
            dot.edge(parent.name, cls.name, label='subClassOf')

# Object Properties
for prop in onto.object_properties():
    if prop.domain and prop.range:
        for d in prop.domain:
            for r in prop.range:
                dot.edge(d.name, r.name, label=prop.name, style='dashed', color='green')

# 인스턴스 (선택)
for ind in onto.individuals():
    dot.node(f'ind_{ind.name}', ind.name, shape='ellipse', style='filled', fillcolor='lightyellow')
    for cls in ind.is_a:
        if isinstance(cls, ThingClass):
            dot.edge(cls.name, f'ind_{ind.name}', label='instance', style='dotted')

# 렌더링
dot.render('examples/game_ontology', view=True)
print("✅ 시각화 완료: examples/game_ontology.png")
```

#### 출력 예시
```
┌─────────┐
│  Item   │
└────┬────┘
     │ subClassOf
┌────▼─────────┐
│  Equipment   │
└────┬─────────┘
     │ subClassOf
     ├──────┬──────┐
     │      │      │
┌────▼──┐ ┌▼────┐ │
│Weapon │ │Armor│ │
└───┬───┘ └─────┘ │
    │ subClassOf  │
┌───▼──┐          │
│Sword │          │
└──────┘          │
```

---

### 2.2 NetworkX + Matplotlib

**네트워크 그래프 라이브러리**

#### 설치
```bash
uv add networkx matplotlib
```

#### 예제 코드
```python
import networkx as nx
import matplotlib.pyplot as plt
from owlready2 import *

# 온톨로지 로드
onto = get_ontology("file://examples/game.owl").load()

# NetworkX 그래프 생성
G = nx.DiGraph()

# 노드 추가 (클래스)
for cls in onto.classes():
    G.add_node(cls.name, node_type='class')

# 엣지 추가 (상속)
for cls in onto.classes():
    for parent in cls.is_a:
        if isinstance(parent, ThingClass) and parent != Thing:
            G.add_edge(parent.name, cls.name, edge_type='subClassOf')

# Object Properties
for prop in onto.object_properties():
    if prop.domain and prop.range:
        for d in prop.domain:
            for r in prop.range:
                G.add_edge(d.name, r.name, edge_type=prop.name)

# 레이아웃 및 그리기
plt.figure(figsize=(12, 8))
pos = nx.spring_layout(G, k=2, iterations=50)

# 클래스 노드
nx.draw_networkx_nodes(G, pos, node_size=3000, node_color='lightblue', alpha=0.9)
nx.draw_networkx_labels(G, pos, font_size=10, font_weight='bold')

# 엣지
nx.draw_networkx_edges(G, pos, edge_color='gray', arrows=True, arrowsize=20)
edge_labels = nx.get_edge_attributes(G, 'edge_type')
nx.draw_networkx_edge_labels(G, pos, edge_labels, font_size=8)

plt.title("Game Ontology - Class Hierarchy", fontsize=16)
plt.axis('off')
plt.tight_layout()
plt.savefig('examples/game_ontology_nx.png', dpi=300, bbox_inches='tight')
plt.show()

print("✅ 시각화 완료: examples/game_ontology_nx.png")
```

---

### 2.3 pyLODE (문서 + 시각화)

**HTML 문서 자동 생성**

#### 설치
```bash
uv add pylode
```

#### 사용
```bash
# OWL 파일을 HTML로 변환
pylode examples/game.owl -o examples/game_documentation.html

# 브라우저에서 열기
open examples/game_documentation.html
```

#### 출력 예시
- 클래스 목록 (계층 구조 포함)
- Properties 목록 (domain, range 표시)
- 인스턴스 목록
- 메타데이터
- 시각적 다이어그램 (간단함)

---

## 3. 통합 예제: WebVOWL용 파일 준비

```python
"""
WebVOWL에 업로드할 수 있도록 OWL 파일 최적화
"""

from owlready2 import *

# 온톨로지 로드
onto = get_ontology("file://examples/game.owl").load()

# 레이블과 주석 추가 (WebVOWL이 더 잘 표시)
with onto:
    # 클래스에 레이블 추가
    Item.label = ["Item", "아이템"]
    Equipment.label = ["Equipment", "장비"]
    Weapon.label = ["Weapon", "무기"]

    # 속성에 주석 추가
    droppedBy.comment = ["Item is dropped by Monster", "아이템이 몬스터에게 드랍됨"]

# 저장
onto.save(file="examples/game_for_webvowl.owl", format="rdfxml")

print("✅ WebVOWL용 파일 준비 완료: examples/game_for_webvowl.owl")
print("\n다음 단계:")
print("1. http://www.visualdataweb.de/webvowl/ 접속")
print("2. 'Ontology' > 'Upload ontology file' 클릭")
print("3. examples/game_for_webvowl.owl 업로드")
```

---

## 4. 실습: 지금 바로 시각화하기

### 옵션 1: WebVOWL 온라인 (가장 빠름)

1. http://www.visualdataweb.de/webvowl/ 접속
2. 왼쪽 "Ontology" 메뉴
3. "Upload ontology file" 선택
4. `examples/game.owl` 업로드
5. 인터랙티브 탐색!

### 옵션 2: Graphviz (Python)

```bash
# Graphviz 설치
sudo apt install graphviz  # 또는 brew install graphviz

# Python 라이브러리
uv add graphviz

# 시각화 스크립트 실행 (아래 코드 참조)
uv run python examples/02_visualize_ontology.py
```

---

## 5. 시각화 스크립트 생성

`examples/02_visualize_ontology.py`:

```python
"""
Graphviz를 사용한 온톨로지 시각화
"""

from owlready2 import *
from graphviz import Digraph

def visualize_ontology(owl_file, output_file='ontology_graph'):
    """온톨로지를 시각화"""

    # 온톨로지 로드
    onto = get_ontology(f"file://{owl_file}").load()

    # Graphviz 그래프 생성
    dot = Digraph(comment='Game Ontology')
    dot.attr(rankdir='TB', size='10,10')
    dot.attr('node', shape='box', style='rounded,filled', fontname='Arial')

    # 색상 정의
    colors = {
        'class': 'lightblue',
        'instance': 'lightyellow',
        'property': 'lightgreen'
    }

    print("📦 클래스 추가 중...")
    # 클래스 노드
    for cls in onto.classes():
        if cls != Thing:
            label = cls.name
            # 레이블이 있으면 표시
            if hasattr(cls, 'label') and cls.label:
                label = f"{cls.name}\\n({cls.label[0]})"

            dot.node(
                cls.name,
                label,
                fillcolor=colors['class'],
                fontsize='12'
            )

    print("🔗 상속 관계 추가 중...")
    # 상속 관계
    for cls in onto.classes():
        for parent in cls.is_a:
            if isinstance(parent, ThingClass) and parent != Thing:
                dot.edge(
                    parent.name,
                    cls.name,
                    label='subClassOf',
                    color='blue',
                    fontsize='10'
                )

    print("➡️  Object Properties 추가 중...")
    # Object Properties
    for prop in onto.object_properties():
        if prop.domain and prop.range:
            for d in prop.domain:
                for r in prop.range:
                    if d != Thing and r != Thing:
                        dot.edge(
                            d.name,
                            r.name,
                            label=prop.name,
                            style='dashed',
                            color='green',
                            fontsize='10'
                        )

    print("✨ 인스턴스 추가 중...")
    # 인스턴스 (샘플만)
    instance_count = 0
    for ind in onto.individuals():
        if instance_count < 10:  # 처음 10개만
            label = ind.name
            dot.node(
                f'ind_{ind.name}',
                label,
                fillcolor=colors['instance'],
                shape='ellipse',
                fontsize='10'
            )

            # 타입 연결
            for cls in ind.is_a:
                if isinstance(cls, ThingClass) and cls != Thing:
                    dot.edge(
                        f'ind_{ind.name}',
                        cls.name,
                        label='type',
                        style='dotted',
                        color='gray',
                        fontsize='8'
                    )

            # Object Property 관계
            for prop in onto.object_properties():
                values = getattr(ind, prop.python_name, [])
                for val in values:
                    if isinstance(val, Thing):
                        dot.edge(
                            f'ind_{ind.name}',
                            f'ind_{val.name}',
                            label=prop.name,
                            color='orange',
                            fontsize='8'
                        )

            instance_count += 1

    # 렌더링
    print(f"💾 저장 중: {output_file}.png")
    dot.render(output_file, format='png', cleanup=True)

    print(f"✅ 시각화 완료!")
    print(f"   - PNG: {output_file}.png")

    # SVG도 생성 (확대 가능)
    dot.render(output_file + '_svg', format='svg', cleanup=True)
    print(f"   - SVG: {output_file}_svg.svg (벡터, 확대 가능)")

    return dot

if __name__ == "__main__":
    visualize_ontology("examples/game.owl", "examples/game_visualization")
```

---

## 6. 비교 요약

### 빠르게 보기 (추천 순서)

1. **WebVOWL 온라인** (1분) ⭐⭐⭐⭐⭐
   - 가장 빠름, 인터랙티브
   - http://www.visualdataweb.de/webvowl/

2. **Graphviz Python** (5분) ⭐⭐⭐⭐
   - 커스터마이징 가능
   - 정적 이미지 (PNG, SVG)

3. **pyLODE** (3분) ⭐⭐⭐
   - HTML 문서 + 간단한 다이어그램
   - 문서화에 좋음

4. **Protégé OntoGraf** (10분) ⭐⭐⭐⭐
   - 가장 강력하지만 설치 필요

### 기능 비교

| 기능 | WebVOWL | Graphviz | pyLODE | Protégé |
|------|---------|----------|--------|---------|
| 설치 | 불필요 | pip | pip | 필요 |
| 인터랙티브 | ✅ | ❌ | ❌ | ✅ |
| 커스터마이징 | 보통 | 높음 | 낮음 | 높음 |
| 문서화 | ❌ | ❌ | ✅ | 일부 |
| 속도 | 빠름 | 빠름 | 빠름 | 보통 |

---

## 다음 단계

1. **WebVOWL로 바로 시각화** (추천!)
2. Graphviz 스크립트 실행
3. 본인이 원하는 도구 선택

어떤 방법으로 시각화해볼까요?
