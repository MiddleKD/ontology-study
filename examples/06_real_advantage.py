"""
온톨로지의 진짜 장점: 자동 분류 (Automatic Classification)

Neo4j vs 온톨로지 비교:
  Neo4j: 쿼리마다 조건 반복, 데이터에 레이블 수동 추가
  온톨로지: 조건 한 번 정의 → 자동 분류 → 모든 쿼리 간단
"""

from owlready2 import *

print("=" * 70)
print("🎯 온톨로지의 진짜 장점: 자동 분류")
print("=" * 70)
print()

# ============================================================================
# 1. 온톨로지 생성
# ============================================================================

print("📦 1. 온톨로지 생성")
print("-" * 70)

onto = get_ontology("http://example.org/game_advantage.owl")

with onto:
    # === 기본 클래스 ===
    class Item(Thing):
        pass

    class Weapon(Item):
        pass

    class Monster(Thing):
        pass

    # === 속성 ===
    class droppedBy(ObjectProperty):
        domain = [Item]
        range = [Monster]

    class hasLevel(DataProperty, FunctionalProperty):
        domain = [Thing]
        range = [int]

    class hasAttack(DataProperty, FunctionalProperty):
        domain = [Weapon]
        range = [int]

    class hasHP(DataProperty, FunctionalProperty):
        domain = [Monster]
        range = [int]

    # ========================================
    # 🔥 핵심: 조건만 정의 (한 번만!)
    # ========================================

    class BossMonster(Monster):
        """보스 몬스터: 레벨 50 이상"""
        pass

    class RareItem(Item):
        """희귀 아이템: 보스가 드랍"""
        pass

    class PowerfulWeapon(Weapon):
        """강력한 무기: 공격력 100 이상"""
        pass

    class PlayerLevel50Obtainable(Item):
        """레벨 50 플레이어가 획득 가능한 아이템"""
        pass

    class RecommendedItem(Item):
        """추천 아이템: 획득 가능 + 희귀 + 강력"""
        pass

print("  ✓ 기본 클래스 정의")

# 조건 정의 (클래스 외부)
BossMonster.equivalent_to = [Monster & (hasLevel >= 50)]
print("  ✓ BossMonster = Monster & (level >= 50)")

RareItem.equivalent_to = [Item & droppedBy.some(BossMonster)]
print("  ✓ RareItem = Item & droppedBy.some(BossMonster)")

PowerfulWeapon.equivalent_to = [Weapon & (hasAttack >= 100)]
print("  ✓ PowerfulWeapon = Weapon & (attack >= 100)")

PlayerLevel50Obtainable.equivalent_to = [
    Item &
    (hasLevel <= 50) &
    droppedBy.some(Monster & (hasLevel <= 55))
]
print("  ✓ PlayerLevel50Obtainable = 획득 가능 조건")

RecommendedItem.equivalent_to = [
    PlayerLevel50Obtainable &
    RareItem &
    PowerfulWeapon
]
print("  ✓ RecommendedItem = 모든 조건 만족")

# ============================================================================
# 2. 데이터 생성 (조건 명시 없이 기본 정보만)
# ============================================================================

print("\n📦 2. 데이터 생성 (기본 정보만)")
print("-" * 70)

with onto:
    # 몬스터 (레벨만 설정, "보스"라고 명시 안 함)
    dragon = Monster("Dragon")
    dragon.hasLevel = 55  # ← 이게 50 이상이니 자동으로 BossMonster가 될 것
    dragon.hasHP = 5000

    troll = Monster("Troll")
    troll.hasLevel = 30  # ← 보스 아님
    troll.hasHP = 1500

    goblin = Monster("Goblin")
    goblin.hasLevel = 15
    goblin.hasHP = 100

    dragon_king = Monster("DragonKing")
    dragon_king.hasLevel = 70  # ← 보스
    dragon_king.hasHP = 10000

    # 아이템 (카테고리 명시 없이 기본 정보만)
    excalibur = Weapon("Excalibur")
    excalibur.hasLevel = 50
    excalibur.hasAttack = 150  # ← 100 이상이니 PowerfulWeapon
    excalibur.droppedBy = [dragon]  # ← 보스 드랍이니 RareItem

    legendary_sword = Weapon("LegendarySword")
    legendary_sword.hasLevel = 60  # ← 레벨 50 초과, 획득 불가
    legendary_sword.hasAttack = 200
    legendary_sword.droppedBy = [dragon_king]

    steel_axe = Weapon("SteelAxe")
    steel_axe.hasLevel = 25
    steel_axe.hasAttack = 80  # ← 100 미만, PowerfulWeapon 아님
    steel_axe.droppedBy = [troll]

    iron_sword = Weapon("IronSword")
    iron_sword.hasLevel = 10
    iron_sword.hasAttack = 30
    iron_sword.droppedBy = [goblin]

    dragon_bow = Weapon("DragonBow")
    dragon_bow.hasLevel = 45
    dragon_bow.hasAttack = 120  # ← PowerfulWeapon
    dragon_bow.droppedBy = [dragon]  # ← RareItem

print("  ✓ 몬스터 4개 생성 (레벨만 설정)")
print("  ✓ 아이템 5개 생성 (기본 정보만)")
print("  ✓ 카테고리 명시 안 함!")

onto.save(file="examples/game_advantage.owl", format="rdfxml")

# ============================================================================
# 3. Reasoner 실행 전
# ============================================================================

print("\n📊 3. Reasoner 실행 전")
print("-" * 70)

print("\nDragon (레벨 55):")
print(f"  is_a: {dragon.is_a}")
print("  → Monster만 명시")

print("\nExcalibur (레벨 50, 공격력 150):")
print(f"  is_a: {excalibur.is_a}")
print("  → Weapon만 명시")

# ============================================================================
# 4. Reasoner 실행
# ============================================================================

print("\n🧠 4. Reasoner 실행 (자동 분류)")
print("-" * 70)

with onto:
    sync_reasoner_hermit(infer_property_values=True, debug=False)

print("✅ Reasoner 완료")

# ============================================================================
# 5. Reasoner 실행 후: 자동 분류 확인
# ============================================================================

print("\n🔮 5. 자동 분류 결과")
print("-" * 70)

print("\n✨ 몬스터 자동 분류:")
print(f"\n1️⃣ Dragon (레벨 55):")
print(f"  INDIRECT_is_a: {dragon.INDIRECT_is_a}")
if BossMonster in dragon.INDIRECT_is_a:
    print("  ✅ 자동으로 BossMonster로 분류됨!")
    print("     (레벨 >= 50 조건 만족)")

print(f"\n2️⃣ Troll (레벨 30):")
if BossMonster in troll.INDIRECT_is_a:
    print("  ❌ 잘못 분류됨")
else:
    print("  ✅ BossMonster 아님 (정상)")

print("\n✨ 아이템 자동 분류:")
print(f"\n3️⃣ Excalibur:")
print(f"  INDIRECT_is_a: {excalibur.INDIRECT_is_a}")
if RareItem in excalibur.INDIRECT_is_a:
    print("  ✅ 자동으로 RareItem으로 분류!")
if PowerfulWeapon in excalibur.INDIRECT_is_a:
    print("  ✅ 자동으로 PowerfulWeapon으로 분류!")
if PlayerLevel50Obtainable in excalibur.INDIRECT_is_a:
    print("  ✅ 자동으로 PlayerLevel50Obtainable로 분류!")
if RecommendedItem in excalibur.INDIRECT_is_a:
    print("  ✅ 자동으로 RecommendedItem으로 분류!")
    print("     (모든 조건 만족)")

print(f"\n4️⃣ LegendarySword (레벨 60):")
if PlayerLevel50Obtainable in legendary_sword.INDIRECT_is_a:
    print("  ❌ 잘못 분류됨")
else:
    print("  ✅ PlayerLevel50Obtainable 아님")
    print("     (레벨 50 초과, 획득 불가)")

print(f"\n5️⃣ SteelAxe (공격력 80):")
if PowerfulWeapon in steel_axe.INDIRECT_is_a:
    print("  ❌ 잘못 분류됨")
else:
    print("  ✅ PowerfulWeapon 아님")
    print("     (공격력 < 100)")

# 저장
onto.save(file="examples/game_advantage_inferred.owl", format="rdfxml")

# ============================================================================
# 6. 쿼리 비교
# ============================================================================

print("\n" + "=" * 70)
print("🔍 6. 쿼리 비교: Neo4j vs 온톨로지")
print("=" * 70)

print("\n📝 쿼리 1: 레벨 50 플레이어가 획득 가능한 아이템")
print("-" * 70)

print("\nNeo4j (복잡):")
print("""
MATCH (item:Item)-[:DROPPED_BY]->(monster:Monster)
WHERE item.level <= 50
  AND monster.level <= 55
RETURN item.name
""")

print("온톨로지 (간단):")
print("""
SELECT ?item WHERE {
  ?item rdf:type :PlayerLevel50Obtainable .
}
""")

query1 = """
    PREFIX : <http://example.org/game_advantage.owl#>
    SELECT ?item ?itemName ?itemLevel
    WHERE {
        ?item rdf:type :PlayerLevel50Obtainable ;
              :hasLevel ?itemLevel .
        OPTIONAL { ?item :hasAttack ?attack }
        BIND(COALESCE(?attack, 0) AS ?itemAttack)
        FILTER EXISTS { ?item :hasAttack ?attack }
    }
    ORDER BY DESC(?itemAttack)
"""
# Workaround for optional binding
query1_simple = """
    PREFIX : <http://example.org/game_advantage.owl#>
    SELECT ?item
    WHERE {
        ?item rdf:type :PlayerLevel50Obtainable .
    }
"""
results1 = list(default_world.sparql(query1_simple))
print(f"\n결과 ({len(results1)}개):")
for item, in results1:
    print(f"  - {item.name} (레벨 {item.hasLevel})")

print("\n📝 쿼리 2: 추천 아이템 (획득 가능 + 희귀 + 강력)")
print("-" * 70)

print("\nNeo4j (매우 복잡):")
print("""
MATCH (item:Item)-[:DROPPED_BY]->(monster:Monster)
WHERE item.level <= 50
  AND monster.level <= 55
  AND monster.level >= 50  // 보스
  AND item.attack >= 100    // 강력
RETURN item.name
""")

print("온톨로지 (간단):")
print("""
SELECT ?item WHERE {
  ?item rdf:type :RecommendedItem .
}
""")

query2 = """
    PREFIX : <http://example.org/game_advantage.owl#>
    SELECT ?item
    WHERE {
        ?item rdf:type :RecommendedItem .
    }
"""
results2 = list(default_world.sparql(query2))
print(f"\n결과 ({len(results2)}개):")
for item, in results2:
    print(f"  - {item.name}")
    print(f"    레벨 {item.hasLevel}, 공격력 {item.hasAttack}")

# ============================================================================
# 7. 조건 변경 시나리오
# ============================================================================

print("\n" + "=" * 70)
print("🔄 7. 조건 변경 시나리오")
print("=" * 70)

print("\n시나리오: '레벨 50 → 60으로 상향'")
print("-" * 70)

print("\n🔴 Neo4j 방식:")
print("  1. 모든 쿼리 찾기")
print("  2. WHERE item.level <= 50 → 60으로 변경")
print("  3. 모든 쿼리 테스트")
print("  → 쿼리가 100개면 100개 모두 수정!")

print("\n🟢 온톨로지 방식:")
print("  1. 정의만 수정:")
print("     PlayerLevel50Obtainable.equivalent_to = [")
print("       Item & (hasLevel <= 60)  // ← 여기만 변경")
print("       ...")
print("     ]")
print("  2. Reasoner 재실행")
print("  → 모든 쿼리 자동 업데이트!")

# ============================================================================
# 8. 새 카테고리 추가
# ============================================================================

print("\n" + "=" * 70)
print("🆕 8. 새 카테고리 추가")
print("=" * 70)

print("\n시나리오: '엘리트 아이템' 카테고리 추가")
print("-" * 70)

print("\n🔴 Neo4j 방식:")
print("  1. 조건에 맞는 모든 아이템 찾기 (쿼리 실행)")
print("  2. 각 아이템에 :EliteItem 레이블 추가")
print("  3. 데이터 업데이트")
print("  → 아이템 100만 개면 100만 번 업데이트!")

print("\n🟢 온톨로지 방식:")
print("  1. 정의만 추가:")

with onto:
    class EliteItem(Item):
        """엘리트 아이템: 레벨 40-60 + 엘리트 드랍"""
        pass

# 조건 정의
EliteItem.equivalent_to = [
    Item &
    (hasLevel >= 40) &
    (hasLevel <= 60) &
    droppedBy.some(Monster & (hasLevel >= 30) & (hasLevel < 50))
]

print("     EliteItem.equivalent_to = [...]")
print("  2. Reasoner 재실행")
print("  → 자동 분류!")

# Reasoner 재실행
with onto:
    sync_reasoner_hermit(infer_property_values=True, debug=False)

print(f"\n✅ SteelAxe (레벨 25, Troll 드랍):")
if EliteItem in steel_axe.INDIRECT_is_a:
    print("  자동으로 EliteItem으로 분류됨!")

# ============================================================================
# 9. 요약
# ============================================================================

print("\n" + "=" * 70)
print("🎉 요약: 온톨로지의 진짜 장점")
print("=" * 70)

print("\n📊 비교:")
print("┌─────────────────────┬──────────────────┬──────────────────┐")
print("│                     │ Neo4j            │ 온톨로지         │")
print("├─────────────────────┼──────────────────┼──────────────────┤")
print("│ 카테고리 정의       │ 쿼리마다 반복    │ 한 번만 정의     │")
print("│ 데이터 분류         │ 수동 레이블 추가 │ 자동 분류        │")
print("│ 조건 변경           │ 모든 쿼리 수정   │ 정의만 수정      │")
print("│ 새 카테고리         │ 데이터 업데이트  │ 정의만 추가      │")
print("│ 일관성              │ 수동 관리        │ 자동 보장        │")
print("└─────────────────────┴──────────────────┴──────────────────┘")

print("\n✅ 온톨로지의 핵심 장점:")
print("  1. 조건 한 번 정의 → 자동 분류")
print("  2. 쿼리 간단 (카테고리만 참조)")
print("  3. 조건 변경 시 정의만 수정")
print("  4. 일관성 자동 보장")
print("  5. 스케일 가능 (데이터 100만 개도 OK)")

print("\n🎯 언제 온톨로지를 쓸까?")
print("  ✅ 복잡한 분류 조건 (여러 조건 조합)")
print("  ✅ 조건이 자주 바뀜")
print("  ✅ 일관성이 중요")
print("  ✅ 카테고리가 많음")

print("\n🎯 언제 Neo4j를 쓸까?")
print("  ✅ 단순한 그래프 순회")
print("  ✅ 조건이 고정됨")
print("  ✅ 성능 최우선")

print("\n📁 생성된 파일:")
print("  - examples/game_advantage.owl")
print("  - examples/game_advantage_inferred.owl")
