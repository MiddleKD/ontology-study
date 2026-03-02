"""
XML → RDF 자동 변환

실무 워크플로우:
  1. 스키마: Protégé로 설계 (한 번만)
  2. 데이터: XML 파싱 → RDF 생성 (자동화)
  3. 통합: schema + data → 트리플 스토어
  4. 쿼리: SPARQL
"""

import xml.etree.ElementTree as ET
from rdflib import Graph, Namespace, Literal, URIRef, RDF, XSD

print("=" * 70)
print("🔄 XML → RDF 자동 변환")
print("=" * 70)
print()

# ============================================================================
# 1. 스키마 로드
# ============================================================================

print("📦 1. 온톨로지 스키마 로드")
print("-" * 70)

# 스키마는 Protégé로 만든 거 (또는 수동으로 작성한 Turtle)
schema = Graph()
schema.parse("examples/game_schema.ttl", format="turtle")
print(f"  ✓ 스키마 로드: {len(schema)} 트리플")
print(f"  ✓ 클래스, 속성, 제약 조건 정의 포함")

# ============================================================================
# 2. XML 파싱 및 RDF 생성 (자동화)
# ============================================================================

print("\n🔄 2. XML 파싱 및 RDF 생성 (자동화)")
print("-" * 70)

# 데이터 그래프 생성
data = Graph()
EX = Namespace("http://example.org/game#")
data.bind("game", EX)

# XML 파싱
tree = ET.parse("examples/game_data.xml")
root = tree.getroot()

# 몬스터 데이터 변환
monsters = root.find("monsters")
monster_count = 0
for monster in monsters.findall("monster"):
    monster_id = monster.get("id")
    monster_uri = EX[f"monster_{monster_id}"]

    # 트리플 추가
    data.add((monster_uri, RDF.type, EX.Monster))
    data.add((monster_uri, EX.monsterID, Literal(monster_id)))
    data.add((monster_uri, EX.hasName, Literal(monster.find("name").text)))
    data.add((monster_uri, EX.hasLevel, Literal(int(monster.find("level").text), datatype=XSD.integer)))
    data.add((monster_uri, EX.hasHP, Literal(int(monster.find("hp").text), datatype=XSD.integer)))

    monster_count += 1

print(f"  ✓ 몬스터 {monster_count}개 변환")

# 아이템 데이터 변환
items = root.find("items")
item_count = 0
for item in items.findall("item"):
    item_id = item.get("id")
    item_uri = EX[f"item_{item_id}"]

    # 타입 결정
    item_type = item.find("type").text
    if item_type == "Weapon":
        data.add((item_uri, RDF.type, EX.Weapon))
    else:
        data.add((item_uri, RDF.type, EX.Item))

    data.add((item_uri, EX.itemID, Literal(item_id)))
    data.add((item_uri, EX.hasName, Literal(item.find("name").text)))
    data.add((item_uri, EX.hasLevel, Literal(int(item.find("level").text), datatype=XSD.integer)))

    # Weapon인 경우 attack 추가
    if item_type == "Weapon":
        attack = item.find("attack")
        if attack is not None:
            data.add((item_uri, EX.hasAttack, Literal(int(attack.text), datatype=XSD.integer)))

    item_count += 1

print(f"  ✓ 아이템 {item_count}개 변환")

# 드랍 테이블 → droppedBy 관계 생성
drop_tables = root.find("drop_tables")
drop_count = 0
for drop_table in drop_tables.findall("drop_table"):
    item_id = drop_table.find("item_id").text
    monster_id = drop_table.find("monster_id").text

    item_uri = EX[f"item_{item_id}"]
    monster_uri = EX[f"monster_{monster_id}"]

    # droppedBy 관계 추가
    data.add((item_uri, EX.droppedBy, monster_uri))

    drop_count += 1

print(f"  ✓ 드랍 관계 {drop_count}개 생성")

# ============================================================================
# 3. RDF 저장
# ============================================================================

print("\n💾 3. RDF 저장")
print("-" * 70)

# 데이터만 저장
data.serialize("examples/game_data.ttl", format="turtle")
print(f"  ✓ 데이터 저장: game_data.ttl ({len(data)} 트리플)")

# 스키마 + 데이터 통합
combined = Graph()
combined = schema + data
combined.serialize("examples/game_combined.ttl", format="turtle")
print(f"  ✓ 통합 저장: game_combined.ttl ({len(combined)} 트리플)")

# ============================================================================
# 4. Reasoner 실행 (Owlready2로)
# ============================================================================

print("\n🧠 4. Reasoner 실행")
print("-" * 70)

from owlready2 import *

# RDFLib로 OWL/XML 변환
combined.serialize("examples/game_combined.owl", format="xml")

# Owlready2로 로드
onto = get_ontology("file:///home/middlek/lib/study/ontology/examples/game_combined.owl").load()

print(f"  ✓ 온톨로지 로드")
print(f"    - 클래스: {len(list(onto.classes()))}개")
print(f"    - 인스턴스: {len(list(onto.individuals()))}개")

# Reasoner 실행
print("  ✓ Reasoner 실행 중...")
with onto:
    sync_reasoner_hermit(infer_property_values=True, debug=False)
print("  ✅ Reasoner 완료")

# 저장
onto.save(file="examples/game_combined_inferred.owl", format="rdfxml")
print("  ✓ 추론 결과 저장: game_combined_inferred.owl")

# ============================================================================
# 5. 결과 확인
# ============================================================================

print("\n🔮 5. 자동 분류 결과 확인")
print("-" * 70)

# 몬스터 분류
print("\n✨ 몬스터 자동 분류:")
for monster in onto.Monster.instances():
    is_boss = onto.BossMonster in monster.INDIRECT_is_a
    status = "✅ BossMonster" if is_boss else "   일반 몬스터"
    print(f"  {status}: {monster.hasName} (레벨 {monster.hasLevel})")

# 아이템 분류
print("\n✨ 아이템 자동 분류:")
for item in onto.Weapon.instances():
    is_rare = onto.RareItem in item.INDIRECT_is_a
    is_powerful = onto.PowerfulWeapon in item.INDIRECT_is_a

    tags = []
    if is_rare:
        tags.append("RareItem")
    if is_powerful:
        tags.append("PowerfulWeapon")

    tag_str = f" [{', '.join(tags)}]" if tags else ""
    print(f"  {item.hasName} (레벨 {item.hasLevel}, 공격력 {item.hasAttack}){tag_str}")

# ============================================================================
# 6. SPARQL 쿼리
# ============================================================================

print("\n" + "=" * 70)
print("🔍 6. SPARQL 쿼리")
print("=" * 70)

print("\n📝 쿼리 1: 보스 몬스터가 드랍하는 희귀 아이템")
query1 = """
    PREFIX game: <http://example.org/game#>
    SELECT ?item ?itemName ?itemLevel ?itemAttack
    WHERE {
        ?item rdf:type game:RareItem ;
              game:hasName ?itemName ;
              game:hasLevel ?itemLevel ;
              game:hasAttack ?itemAttack .
    }
    ORDER BY DESC(?itemAttack)
"""
results1 = list(default_world.sparql(query1))
print(f"결과 ({len(results1)}개):")
for item, name, level, attack in results1:
    print(f"  - {name}: 레벨 {level}, 공격력 {attack}")

print("\n📝 쿼리 2: 강력한 무기 (공격력 100 이상)")
query2 = """
    PREFIX game: <http://example.org/game#>
    SELECT ?item ?itemName ?itemAttack
    WHERE {
        ?item rdf:type game:PowerfulWeapon ;
              game:hasName ?itemName ;
              game:hasAttack ?itemAttack .
    }
    ORDER BY DESC(?itemAttack)
"""
results2 = list(default_world.sparql(query2))
print(f"결과 ({len(results2)}개):")
for item, name, attack in results2:
    print(f"  - {name}: 공격력 {attack}")

# ============================================================================
# 7. 요약
# ============================================================================

print("\n" + "=" * 70)
print("🎉 완료!")
print("=" * 70)

print("\n📊 처리 결과:")
print(f"  - XML 파싱: 몬스터 {monster_count}개, 아이템 {item_count}개")
print(f"  - RDF 생성: {len(data)} 트리플")
print(f"  - 자동 분류: Reasoner로 카테고리 자동 할당")

print("\n✅ 실무 워크플로우:")
print("  1. 스키마 (game_schema.ttl) - Protégé로 한 번만 설계")
print("  2. XML 데이터 (game_data.xml) - 기존 게임 데이터")
print("  3. 변환 스크립트 (이 파일) - 자동화")
print("  4. RDF 생성 (game_data.ttl) - 자동")
print("  5. Reasoner 실행 - 자동 분류")
print("  6. SPARQL 쿼리 - 간단한 쿼리")

print("\n🚀 스케일:")
print("  - XML 파일이 100만 개여도 OK")
print("  - 스크립트 한 번 실행으로 전체 변환")
print("  - 스키마는 변경 불필요")

print("\n📁 생성된 파일:")
print("  - examples/game_schema.ttl (스키마, Protégé로 편집 가능)")
print("  - examples/game_data.ttl (데이터)")
print("  - examples/game_combined.ttl (통합)")
print("  - examples/game_combined_inferred.owl (추론 결과)")

print("\n💡 다음 단계:")
print("  - GraphDB/Stardog에 import")
print("  - SPARQL endpoint 제공")
print("  - 애플리케이션에서 REST API로 쿼리")
