"""
Reasoning과 SPARQL 쿼리 실습 (간단 버전)

Property Chain은 제외하고 핵심 기능만 포함:
1. 클래스 계층 추론
2. 제약 조건 기반 자동 분류
3. SPARQL 쿼리
"""

from owlready2 import *

print("=" * 70)
print("🧠 Reasoning과 SPARQL 쿼리 실습")
print("=" * 70)
print()

# ============================================================================
# 1. 온톨로지 생성
# ============================================================================

print("📦 1. 온톨로지 생성 중...")
print("-" * 70)

onto = get_ontology("http://example.org/game_reasoning.owl")

with onto:
    # === 클래스 ===
    class Item(Thing):
        pass

    class Equipment(Item):
        pass

    class Weapon(Equipment):
        pass

    class Sword(Weapon):
        pass

    class Bow(Weapon):
        pass

    class Armor(Equipment):
        pass

    class Consumable(Item):
        pass

    class Monster(Thing):
        pass

    class BossMonster(Monster):
        """보스 몬스터 (자동 분류될 예정)"""
        pass

    class Shop(Thing):
        pass

    # === Object Properties ===
    class droppedBy(ObjectProperty):
        domain = [Item]
        range = [Monster]

    class soldAt(ObjectProperty):
        domain = [Item]
        range = [Shop]

    # === Data Properties ===
    class hasLevel(DataProperty, FunctionalProperty):
        domain = [Thing]
        range = [int]

    class hasAttack(DataProperty, FunctionalProperty):
        domain = [Weapon]
        range = [int]

    class hasHP(DataProperty, FunctionalProperty):
        domain = [Monster]
        range = [int]

    class hasPrice(DataProperty, FunctionalProperty):
        domain = [Item]
        range = [int]

    # === 자동 분류 클래스 ===
    class RareItem(Item):
        """희귀 아이템 (보스가 드랍)"""
        pass

    class PowerfulWeapon(Weapon):
        """강력한 무기 (공격력 100 이상)"""
        pass

# 🔥 제약 조건 설정 (클래스 정의 후)
print("  ✓ 기본 클래스 정의 완료")

# "레벨 50 이상 몬스터는 보스다"
BossMonster.equivalent_to = [Monster & (hasLevel >= 50)]
print("  ✓ BossMonster 제약 조건: 레벨 >= 50")

# "보스가 드랍하는 아이템은 희귀하다"
RareItem.equivalent_to = [Item & droppedBy.some(BossMonster)]
print("  ✓ RareItem 제약 조건: 보스가 드랍")

# "공격력 100 이상 무기는 강력하다"
PowerfulWeapon.equivalent_to = [Weapon & (hasAttack >= 100)]
print("  ✓ PowerfulWeapon 제약 조건: 공격력 >= 100")

# ============================================================================
# 2. 인스턴스 생성
# ============================================================================

print("\n📦 2. 인스턴스 생성 중...")
print("-" * 70)

with onto:
    # === 아이템 ===
    excalibur = Sword("Excalibur")
    excalibur.hasLevel = 50
    excalibur.hasAttack = 150
    excalibur.hasPrice = 10000

    dragon_bow = Bow("DragonBow")
    dragon_bow.hasLevel = 45
    dragon_bow.hasAttack = 120

    iron_sword = Sword("IronSword")
    iron_sword.hasLevel = 10
    iron_sword.hasAttack = 30

    wooden_bow = Bow("WoodenBow")
    wooden_bow.hasLevel = 1
    wooden_bow.hasAttack = 15

    health_potion = Consumable("HealthPotion")
    health_potion.hasLevel = 1
    health_potion.hasPrice = 50

    # === 몬스터 ===
    # 보스 몬스터 (레벨 50 이상)
    dragon = Monster("Dragon")
    dragon.hasLevel = 55  # ← BossMonster로 자동 분류될 예정!
    dragon.hasHP = 5000

    dragon_king = Monster("DragonKing")
    dragon_king.hasLevel = 70
    dragon_king.hasHP = 10000

    # 일반 몬스터
    slime = Monster("Slime")
    slime.hasLevel = 5
    slime.hasHP = 50

    goblin = Monster("Goblin")
    goblin.hasLevel = 15
    goblin.hasHP = 100

    # === 상점 ===
    weapon_shop = Shop("WeaponShop")
    general_store = Shop("GeneralStore")

    # === 관계 설정 ===
    excalibur.droppedBy = [dragon]
    excalibur.soldAt = [weapon_shop]

    dragon_bow.droppedBy = [dragon]

    iron_sword.droppedBy = [goblin]
    iron_sword.soldAt = [weapon_shop]

    wooden_bow.soldAt = [weapon_shop]

    health_potion.soldAt = [general_store]

print("  ✓ 아이템 5개 생성")
print("  ✓ 몬스터 4개 생성 (보스 후보 2개, 일반 2개)")
print("  ✓ 상점 2개 생성")
print("  ✓ 관계 설정 완료")

# 저장
onto.save(file="examples/game_reasoning.owl", format="rdfxml")
print("  ✓ 저장: examples/game_reasoning.owl")

# ============================================================================
# 3. Reasoner 실행 전 상태
# ============================================================================

print("\n📊 3. Reasoner 실행 전 상태")
print("-" * 70)

print("\n현재 Dragon의 타입:")
print(f"  - {dragon.is_a}")
print("  → BossMonster로 분류되지 않음 (명시적으로 Monster만)")

print("\nExcalibur의 타입:")
print(f"  - {excalibur.is_a}")
print("  → RareItem, PowerfulWeapon으로 분류되지 않음")

# ============================================================================
# 4. Reasoner 실행
# ============================================================================

print("\n🧠 4. Reasoner 실행 중...")
print("-" * 70)

reasoner_success = False

# HermiT Reasoner 시도
print("  시도 1: HermiT Reasoner...")
try:
    # 🔥 핵심: with onto 블록 안에서 추론하면 결과가 온톨로지에 저장됨
    with onto:
        sync_reasoner_hermit(infer_property_values=True, debug=False)
    print("✅ HermiT Reasoner 실행 완료!")
    reasoner_success = True
except Exception as e:
    print(f"  ❌ HermiT 실패: {str(e)[:80]}")

    # Pellet Reasoner 시도
    if not reasoner_success:
        print("\n  시도 2: Pellet Reasoner...")
        try:
            with onto:
                sync_reasoner_pellet(infer_property_values=True, debug=False)
            print("✅ Pellet Reasoner 실행 완료!")
            reasoner_success = True
        except Exception as e:
            print(f"  ❌ Pellet 실패: {str(e)[:80]}")
            print("\n⚠️  Java 버전 문제일 수 있습니다.")
            print("   SPARQL 쿼리는 계속 진행합니다.")

# ============================================================================
# 4-1. 추론 결과 저장 (Offline Reasoning Pattern)
# ============================================================================

if reasoner_success:
    print("\n💾 4-1. 추론 결과 저장...")
    print("-" * 70)

    # 추론 결과를 포함하여 저장 (with onto 블록 덕분에 추론된 타입 포함)
    onto.save(file="examples/game_reasoning_inferred.owl", format="rdfxml")
    print("  ✓ 추론 결과 저장: examples/game_reasoning_inferred.owl")
    print("  ✓ 추론된 타입 (RareItem, PowerfulWeapon 등)이 파일에 포함됨")
    print("  ✓ SPARQL 쿼리에서도 추론된 타입을 사용 가능")

# ============================================================================
# 5. Reasoner 실행 후 상태
# ============================================================================

if reasoner_success:
    print("\n🔮 5. Reasoner 실행 후 추론 결과")
    print("-" * 70)

    print("\n✨ 자동 분류 결과:")

    print("\n1️⃣ Dragon (레벨 55):")
    print(f"  추론된 타입: {dragon.INDIRECT_is_a}")
    if BossMonster in dragon.INDIRECT_is_a:
        print("  ✅ BossMonster로 자동 분류됨! (레벨 >= 50)")
    else:
        print("  ⚠️  BossMonster로 분류되지 않음")

    print("\n2️⃣ DragonKing (레벨 70):")
    print(f"  추론된 타입: {dragon_king.INDIRECT_is_a}")
    if BossMonster in dragon_king.INDIRECT_is_a:
        print("  ✅ BossMonster로 자동 분류됨!")

    print("\n3️⃣ Slime (레벨 5):")
    print(f"  추론된 타입: {slime.INDIRECT_is_a}")
    if BossMonster in slime.INDIRECT_is_a:
        print("  ❌ 잘못 분류됨!")
    else:
        print("  ✅ BossMonster로 분류되지 않음 (정상)")

    print("\n4️⃣ Excalibur:")
    print(f"  추론된 타입: {excalibur.INDIRECT_is_a}")
    if RareItem in excalibur.INDIRECT_is_a:
        print("  ✅ RareItem으로 자동 분류됨! (보스가 드랍)")
    if PowerfulWeapon in excalibur.INDIRECT_is_a:
        print("  ✅ PowerfulWeapon으로 자동 분류됨! (공격력 >= 100)")

    print("\n5️⃣ DragonBow:")
    print(f"  추론된 타입: {dragon_bow.INDIRECT_is_a}")
    if RareItem in dragon_bow.INDIRECT_is_a:
        print("  ✅ RareItem으로 자동 분류됨!")
    if PowerfulWeapon in dragon_bow.INDIRECT_is_a:
        print("  ✅ PowerfulWeapon으로 자동 분류됨!")

# ============================================================================
# 6. SPARQL 쿼리
# ============================================================================

print("\n" + "=" * 70)
print("🔍 6. SPARQL 쿼리 실습")
print("=" * 70)

# 쿼리 1: 모든 무기
print("\n📝 쿼리 1: 모든 무기 (클래스 계층 포함)")
print("-" * 70)
query1 = """
    PREFIX game: <http://example.org/game_reasoning.owl#>
    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

    SELECT DISTINCT ?weapon ?level ?attack
    WHERE {
        ?weapon rdf:type ?type .
        ?type rdfs:subClassOf* game:Weapon .
        OPTIONAL { ?weapon game:hasLevel ?level }
        OPTIONAL { ?weapon game:hasAttack ?attack }
    }
    ORDER BY DESC(?attack)
"""
results = list(default_world.sparql(query1))
print(f"결과 ({len(results)}개):")
for weapon, level, attack in results:
    print(f"  - {weapon.name}: 레벨 {level}, 공격력 {attack}")

# 쿼리 2: 보스 몬스터 (추론 후에만 정확)
print("\n📝 쿼리 2: 보스 몬스터 (레벨 50 이상)")
print("-" * 70)
query2 = """
    PREFIX game: <http://example.org/game_reasoning.owl#>
    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>

    SELECT ?monster ?level ?hp
    WHERE {
        ?monster rdf:type game:BossMonster .
        ?monster game:hasLevel ?level .
        ?monster game:hasHP ?hp .
    }
    ORDER BY DESC(?level)
"""
results = list(default_world.sparql(query2))
print(f"결과 ({len(results)}개):")
if results:
    for monster, level, hp in results:
        print(f"  - {monster.name}: 레벨 {level}, HP {hp}")
else:
    print("  (Reasoner 실행 후에 결과가 나타남)")

# 쿼리 3: 희귀 아이템
print("\n📝 쿼리 3: 희귀 아이템 (보스 드랍)")
print("-" * 70)
query3 = """
    PREFIX game: <http://example.org/game_reasoning.owl#>
    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>

    SELECT ?item ?level ?attack
    WHERE {
        ?item rdf:type game:RareItem .
        ?item game:hasLevel ?level .
        OPTIONAL { ?item game:hasAttack ?attack }
    }
"""
results = list(default_world.sparql(query3))
print(f"결과 ({len(results)}개):")
if results:
    for item, level, attack in results:
        attack_str = f", 공격력 {attack}" if attack else ""
        print(f"  - {item.name}: 레벨 {level}{attack_str}")
else:
    print("  (Reasoner 실행 후에 결과가 나타남)")

# 쿼리 4: 드래곤이 드랍하는 아이템
print("\n📝 쿼리 4: Dragon이 드랍하는 아이템")
print("-" * 70)
query4 = """
    PREFIX game: <http://example.org/game_reasoning.owl#>

    SELECT ?item ?level ?attack
    WHERE {
        ?item game:droppedBy game:Dragon .
        ?item game:hasLevel ?level .
        OPTIONAL { ?item game:hasAttack ?attack }
    }
"""
results = list(default_world.sparql(query4))
print(f"결과 ({len(results)}개):")
for item, level, attack in results:
    attack_str = f", 공격력 {attack}" if attack else ""
    print(f"  - {item.name}: 레벨 {level}{attack_str}")

# 쿼리 5: 상점에서 구매 가능한 아이템
print("\n📝 쿼리 5: 상점 구매 가능 아이템")
print("-" * 70)
query5 = """
    PREFIX game: <http://example.org/game_reasoning.owl#>

    SELECT ?item ?shop ?price ?level
    WHERE {
        ?item game:soldAt ?shop .
        OPTIONAL { ?item game:hasPrice ?price }
        OPTIONAL { ?item game:hasLevel ?level }
    }
    ORDER BY ?level
"""
results = list(default_world.sparql(query5))
print(f"결과 ({len(results)}개):")
for item, shop, price, level in results:
    price_str = f"{price}골드" if price else "N/A"
    print(f"  - {item.name}: {shop.name}, 레벨 {level}, {price_str}")

# 쿼리 6: 복잡한 쿼리
print("\n📝 쿼리 6: 보스 드랍 + 상점 구매 가능")
print("-" * 70)
query6 = """
    PREFIX game: <http://example.org/game_reasoning.owl#>
    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>

    SELECT ?item ?boss ?shop ?price
    WHERE {
        ?item game:droppedBy ?boss .
        ?item game:soldAt ?shop .
        ?boss game:hasLevel ?bossLevel .
        OPTIONAL { ?item game:hasPrice ?price }
        FILTER (?bossLevel >= 50)
    }
"""
results = list(default_world.sparql(query6))
print(f"결과 ({len(results)}개):")
if results:
    for item, boss, shop, price in results:
        price_str = f"{price}골드" if price else "N/A"
        print(f"  - {item.name}: {boss.name} 드랍, {shop.name}에서 {price_str}")
else:
    print("  (조건에 맞는 아이템 없음)")

# ============================================================================
# 7. 요약
# ============================================================================

print("\n" + "=" * 70)
print("🎉 완료!")
print("=" * 70)

print("\n📚 배운 내용:")
print("  1. ✅ 제약 조건 기반 자동 분류")
print("     - BossMonster: 레벨 >= 50")
print("     - RareItem: 보스가 드랍")
print("     - PowerfulWeapon: 공격력 >= 100")
print("  2. ✅ Reasoner 실행 및 추론 결과 확인")
print("  3. ✅ SPARQL 쿼리 (기본 SELECT, FILTER, OPTIONAL)")

print("\n📁 생성된 파일:")
print("  - examples/game_reasoning.owl")

print("\n다음 단계:")
print("  1. ✅ WebVOWL로 game_reasoning.owl 시각화")
print("  2. 더 복잡한 쿼리 작성 연습")
print("  3. 실제 게임 XML 데이터 변환")
print("  4. LLM과 통합 (Phase 5)")
