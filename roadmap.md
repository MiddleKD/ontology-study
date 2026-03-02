# 온톨로지 학습 로드맵

## 🎯 목표
게임 아이템 획득 경로 데이터를 온톨로지로 구조화하여 LLM 챗봇을 구축

## 📌 현재 상태
- **보유 데이터**: 아이템, 몬스터, 드랍테이블, 상점 등의 XML 데이터
- **기존 경험**: Neo4j로 그래프 모델링 경험 있음 (노드=개체, 엣지=관계)
- **학습 수준**: 온톨로지 개념은 처음

## 🔄 Neo4j vs 온톨로지 - 주요 차이점
| 측면 | Neo4j (Property Graph) | 온톨로지 (RDF/OWL) |
|------|------------------------|-------------------|
| 구조 | 노드 + 엣지 + 속성 | Class + Property + Instance |
| 의미론 | 명시적 정의 필요 | 표준 어휘와 추론 규칙 내장 |
| 추론 | 수동 쿼리로 구현 | Reasoner가 자동 추론 |
| 표준화 | 벤더 종속적 | W3C 표준 (RDF, OWL, SPARQL) |
| 유연성 | 스키마 변경 자유 | 엄격한 의미 제약 |

**온톨로지의 핵심 가치**: "이 아이템은 무기다" → "무기는 장비다" → "장비는 아이템이다" 같은 추론을 자동으로!

---

## 📚 학습 단계

### **Phase 1: 기초 개념 잡기** (1-2주)

#### 1.1 온톨로지 vs 그래프 DB 이해
- [ ] **온톨로지가 무엇인지, 왜 필요한지**
  - Neo4j와의 차이점 명확히 이해
  - 의미론(Semantics)과 추론(Reasoning)의 중요성

- [ ] **온톨로지 기본 구성 요소**
  - **Class** (개념): 예) `Item`, `Monster`, `Weapon`, `Armor`
  - **Property** (관계/속성): 예) `droppedBy`, `soldAt`, `hasLevel`
  - **Instance** (개체): 예) `ExcaliburSword`, `GreenSlime`
  - **Axiom** (제약/규칙): 예) "무기는 장비다", "레벨 10 이상만 착용 가능"

- [ ] **Neo4j 경험을 온톨로지로 매핑해보기**
  ```
  Neo4j:              온톨로지:
  노드 레이블         → Class
  노드                → Instance
  관계                → Object Property
  노드 속성           → Data Property
  ```

#### 1.2 RDF & RDFS 기초
- [ ] **Triple (주어-술어-목적어) 구조 이해**
  ```turtle
  # Neo4j: (Item:Excalibur)-[:DROPPED_BY]->(Monster:Dragon)
  # RDF:
  :Excalibur :droppedBy :Dragon .
  :Excalibur rdf:type :Weapon .
  :Dragon rdf:type :Monster .
  ```

- [ ] **Turtle 문법 기초**
  - Neo4j Cypher와 비교하며 학습
  - 간단한 게임 데이터를 Turtle로 표현해보기

#### 1.3 학습 자료
- 📖 [RDF Primer](https://www.w3.org/TR/rdf11-primer/)
- 📖 [OWL Primer](https://www.w3.org/TR/owl2-primer/)
- 🎥 YouTube: "Introduction to Ontologies" 검색

---

### **Phase 2: 실습 환경 구축** (1주)

#### 2.1 Protégé 설치 및 기본 사용법
- [ ] **Protégé 다운로드 및 설치**
  - [다운로드 링크](https://protege.stanford.edu/)

- [ ] **기본 UI 익히기**
  - Classes 탭, Properties 탭, Individuals 탭
  - Reasoner 실행 방법

- [ ] **간단한 예제 만들어보기**
  - Pizza Ontology 튜토리얼 따라하기
  - 게임 도메인으로 변형해보기

#### 2.2 첫 번째 온톨로지 작성
- [ ] **간단한 게임 아이템 온톨로지 설계**
  ```
  Classes:
  - Item
    - Equipment
      - Weapon
      - Armor
    - Consumable
  - Monster
  - Shop

  Object Properties:
  - droppedBy (Item → Monster)
  - soldAt (Item → Shop)

  Data Properties:
  - hasLevel (Item → integer)
  - hasPrice (Item → integer)
  ```

---

### **Phase 3: 온톨로지 모델링** (2-3주)

#### 3.1 OWL 2 기초
- [ ] **Class Hierarchy 설계**
  - 상위 클래스 (Item, Actor, Location)
  - 하위 클래스 (Weapon, Monster, Dungeon)
  - 다중 상속 이해

- [ ] **Properties 정의**
  - **Object Property**: 개체 간 관계 (droppedBy, soldAt)
  - **Data Property**: 개체의 속성 (hasLevel, hasPrice)
  - Domain과 Range 설정

- [ ] **제약 조건 (Restrictions)**
  - Cardinality: "아이템은 최소 1개 이상의 획득처를 가진다"
  - Value restriction: "레벨 10 무기는 레벨 10 이상 몬스터가 드랍한다"

#### 3.2 게임 도메인 온톨로지 설계
- [ ] **XML 데이터를 온톨로지로 매핑**
  - 기존 Neo4j 모델을 OWL로 변환
  - Class, Property 정의서 작성

- [ ] **설계 원칙**
  - 재사용 가능한 상위 개념 정의
  - 명확한 naming convention
  - 주석과 레이블 추가 (다국어 지원 고려)

- [ ] **검증**
  - Reasoner로 일관성 검사
  - 예상한 추론이 작동하는지 테스트

---

### **Phase 4: 데이터 활용** (2주)

#### 4.1 SPARQL 쿼리 학습
- [ ] **기본 쿼리 패턴**
  ```sparql
  # Neo4j Cypher:
  # MATCH (i:Item)-[:DROPPED_BY]->(m:Monster) RETURN i, m

  # SPARQL:
  SELECT ?item ?monster
  WHERE {
    ?item :droppedBy ?monster .
    ?item rdf:type :Item .
    ?monster rdf:type :Monster .
  }
  ```

- [ ] **게임 데이터 질의 예제**
  - "특정 아이템을 얻는 모든 방법은?"
  - "레벨 10 이하 몬스터가 드랍하는 모든 아이템은?"
  - "상점과 몬스터 모두에서 획득 가능한 아이템은?"

- [ ] **Cypher vs SPARQL 비교**
  - 유사점과 차이점 정리
  - 변환 패턴 정리

#### 4.2 추론(Reasoning) 기초
- [ ] **추론 규칙 이해**
  - Class hierarchy reasoning
  - Property hierarchy reasoning
  - Restriction reasoning

- [ ] **Protégé Reasoner 사용**
  - HermiT, Pellet 등 실행
  - Inferred axioms 확인

- [ ] **실용적인 추론 예제**
  - "모든 무기는 장비다" → 무기 인스턴스도 자동으로 장비로 분류
  - "드랍률이 높은 아이템은 희귀하지 않다" → 자동 분류

---

### **Phase 5: LLM 통합** (2-3주)

#### 5.1 Python 라이브러리 선택 및 학습
- [ ] **Owlready2 설치 및 기초**
  ```bash
  pip install owlready2
  ```

- [ ] **Python에서 온톨로지 조작**
  - 온톨로지 로드
  - 클래스/인스턴스 조회
  - SPARQL 실행

- [ ] **RDFLib 학습** (선택)
  - RDF 데이터 파싱
  - Turtle, JSON-LD 변환

#### 5.2 데이터 통합
- [ ] **XML → 온톨로지 변환 스크립트**
  - 기존 게임 데이터를 RDF로 자동 변환
  - 데이터 검증 파이프라인

- [ ] **Neo4j와 병행 사용 고려**
  - 온톨로지: 스키마 정의 + 추론
  - Neo4j: 대용량 그래프 쿼리
  - 두 시스템 간 동기화 방법

#### 5.3 LLM 챗봇 통합
- [ ] **RAG 파이프라인 설계**
  - 사용자 질문 → SPARQL 변환
  - 쿼리 결과 → LLM 컨텍스트
  - 자연어 답변 생성

- [ ] **구현 예시**
  ```python
  # 사용자: "엑스칼리버는 어디서 얻을 수 있어?"
  # 1. 의도 파악 (LLM)
  # 2. SPARQL 생성
  query = """
  SELECT ?method ?location
  WHERE {
    :Excalibur :obtainedFrom ?location .
    ?location rdf:type ?method .
  }
  """
  # 3. 온톨로지 쿼리 실행
  # 4. 결과를 자연어로 변환 (LLM)
  ```

- [ ] **고급 기능**
  - 추론 결과를 활용한 추천 ("비슷한 무기는...")
  - 다단계 질문 처리 ("그럼 그 몬스터는 어디 있어?")

---

## 🛠️ 추천 툴 스택

| 용도 | 툴 | 이유 |
|------|-----|------|
| 온톨로지 편집 | **Protégé** | 가장 널리 사용, 무료, 강력한 기능 |
| Python 라이브러리 | **Owlready2** | 초보자 친화적, 직관적 API |
| 쿼리 테스트 | Protégé SPARQL 플러그인 | 별도 설치 불필요 |
| 시각화 | **WebVOWL** | 온톨로지 구조 한눈에 보기 |
| 문서화 | **WIDOCO** | 자동으로 HTML 문서 생성 |
| 데이터 변환 | **ROBOT** | CLI 기반 온톨로지 조작 |

---

## 📖 추천 학습 자료

### 필수
- [Protégé Tutorial](https://protegewiki.stanford.edu/wiki/ProtegeOWLTutorial)
- [OWL 2 Primer (W3C)](https://www.w3.org/TR/owl2-primer/)
- [SPARQL Tutorial](https://www.w3.org/TR/sparql11-query/)

### 참고
- [Owlready2 Documentation](https://owlready2.readthedocs.io/)
- [Ontology Design Patterns](http://ontologydesignpatterns.org/)

### 게임 도메인 참고 사례
- RPG 아이템 온톨로지 예제 검색
- 게임 데이터 모델링 사례 연구

---

## ✅ 마일스톤

- [ ] **Week 2**: Protégé로 간단한 아이템 온톨로지 작성
- [ ] **Week 4**: SPARQL로 기본 쿼리 실행 가능
- [ ] **Week 6**: Python에서 온톨로지 조작 가능
- [ ] **Week 8**: XML 데이터를 온톨로지로 자동 변환
- [ ] **Week 10**: LLM 챗봇 프로토타입 완성

---

## 💡 학습 팁

1. **Neo4j 경험 활용하기**
   - Cypher 쿼리를 SPARQL로 변환하는 연습
   - 그래프 사고방식을 온톨로지에 적용

2. **작게 시작하기**
   - 전체 게임 데이터가 아닌 아이템 5개로 시작
   - 점진적으로 확장

3. **실습 중심**
   - 이론 30% + 실습 70%
   - 매 단계마다 Protégé에서 직접 해보기

4. **커뮤니티 활용**
   - Protégé 메일링 리스트
   - Stack Overflow `[owl]` `[rdf]` 태그

---

## 🔗 관련 파일
- [ontology_list.md](./ontology_list.md) - 온톨로지 도구 및 리소스 목록
- [CLAUDE.md](./CLAUDE.md) - 프로젝트 컨텍스트
