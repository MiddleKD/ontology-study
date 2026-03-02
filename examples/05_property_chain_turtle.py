"""
Property Chain Axiom - Turtle로 정의

핵심: 기존 데이터 그대로 + Property Chain으로 간소화

장점:
  ✅ 데이터 구조 변경 없음 (아이템 → 드랍테이블 → 몬스터 그대로)
  ✅ Property Chain 한 번 정의 → 모든 데이터에 자동 적용
  ✅ 새 아이템 추가해도 규칙 수정 불필요
  ✅ 스케일 가능
"""

from owlready2 import *

print("=" * 70)
print("🔗 Property Chain Axiom (Turtle 정의)")
print("=" * 70)
print()

# ============================================================================
# 1. Turtle 파일 로드
# ============================================================================

print("📦 1. Turtle 파일 로드 중...")
print("-" * 70)

# Turtle → OWL/XML 변환 (RDFLib 사용)
print("  단계 1: Turtle을 OWL/XML로 변환 중...")
from rdflib import Graph
g = Graph()
g.parse("examples/game_chain.ttl", format="turtle")
g.serialize("examples/game_chain_from_turtle.owl", format="xml")
print(f"  ✓ 변환 완료 (트리플 {len(g)}개)")

# Owlready2로 로드
print("  단계 2: OWL 파일 로드 중...")
onto = get_ontology("file:///home/middlek/lib/study/ontology/examples/game_chain_from_turtle.owl").load()
print("  ✓ 로드 완료: examples/game_chain.ttl")

# ============================================================================
# 2. 데이터 확인
# ============================================================================

print("\n📊 2. 로드된 데이터 확인")
print("-" * 70)

# 모든 개체 확인
print(f"\n로드된 개체 수: {len(list(onto.individuals()))}")
print(f"로드된 클래스 수: {len(list(onto.classes()))}")

excalibur = onto.search_one(iri="*Excalibur")
if not excalibur:
    print("Excalibur를 찾을 수 없음!")
    print("모든 개체:")
    for ind in list(onto.individuals())[:10]:
        print(f"  - {ind}")
else:
    print(f"\nExcalibur (Reasoner 실행 전):")
    print(f"  - inDropTable: {excalibur.inDropTable}")
print(f"  - obtainedFromMonster: {excalibur.obtainedFromMonster}")
print(f"  - droppedByRank: {excalibur.droppedByRank}")
print(f"  - earnedWithReward: {excalibur.earnedWithReward}")
print("\n  → 기존 데이터만 있음 (inDropTable)")
print("  → Property Chain 관계는 아직 없음")

# ============================================================================
# 3. Reasoner 실행
# ============================================================================

print("\n🧠 3. Reasoner 실행 중...")
print("-" * 70)

try:
    with onto:
        sync_reasoner_hermit(infer_property_values=True, debug=False)
    print("✅ HermiT Reasoner 실행 완료!")
    reasoner_success = True
except Exception as e:
    print(f"❌ Reasoner 실패: {str(e)[:100]}")
    reasoner_success = False

# ============================================================================
# 4. 추론 결과 확인
# ============================================================================

if reasoner_success:
    print("\n🔮 4. Reasoner 실행 후 추론 결과")
    print("-" * 70)

    print(f"\n✨ Property Chain 자동 추론:")

    print(f"\n1️⃣ Excalibur:")
    print(f"  - inDropTable: {excalibur.inDropTable}")
    print(f"  - obtainedFromMonster: {excalibur.obtainedFromMonster}")
    if excalibur.obtainedFromMonster:
        print("    ✅ 2-hop 체인 자동 추론!")
        for m in excalibur.obtainedFromMonster:
            print(f"       (아이템 → 드랍테이블 → {m.hasName})")

    print(f"  - droppedByRank: {excalibur.droppedByRank}")
    if excalibur.droppedByRank:
        print("    ✅ 3-hop 체인 자동 추론!")
        for r in excalibur.droppedByRank:
            print(f"       (... → {r.hasName}, tier {r.tier})")

    print(f"  - earnedWithReward: {excalibur.earnedWithReward}")
    if excalibur.earnedWithReward:
        print("    ✅ 4-hop 체인 자동 추론!")
        for reward in excalibur.earnedWithReward:
            print(f"       (골드 +{reward.goldBonus*100}%, 경험치 +{reward.expBonus*100}%)")

    # 다른 아이템도 확인
    steel_axe = onto.search_one(iri="*SteelAxe")
    print(f"\n2️⃣ SteelAxe (Elite 드랍):")
    print(f"  - obtainedFromMonster: {steel_axe.obtainedFromMonster}")
    print(f"  - droppedByRank: {steel_axe.droppedByRank}")
    if steel_axe.earnedWithReward:
        for reward in steel_axe.earnedWithReward:
            print(f"  - 보상: 골드 +{reward.goldBonus*100}%, 경험치 +{reward.expBonus*100}%")

    iron_sword = onto.search_one(iri="*IronSword")
    print(f"\n3️⃣ IronSword (Normal 드랍):")
    print(f"  - obtainedFromMonster: {iron_sword.obtainedFromMonster}")
    print(f"  - droppedByRank: {iron_sword.droppedByRank}")

    # 저장
    print("\n💾 추론 결과 저장...")
    onto.save(file="examples/game_chain_turtle_inferred.owl", format="rdfxml")
    print("  ✓ 저장: examples/game_chain_turtle_inferred.owl")

# ============================================================================
# 5. SPARQL 쿼리
# ============================================================================

print("\n" + "=" * 70)
print("🔍 5. SPARQL 쿼리 (간단!)")
print("=" * 70)

# 쿼리 1: 엑스칼리버를 드랍하는 몬스터
print("\n📝 쿼리 1: 엑스칼리버를 드랍하는 몬스터는?")
print("-" * 70)
print("기존 방식 (복잡):")
print("  MATCH (item)-[:IN_DROP_TABLE]->(dt)-[:DROPPED_BY]->(monster)")
print("\nProperty Chain (간단):")
print("  SELECT ?monster WHERE { :Excalibur :obtainedFromMonster ?monster }")
print()

query1 = """
    PREFIX : <http://example.org/game_chain.owl#>

    SELECT ?monster ?monsterName ?monsterLevel
    WHERE {
        :Excalibur :obtainedFromMonster ?monster .
        ?monster :hasName ?monsterName ;
                 :hasLevel ?monsterLevel .
    }
"""
results1 = list(default_world.sparql(query1))
print(f"결과 ({len(results1)}개):")
for monster, name, level in results1:
    print(f"  - {name} (레벨 {level})")

# 쿼리 2: 보스 드랍 아이템
print("\n📝 쿼리 2: 보스 등급 몬스터가 드랍하는 모든 아이템")
print("-" * 70)
query2 = """
    PREFIX : <http://example.org/game_chain.owl#>

    SELECT ?item ?itemName ?itemLevel ?itemAttack
    WHERE {
        ?item :droppedByRank :BossRank ;
              :hasName ?itemName ;
              :hasLevel ?itemLevel ;
              :hasAttack ?itemAttack .
    }
    ORDER BY DESC(?itemAttack)
"""
results2 = list(default_world.sparql(query2))
print(f"결과 ({len(results2)}개):")
for item, name, level, attack in results2:
    print(f"  - {name}: 레벨 {level}, 공격력 {attack}")

# 쿼리 3: 아이템별 보상
print("\n📝 쿼리 3: 아이템별 획득 보상")
print("-" * 70)
query3 = """
    PREFIX : <http://example.org/game_chain.owl#>

    SELECT ?item ?itemName ?goldBonus ?expBonus
    WHERE {
        ?item :earnedWithReward ?reward ;
              :hasName ?itemName .
        ?reward :goldBonus ?goldBonus ;
                :expBonus ?expBonus .
    }
    ORDER BY DESC(?goldBonus)
"""
results3 = list(default_world.sparql(query3))
print(f"결과 ({len(results3)}개):")
for item, name, gold, exp in results3:
    print(f"  - {name}: 골드 +{gold*100}%, 경험치 +{exp*100}%")

# 쿼리 4: 복잡한 조건
print("\n📝 쿼리 4: 레벨 50 이하 + 보스 드랍 + 몬스터 레벨 55 이하")
print("-" * 70)
query4 = """
    PREFIX : <http://example.org/game_chain.owl#>

    SELECT ?item ?itemName ?monster ?monsterName
    WHERE {
        ?item :obtainedFromMonster ?monster ;
              :droppedByRank ?rank ;
              :hasLevel ?itemLevel ;
              :hasName ?itemName .

        ?monster :hasLevel ?monsterLevel ;
                 :hasName ?monsterName .

        ?rank :tier ?rankTier .

        FILTER (?itemLevel <= 50 && ?rankTier >= 3 && ?monsterLevel <= 55)
    }
"""
results4 = list(default_world.sparql(query4))
print(f"결과 ({len(results4)}개):")
for item, item_name, monster, monster_name in results4:
    print(f"  - {item_name} ← {monster_name}")

# ============================================================================
# 6. 새 데이터 추가 테스트
# ============================================================================

print("\n" + "=" * 70)
print("🆕 6. 새 데이터 추가 (규칙 수정 없이)")
print("=" * 70)

with onto:
    # 새 몬스터
    hydra = onto.Monster("Hydra")
    hydra.hasName = "Hydra"
    hydra.hasLevel = 80
    hydra.hasHP = 15000
    hydra.hasRank = [onto.BossRank]

    # 새 드랍테이블
    hydra_dt = onto.DropTable("HydraDropTable")
    hydra_dt.hasName = "Hydra Drop Table"
    hydra_dt.droppedBy = [hydra]

    # 새 아이템
    dragon_slayer = onto.Item("DragonSlayer")
    dragon_slayer.hasName = "Dragon Slayer"
    dragon_slayer.hasLevel = 70
    dragon_slayer.hasAttack = 250
    dragon_slayer.inDropTable = [hydra_dt]

print("새 데이터 추가:")
print("  - Hydra (보스 몬스터)")
print("  - DragonSlayer (아이템)")

if reasoner_success:
    print("\nReasoner 재실행...")
    with onto:
        sync_reasoner_hermit(infer_property_values=True, debug=False)

    print(f"\nDragonSlayer 추론 결과:")
    print(f"  - obtainedFromMonster: {dragon_slayer.obtainedFromMonster}")
    print(f"  - droppedByRank: {dragon_slayer.droppedByRank}")
    print(f"  - earnedWithReward: {dragon_slayer.earnedWithReward}")

    if dragon_slayer.obtainedFromMonster:
        print("\n✅ Property Chain 자동 적용!")
        print("   → 규칙 수정 없이 새 데이터에도 작동")

# ============================================================================
# 7. 요약
# ============================================================================

print("\n" + "=" * 70)
print("🎉 완료!")
print("=" * 70)

print("\n📚 Property Chain의 장점 (검증 완료):")
print("  ✅ 기존 데이터 그대로 사용")
print("  ✅ 한 번 정의 → 모든 데이터에 자동 적용")
print("  ✅ 새 데이터 추가해도 규칙 수정 불필요")
print("  ✅ 복잡한 체인 → 간단한 쿼리")
print("  ✅ 스케일 가능")

print("\n📁 생성된 파일:")
print("  - examples/game_chain.ttl (Property Chain 정의)")
if reasoner_success:
    print("  - examples/game_chain_turtle_inferred.owl (추론 결과)")

if reasoner_success and (excalibur.obtainedFromMonster or len(results1) > 0):
    print("\n✅ 온톨로지로 복잡한 구조를 처리할 수 있습니다!")
    print("   기존 데이터 변경 없이 Property Chain만 추가하면 됩니다.")
else:
    print("\n⚠️  Property Chain 추론 실패")
    print("   Reasoner 또는 Owlready2 제한")
