"""
SWRL 규칙으로 복잡한 체인 관계 해결

Property Chain 대신 SWRL (Semantic Web Rule Language) 사용:
  아이템 → 드랍테이블 → 몬스터 체인을 규칙으로 정의

SWRL 규칙:
  Item(?i) ∧ inDropTable(?i, ?dt) ∧ droppedBy(?dt, ?m)
    → obtainedFromMonster(?i, ?m)
"""

from owlready2 import *

print("=" * 70)
print("🔗 SWRL 규칙으로 복잡한 체인 관계 해결")
print("=" * 70)
print()

# ============================================================================
# 1. 온톨로지 생성
# ============================================================================

print("📦 1. 온톨로지 생성 중...")
print("-" * 70)

onto = get_ontology("http://example.org/game_swrl.owl")

with onto:
    # === 클래스 ===
    class Item(Thing):
        pass

    class DropTable(Thing):
        pass

    class Monster(Thing):
        pass

    class MonsterRank(Thing):
        pass

    # === Object Properties ===
    class inDropTable(ObjectProperty):
        domain = [Item]
        range = [DropTable]

    class droppedBy(ObjectProperty):
        domain = [DropTable]
        range = [Monster]

    class hasRank(ObjectProperty):
        domain = [Monster]
        range = [MonsterRank]

    # 추론될 고수준 속성
    class obtainedFromMonster(ObjectProperty):
        domain = [Item]
        range = [Monster]

    class droppedByRank(ObjectProperty):
        domain = [Item]
        range = [MonsterRank]

    # === Data Properties ===
    class hasName(DataProperty, FunctionalProperty):
        domain = [Thing]
        range = [str]

    class hasLevel(DataProperty, FunctionalProperty):
        domain = [Thing]
        range = [int]

    class hasAttack(DataProperty, FunctionalProperty):
        domain = [Item]
        range = [int]

    class tier(DataProperty, FunctionalProperty):
        domain = [MonsterRank]
        range = [int]

print("  ✓ 클래스 및 속성 정의 완료")

# ============================================================================
# 2. SWRL 규칙 정의
# ============================================================================

print("\n🔗 2. SWRL 규칙 정의 중...")
print("-" * 70)

with onto:
    # 규칙 1: 2-hop 체인 (아이템 → 드랍테이블 → 몬스터)
    rule1 = Imp()
    rule1.set_as_rule("""
        Item(?i), inDropTable(?i, ?dt), droppedBy(?dt, ?m)
        -> obtainedFromMonster(?i, ?m)
    """)
    print("  ✓ 규칙 1: Item(?i) ∧ inDropTable(?i, ?dt) ∧ droppedBy(?dt, ?m)")
    print("           → obtainedFromMonster(?i, ?m)")

    # 규칙 2: 3-hop 체인 (아이템 → 드랍테이블 → 몬스터 → 등급)
    rule2 = Imp()
    rule2.set_as_rule("""
        Item(?i), inDropTable(?i, ?dt), droppedBy(?dt, ?m), hasRank(?m, ?r)
        -> droppedByRank(?i, ?r)
    """)
    print("  ✓ 규칙 2: Item(?i) ∧ ... ∧ hasRank(?m, ?r)")
    print("           → droppedByRank(?i, ?r)")

# ============================================================================
# 3. 인스턴스 생성
# ============================================================================

print("\n📦 3. 인스턴스 생성 중...")
print("-" * 70)

with onto:
    # 등급
    boss_rank = MonsterRank("BossRank")
    boss_rank.hasName = "Boss"
    boss_rank.tier = 3

    elite_rank = MonsterRank("EliteRank")
    elite_rank.hasName = "Elite"
    elite_rank.tier = 2

    # 몬스터
    dragon = Monster("Dragon")
    dragon.hasName = "Dragon"
    dragon.hasLevel = 55
    dragon.hasRank = [boss_rank]

    troll = Monster("Troll")
    troll.hasName = "Troll"
    troll.hasLevel = 30
    troll.hasRank = [elite_rank]

    goblin = Monster("Goblin")
    goblin.hasName = "Goblin"
    goblin.hasLevel = 15

    # 드랍테이블
    dragon_dt = DropTable("DragonDropTable")
    dragon_dt.hasName = "Dragon Drop Table"
    dragon_dt.droppedBy = [dragon]

    troll_dt = DropTable("TrollDropTable")
    troll_dt.hasName = "Troll Drop Table"
    troll_dt.droppedBy = [troll]

    goblin_dt = DropTable("GoblinDropTable")
    goblin_dt.hasName = "Goblin Drop Table"
    goblin_dt.droppedBy = [goblin]

    # 아이템
    excalibur = Item("Excalibur")
    excalibur.hasName = "Excalibur"
    excalibur.hasLevel = 50
    excalibur.hasAttack = 150
    excalibur.inDropTable = [dragon_dt]

    steel_axe = Item("SteelAxe")
    steel_axe.hasName = "Steel Axe"
    steel_axe.hasLevel = 25
    steel_axe.hasAttack = 80
    steel_axe.inDropTable = [troll_dt]

    iron_sword = Item("IronSword")
    iron_sword.hasName = "Iron Sword"
    iron_sword.hasLevel = 10
    iron_sword.hasAttack = 30
    iron_sword.inDropTable = [goblin_dt]

print("  ✓ 등급 2개, 몬스터 3개, 드랍테이블 3개, 아이템 3개 생성")

# 저장
onto.save(file="examples/game_swrl.owl", format="rdfxml")
print("  ✓ 저장: examples/game_swrl.owl")

# ============================================================================
# 4. Reasoner 실행 전
# ============================================================================

print("\n📊 4. Reasoner 실행 전 상태")
print("-" * 70)
print(f"\nExcalibur:")
print(f"  - inDropTable: {excalibur.inDropTable}")
print(f"  - obtainedFromMonster: {excalibur.obtainedFromMonster}")
print(f"  - droppedByRank: {excalibur.droppedByRank}")
print("  → SWRL 규칙 적용 전")

# ============================================================================
# 5. Reasoner 실행
# ============================================================================

print("\n🧠 5. Reasoner 실행 중 (SWRL 규칙 적용)...")
print("-" * 70)

try:
    with onto:
        # Pellet은 SWRL을 더 잘 지원함
        print("  시도: Pellet Reasoner (SWRL 지원)...")
        sync_reasoner_pellet(infer_property_values=True, infer_data_property_values=True, debug=False)
        print("✅ Pellet Reasoner 실행 완료!")
        reasoner_success = True
except Exception as e:
    print(f"  ❌ Pellet 실패: {str(e)[:100]}")

    # HermiT 시도
    try:
        print("\n  시도: HermiT Reasoner...")
        with onto:
            sync_reasoner_hermit(infer_property_values=True, debug=False)
        print("✅ HermiT Reasoner 실행 완료!")
        print("  ⚠️  HermiT는 SWRL을 완벽하게 지원하지 않을 수 있음")
        reasoner_success = True
    except Exception as e2:
        print(f"  ❌ HermiT도 실패: {str(e2)[:100]}")
        reasoner_success = False

# ============================================================================
# 6. Reasoner 실행 후
# ============================================================================

if reasoner_success:
    print("\n🔮 6. Reasoner 실행 후 결과")
    print("-" * 70)

    print(f"\n1️⃣ Excalibur:")
    print(f"  - obtainedFromMonster: {excalibur.obtainedFromMonster}")
    if excalibur.obtainedFromMonster:
        print("    ✅ SWRL 규칙 적용 성공!")
        for m in excalibur.obtainedFromMonster:
            print(f"       → {m.hasName}")

    print(f"  - droppedByRank: {excalibur.droppedByRank}")
    if excalibur.droppedByRank:
        print("    ✅ 3-hop SWRL 규칙 적용 성공!")
        for r in excalibur.droppedByRank:
            print(f"       → {r.hasName} (tier {r.tier})")

    print(f"\n2️⃣ SteelAxe:")
    print(f"  - obtainedFromMonster: {steel_axe.obtainedFromMonster}")
    print(f"  - droppedByRank: {steel_axe.droppedByRank}")

    # 저장
    onto.save(file="examples/game_swrl_inferred.owl", format="rdfxml")
    print("\n💾 저장: examples/game_swrl_inferred.owl")

# ============================================================================
# 7. SPARQL 쿼리
# ============================================================================

print("\n" + "=" * 70)
print("🔍 7. SPARQL 쿼리")
print("=" * 70)

print("\n📝 쿼리 1: 엑스칼리버를 드랍하는 몬스터")
query1 = """
    PREFIX game: <http://example.org/game_swrl.owl#>

    SELECT ?monster ?monsterName
    WHERE {
        game:Excalibur game:obtainedFromMonster ?monster .
        ?monster game:hasName ?monsterName .
    }
"""
results1 = list(default_world.sparql(query1))
print(f"결과 ({len(results1)}개):")
for monster, name in results1:
    print(f"  - {name}")

print("\n📝 쿼리 2: 보스 등급 몬스터가 드랍하는 아이템")
query2 = """
    PREFIX game: <http://example.org/game_swrl.owl#>

    SELECT ?item ?itemName
    WHERE {
        ?item game:droppedByRank game:BossRank ;
              game:hasName ?itemName .
    }
"""
results2 = list(default_world.sparql(query2))
print(f"결과 ({len(results2)}개):")
for item, name in results2:
    print(f"  - {name}")

# ============================================================================
# 8. 요약
# ============================================================================

print("\n" + "=" * 70)
print("🎉 완료!")
print("=" * 70)

print("\n📚 SWRL vs Property Chain:")
print("  Property Chain (OWL 2):")
print("    - 선언적 (declarative)")
print("    - OWL 표준")
print("    - Owlready2에서 지원 제한적")
print()
print("  SWRL 규칙:")
print("    - 명시적 규칙 기반")
print("    - Pellet Reasoner가 더 잘 지원")
print("    - 복잡한 조건 표현 가능")

if reasoner_success and (excalibur.obtainedFromMonster or len(results1) > 0):
    print("\n✅ SWRL 규칙으로 복잡한 체인 관계 해결 성공!")
    print("   온톨로지로 복잡한 구조를 처리할 수 있습니다.")
else:
    print("\n⚠️  SWRL 추론 실패 - Reasoner 제한")
    print("   대안: 수동으로 관계 추가 또는 애플리케이션 레벨 처리")

print("\n📁 생성된 파일:")
print("  - examples/game_swrl.owl")
if reasoner_success:
    print("  - examples/game_swrl_inferred.owl")
