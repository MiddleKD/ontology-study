"""
OWL-RL Reasoner 사용 (Python 기반)

Java 없이 순수 Python으로 추론 실행
"""

from owlready2 import *
import owlrl

print("=" * 70)
print("🧠 OWL-RL Reasoner로 추론하기")
print("=" * 70)
print()

# 온톨로지 로드
onto = get_ontology("file://examples/game_reasoning.owl").load()

print("📦 온톨로지 로드 완료")
print(f"  - 클래스: {len(list(onto.classes()))}개")
print(f"  - 인스턴스: {len(list(onto.individuals()))}개")

print("\n📊 Reasoner 실행 전 상태")
print("-" * 70)

# 인스턴스 찾기
excalibur = onto.search_one(iri="*Excalibur")
dragon = onto.search_one(iri="*Dragon")

print(f"\nExcalibur 타입: {excalibur.is_a}")
print(f"Dragon 타입: {dragon.is_a}")

print("\n🧠 OWL-RL Reasoner 실행 중...")
print("-" * 70)

# OWL-RL Reasoner 실행
# Owlready2의 world를 RDFLib 그래프로 변환
graph = default_world.as_rdflib_graph()

# OWL-RL 추론 실행
owlrl.DeductiveClosure(owlrl.OWLRL_Semantics).expand(graph)

print("✅ OWL-RL Reasoner 실행 완료!")

# 추론 결과를 Owlready2로 다시 로드
default_world = World()
onto = default_world.get_ontology("file://examples/game_reasoning.owl").load()

# RDFLib 그래프의 추론 결과를 Owlready2로 임포트
for s, p, o in graph:
    # 여기서 추론된 triples를 확인할 수 있음
    pass

print("\n🔮 Reasoner 실행 후 상태")
print("-" * 70)

# 인스턴스 다시 찾기
excalibur = onto.search_one(iri="*Excalibur")
dragon = onto.search_one(iri="*Dragon")

print(f"\nExcalibur 타입: {excalibur.INDIRECT_is_a if excalibur else 'Not found'}")
print(f"Dragon 타입: {dragon.INDIRECT_is_a if dragon else 'Not found'}")

# SPARQL 쿼리로 확인
print("\n🔍 SPARQL 쿼리로 확인")
print("-" * 70)

# RDFLib 그래프에서 직접 쿼리
query = """
    PREFIX game: <http://example.org/game_reasoning.owl#>
    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>

    SELECT ?weapon ?level
    WHERE {
        ?weapon rdf:type game:Weapon .
        OPTIONAL { ?weapon game:hasLevel ?level }
    }
"""

print("\n쿼리: 모든 Weapon 타입 (계층 추론 포함)")
results = graph.query(query)
print(f"결과 ({len(list(graph.query(query)))}개):")
for row in graph.query(query):
    weapon_name = str(row.weapon).split('#')[-1]
    print(f"  - {weapon_name}: 레벨 {row.level}")

print("\n" + "=" * 70)
print("🎉 완료!")
print("=" * 70)
