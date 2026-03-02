"""
Reasoning과 SPARQL 쿼리 실습

이 스크립트는:
1. 온톨로지 로드
2. 추론 규칙 추가
3. Reasoner 실행 (추론)
4. SPARQL 쿼리 실행

실습 내용:
- 클래스 계층 추론
- Property Chain 추론
- 제약 조건 기반 자동 분류
- 다양한 SPARQL 쿼리
"""

from owlready2 import *

print("=" * 70)
print("🧠 Reasoning과 SPARQL 쿼리 실습")
print("=" * 70)
print()

# ============================================================================
# 1. 온톨로지 생성 및 데이터 정의
# ============================================================================

print("📦 1. 온톨로지 생성 중...")
print("-" * 70)

onto = get_ontology("http://example.org/game_reasoning.owl")

with onto:
    # === 클래스 정의 ===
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

    class Potion(Consumable):
        pass

    class Monster(Thing):
        pass

    class Boss(Monster):
        """보스 몬스터 - 나중에 자동 분류될 예정"""
        pass

    class Shop(Thing):
        pass

    class DropTable(Thing):
        """드랍 테이블 (중간 노드)"""
        pass

    # === Object Properties ===
    class droppedBy(ObjectProperty):
        domain = [Item]
        range = [Monster]

    class soldAt(ObjectProperty):
        domain = [Item]
        range = [Shop]

    class inDropTable(ObjectProperty):
        """아이템이 포함된 드랍테이블"""
        domain = [Item]
        range = [DropTable]

    class belongsTo(ObjectProperty):
        """드랍테이블이 속한 몬스터"""
        domain = [DropTable]
        range = [Monster]

    # 🔥 Property Chain Axiom!
    # "아이템 → 드랍테이블 → 몬스터" 를 "아이템 → 몬스터"로 간소화
    class obtainedFromMonster(ObjectProperty):
        """Property Chain: inDropTable + belongsTo"""
        domain = [Item]
        range = [Monster]

# Property Chain은 클래스 정의 후에 설정
obtainedFromMonster.property_chain = [inDropTable, belongsTo]

with onto:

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

    # === 제약 조건으로 자동 분류 ===
    # 🔥 "레벨 50 이상 몬스터는 보스다"
    class BossMonster(Monster):
        pass

    # 🔥 "보스가 드랍하는 아이템은 희귀 아이템이다"
    class RareItem(Item):
        pass

    # 🔥 "공격력 100 이상 무기는 강력한 무기다"
    class PowerfulWeapon(Weapon):
        pass

# 제약 조건은 클래스 정의 후에 설정
BossMonster.equivalent_to = [Monster & (hasLevel >= 50)]
RareItem.equivalent_to = [Item & droppedBy.some(BossMonster)]
PowerfulWeapon.equivalent_to = [Weapon & (hasAttack >= 100)]

print("  ✓ 클래스 정의 완료")
print("  ✓ Object Properties 정의 완료 (Property Chain 포함)")
print("  ✓ Data Properties 정의 완료")
print("  ✓ 제약 조건 정의 완료 (자동 분류용)")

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

    health_potion = Potion("HealthPotion")
    health_potion.hasLevel = 1
    health_potion.hasPrice = 50

    # === 몬스터 ===
    # 보스 몬스터 (레벨 50 이상)
    dragon = Monster("Dragon")
    dragon.hasLevel = 55  # ← 레벨 50 이상이므로 BossMonster로 자동 분류될 예정!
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

    # === 드랍테이블 ===
    dragon_drop_table = DropTable("DragonDropTable")
    dragon_drop_table.belongsTo = [dragon]

    goblin_drop_table = DropTable("GoblinDropTable")
    goblin_drop_table.belongsTo = [goblin]

    # === 상점 ===
    weapon_shop = Shop("WeaponShop")
    general_store = Shop("GeneralStore")

    # === 관계 설정 ===
    # 직접 관계
    excalibur.droppedBy = [dragon]
    excalibur.soldAt = [weapon_shop]

    dragon_bow.droppedBy = [dragon]

    iron_sword.droppedBy = [goblin]
    iron_sword.soldAt = [weapon_shop]

    wooden_bow.soldAt = [weapon_shop]

    health_potion.soldAt = [general_store]

    # Property Chain 테스트용 (드랍테이블 경유)
    # wooden_bow를 드랍테이블을 통해 추가
    wooden_bow.inDropTable = [goblin_drop_table]
    # goblin_drop_table.belongsTo = [goblin] 은 이미 설정됨
    # → Reasoner가 wooden_bow.obtainedFromMonster = [goblin] 을 추론할 예정!

print("  ✓ 아이템 5개 생성")
print("  ✓ 몬스터 4개 생성 (보스 2개, 일반 2개)")
print("  ✓ 드랍테이블 2개 생성")
print("  ✓ 상점 2개 생성")
print("  ✓ 관계 설정 완료")

# 저장
onto.save(file="examples/game_reasoning.owl", format="rdfxml")
print("  ✓ 저장 완료: examples/game_reasoning.owl")

# ============================================================================
# 3. Reasoner 실행 전 상태 확인
# ============================================================================

print("\n📊 3. Reasoner 실행 전 상태")
print("-" * 70)

print("\n현재 Dragon의 타입:")
print(f"  - {dragon.is_a}")
print("  → BossMonster로 분류되지 않음 (명시적으로 Monster만 지정)")

print("\nExcalibur의 타입:")
print(f"  - {excalibur.is_a}")
print("  → RareItem으로 분류되지 않음 (아직 추론 안 됨)")

print("\nWoodenBow의 obtainedFromMonster:")
try:
    print(f"  - {wooden_bow.obtainedFromMonster}")
except AttributeError:
    print("  - [] (비어있음)")
print("  → Property Chain이 아직 추론되지 않음")

# ============================================================================
# 4. Reasoner 실행 (추론!)
# ============================================================================

print("\n🧠 4. Reasoner 실행 중...")
print("-" * 70)

try:
    # Pellet Reasoner 실행
    # infer_property_values=True: Property Chain 추론
    # infer_data_property_values=True: Data Property 추론
    sync_reasoner_pellet(
        infer_property_values=True,
        infer_data_property_values=True,
        debug=False
    )
    print("✅ Reasoner 실행 완료!")

except Exception as e:
    print(f"⚠️  Reasoner 실행 실패: {e}")
    print("\n💡 Reasoner 없이도 SPARQL 쿼리는 가능합니다.")
    print("   (단, 추론 결과는 볼 수 없습니다)")

# ============================================================================
# 5. Reasoner 실행 후 상태 확인 (추론 결과!)
# ============================================================================

print("\n🔮 5. Reasoner 실행 후 추론 결과")
print("-" * 70)

print("\n✨ 자동 분류 결과:")

print("\n1️⃣ Dragon의 타입 (레벨 55):")
print(f"  명시적: Monster")
print(f"  추론됨: {dragon.INDIRECT_is_a}")
if BossMonster in dragon.INDIRECT_is_a:
    print("  ✅ BossMonster로 자동 분류됨! (레벨 >= 50)")
else:
    print("  ⚠️ BossMonster로 분류되지 않음 (Reasoner 실행 확인)")

print("\n2️⃣ DragonKing의 타입 (레벨 70):")
print(f"  추론됨: {dragon_king.INDIRECT_is_a}")
if BossMonster in dragon_king.INDIRECT_is_a:
    print("  ✅ BossMonster로 자동 분류됨!")

print("\n3️⃣ Slime의 타입 (레벨 5):")
print(f"  추론됨: {slime.INDIRECT_is_a}")
if BossMonster in slime.INDIRECT_is_a:
    print("  ❌ BossMonster로 분류됨 (잘못됨!)")
else:
    print("  ✅ BossMonster로 분류되지 않음 (올바름)")

print("\n4️⃣ Excalibur의 타입:")
print(f"  추론됨: {excalibur.INDIRECT_is_a}")
if RareItem in excalibur.INDIRECT_is_a:
    print("  ✅ RareItem으로 자동 분류됨! (보스가 드랍)")
else:
    print("  ⚠️ RareItem으로 분류되지 않음")

print("\n5️⃣ DragonBow의 타입:")
print(f"  추론됨: {dragon_bow.INDIRECT_is_a}")
if RareItem in dragon_bow.INDIRECT_is_a:
    print("  ✅ RareItem으로 자동 분류됨!")

print("\n6️⃣ Excalibur의 타입 (공격력 150):")
if PowerfulWeapon in excalibur.INDIRECT_is_a:
    print("  ✅ PowerfulWeapon으로 자동 분류됨! (공격력 >= 100)")

print("\n7️⃣ WoodenBow의 obtainedFromMonster (Property Chain):")
print(f"  - {wooden_bow.obtainedFromMonster}")
if wooden_bow.obtainedFromMonster:
    print(f"  ✅ Property Chain 추론 성공!")
    print(f"     inDropTable → belongsTo = obtainedFromMonster")
else:
    print("  ⚠️ Property Chain 추론 안 됨")

# ============================================================================
# 6. SPARQL 쿼리 실습
# ============================================================================

print("\n" + "=" * 70)
print("🔍 6. SPARQL 쿼리 실습")
print("=" * 70)

# 쿼리 1: 모든 보스 몬스터
print("\n📝 쿼리 1: 모든 보스 몬스터 (레벨 50 이상)")
print("-" * 70)
query1 = """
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
print("SPARQL:")
print(query1)

results = list(default_world.sparql(query1))
print(f"\n결과 ({len(results)}개):")
for monster, level, hp in results:
    print(f"  - {monster.name}: 레벨 {level}, HP {hp}")

# 쿼리 2: 모든 희귀 아이템
print("\n📝 쿼리 2: 모든 희귀 아이템 (보스가 드랍)")
print("-" * 70)
query2 = """
    PREFIX game: <http://example.org/game_reasoning.owl#>
    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>

    SELECT ?item ?level ?attack
    WHERE {
        ?item rdf:type game:RareItem .
        ?item game:hasLevel ?level .
        OPTIONAL { ?item game:hasAttack ?attack }
    }
    ORDER BY DESC(?attack)
"""
results = list(default_world.sparql(query2))
print(f"\n결과 ({len(results)}개):")
for item, level, attack in results:
    attack_str = f"공격력 {attack}" if attack else "N/A"
    print(f"  - {item.name}: 레벨 {level}, {attack_str}")

# 쿼리 3: 강력한 무기
print("\n📝 쿼리 3: 강력한 무기 (공격력 100 이상)")
print("-" * 70)
query3 = """
    PREFIX game: <http://example.org/game_reasoning.owl#>
    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>

    SELECT ?weapon ?attack ?level
    WHERE {
        ?weapon rdf:type game:PowerfulWeapon .
        ?weapon game:hasAttack ?attack .
        ?weapon game:hasLevel ?level .
    }
    ORDER BY DESC(?attack)
"""
results = list(default_world.sparql(query3))
print(f"\n결과 ({len(results)}개):")
for weapon, attack, level in results:
    print(f"  - {weapon.name}: 공격력 {attack}, 레벨 {level}")

# 쿼리 4: 특정 몬스터가 드랍하는 아이템
print("\n📝 쿼리 4: Dragon이 드랍하는 아이템")
print("-" * 70)
query4 = """
    PREFIX game: <http://example.org/game_reasoning.owl#>

    SELECT ?item ?type ?level
    WHERE {
        ?item game:droppedBy game:Dragon .
        ?item rdf:type ?type .
        ?item game:hasLevel ?level .
        FILTER (?type != <http://www.w3.org/2002/07/owl#NamedIndividual>)
    }
"""
results = list(default_world.sparql(query4))
print(f"\n결과 ({len(results)}개):")
for item, item_type, level in results:
    print(f"  - {item.name}: {item_type.name}, 레벨 {level}")

# 쿼리 5: Property Chain 확인
print("\n📝 쿼리 5: obtainedFromMonster로 얻을 수 있는 아이템 (Property Chain)")
print("-" * 70)
query5 = """
    PREFIX game: <http://example.org/game_reasoning.owl#>

    SELECT ?item ?monster
    WHERE {
        ?item game:obtainedFromMonster ?monster .
    }
"""
results = list(default_world.sparql(query5))
print(f"\n결과 ({len(results)}개):")
for item, monster in results:
    print(f"  - {item.name} ← {monster.name}")

# 쿼리 6: 상점에서 살 수 있고 레벨 20 이하인 아이템
print("\n📝 쿼리 6: 상점 구매 가능 + 레벨 20 이하 아이템")
print("-" * 70)
query6 = """
    PREFIX game: <http://example.org/game_reasoning.owl#>

    SELECT ?item ?shop ?level ?price
    WHERE {
        ?item game:soldAt ?shop .
        ?item game:hasLevel ?level .
        OPTIONAL { ?item game:hasPrice ?price }
        FILTER (?level <= 20)
    }
    ORDER BY ?level
"""
results = list(default_world.sparql(query6))
print(f"\n결과 ({len(results)}개):")
for item, shop, level, price in results:
    price_str = f"{price}골드" if price else "N/A"
    print(f"  - {item.name}: {shop.name}, 레벨 {level}, {price_str}")

# 쿼리 7: 복잡한 쿼리 - 보스 드랍 무기 중 상점에서도 구매 가능한 것
print("\n📝 쿼리 7: 보스 드랍 무기 중 상점 구매 가능")
print("-" * 70)
query7 = """
    PREFIX game: <http://example.org/game_reasoning.owl#>
    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>

    SELECT ?weapon ?boss ?shop ?price
    WHERE {
        ?weapon rdf:type game:Weapon .
        ?weapon game:droppedBy ?boss .
        ?weapon game:soldAt ?shop .
        ?weapon game:hasPrice ?price .
        ?boss rdf:type game:BossMonster .
    }
"""
results = list(default_world.sparql(query7))
print(f"\n결과 ({len(results)}개):")
for weapon, boss, shop, price in results:
    print(f"  - {weapon.name}: {boss.name} 드랍, {shop.name}에서 {price}골드")

# ============================================================================
# 7. 요약
# ============================================================================

print("\n" + "=" * 70)
print("🎉 완료!")
print("=" * 70)

print("\n📚 배운 내용:")
print("  1. ✅ Property Chain Axiom - 복잡한 경로를 간소화")
print("  2. ✅ 제약 조건 기반 자동 분류 - BossMonster, RareItem, PowerfulWeapon")
print("  3. ✅ Reasoner 실행 - 자동 추론")
print("  4. ✅ SPARQL 쿼리 - 다양한 패턴")

print("\n🔍 추론된 내용:")
print("  - Dragon, DragonKing → BossMonster (레벨 >= 50)")
print("  - Excalibur, DragonBow → RareItem (보스 드랍)")
print("  - Excalibur, DragonBow → PowerfulWeapon (공격력 >= 100)")
print("  - WoodenBow → obtainedFromMonster Goblin (Property Chain)")

print("\n📁 생성된 파일:")
print("  - examples/game_reasoning.owl")

print("\n다음 단계:")
print("  1. WebVOWL로 game_reasoning.owl 시각화")
print("  2. 더 복잡한 추론 규칙 추가")
print("  3. 실제 게임 데이터로 확장")
print("  4. LLM과 통합 (Phase 5)")
