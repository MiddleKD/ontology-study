"""
간단한 게임 아이템 온톨로지 예제

Phase 2.2 실습: 첫 번째 온톨로지 작성
- 클래스 계층 (Item > Equipment > Weapon)
- Object Property (droppedBy)
- Data Property (hasLevel)
- 인스턴스 생성 (Excalibur, Dragon)
"""

from owlready2 import *

# 온톨로지 생성
onto = get_ontology("http://example.org/game.owl")

with onto:
    # === 클래스 정의 ===

    print("📦 클래스 정의 중...")

    class Item(Thing):
        """게임 아이템 최상위 클래스"""
        pass

    class Equipment(Item):
        """장비 아이템"""
        pass

    class Weapon(Equipment):
        """무기"""
        pass

    class Sword(Weapon):
        """검"""
        pass

    class Armor(Equipment):
        """방어구"""
        pass

    class Consumable(Item):
        """소비 아이템"""
        pass

    class Monster(Thing):
        """몬스터"""
        pass

    class Shop(Thing):
        """상점"""
        pass

    # === Object Properties (객체 간 관계) ===

    print("🔗 Object Properties 정의 중...")

    class droppedBy(ObjectProperty):
        """아이템이 드랍되는 몬스터"""
        domain = [Item]
        range = [Monster]

    class soldAt(ObjectProperty):
        """아이템이 판매되는 상점"""
        domain = [Item]
        range = [Shop]

    # === Data Properties (속성 값) ===

    print("📊 Data Properties 정의 중...")

    class hasLevel(DataProperty, FunctionalProperty):
        """레벨 (정수, 각 개체는 하나의 레벨만 가짐)"""
        domain = [Thing]
        range = [int]

    class hasName(DataProperty):
        """이름 (문자열)"""
        domain = [Thing]
        range = [str]

    class hasAttack(DataProperty, FunctionalProperty):
        """공격력"""
        domain = [Weapon]
        range = [int]

    class hasDefense(DataProperty, FunctionalProperty):
        """방어력"""
        domain = [Armor]
        range = [int]

    class hasPrice(DataProperty, FunctionalProperty):
        """가격"""
        domain = [Item]
        range = [int]

    # === 인스턴스 생성 ===

    print("✨ 인스턴스 생성 중...")

    # 아이템들
    excalibur = Sword("Excalibur")
    excalibur.hasName.append("Excalibur")
    excalibur.hasName.append("엑스칼리버")
    excalibur.hasLevel = 50
    excalibur.hasAttack = 150
    excalibur.hasPrice = 10000

    dragon_bow = Weapon("DragonBow")
    dragon_bow.hasName.append("Dragon Bow")
    dragon_bow.hasName.append("드래곤의 활")
    dragon_bow.hasLevel = 45
    dragon_bow.hasAttack = 120

    iron_armor = Armor("IronArmor")
    iron_armor.hasName.append("Iron Armor")
    iron_armor.hasName.append("철갑옷")
    iron_armor.hasLevel = 30
    iron_armor.hasDefense = 80

    # 몬스터들
    dragon = Monster("Dragon")
    dragon.hasName.append("Dragon")
    dragon.hasName.append("드래곤")
    dragon.hasLevel = 55

    slime = Monster("Slime")
    slime.hasName.append("Slime")
    slime.hasName.append("슬라임")
    slime.hasLevel = 5

    # 상점
    weapon_shop = Shop("WeaponShop")
    weapon_shop.hasName.append("Weapon Shop")
    weapon_shop.hasName.append("무기 상점")

    # 관계 설정
    excalibur.droppedBy = [dragon]
    excalibur.soldAt = [weapon_shop]

    dragon_bow.droppedBy = [dragon]

    iron_armor.soldAt = [weapon_shop]

print("\n" + "="*60)
print("💾 온톨로지 저장 중...")
print("="*60)

# 파일로 저장
onto.save(file="examples/game.owl", format="rdfxml")
print("✅ 저장 완료: examples/game.owl")

print("\n" + "="*60)
print("🔍 온톨로지 내용 확인")
print("="*60)

print(f"\n📦 클래스 ({len(list(onto.classes()))}):")
for cls in list(onto.classes()):
    print(f"  - {cls.name}")

print(f"\n🔗 Object Properties ({len(list(onto.object_properties()))}):")
for prop in list(onto.object_properties()):
    print(f"  - {prop.name}")

print(f"\n📊 Data Properties ({len(list(onto.data_properties()))}):")
for prop in list(onto.data_properties()):
    print(f"  - {prop.name}")

print(f"\n✨ 인스턴스 ({len(list(onto.individuals()))}):")
for ind in list(onto.individuals()):
    print(f"  - {ind.name}: {ind.is_a}")

print("\n" + "="*60)
print("🧠 Reasoner 실행 중...")
print("="*60)

try:
    # Pellet Reasoner 실행
    sync_reasoner_pellet(infer_property_values=True)
    print("✅ Reasoner 실행 완료!")

    print("\n🔮 추론 결과:")
    print(f"  Excalibur의 타입: {excalibur.is_a}")
    print(f"  - 명시적: Sword")
    print(f"  - 추론됨: Weapon, Equipment, Item (계층 구조)")

except Exception as e:
    print(f"⚠️  Reasoner 실행 실패: {e}")
    print("   (Java가 설치되어 있어야 합니다)")

print("\n" + "="*60)
print("🔎 SPARQL 쿼리 예제")
print("="*60)

# SPARQL 쿼리 1: 모든 무기 찾기
print("\n쿼리 1: 모든 무기 찾기")
query1 = """
    SELECT ?weapon ?name ?level ?attack
    WHERE {
        ?weapon rdf:type <http://example.org/game.owl#Weapon> .
        OPTIONAL { ?weapon <http://example.org/game.owl#hasName> ?name }
        OPTIONAL { ?weapon <http://example.org/game.owl#hasLevel> ?level }
        OPTIONAL { ?weapon <http://example.org/game.owl#hasAttack> ?attack }
    }
"""
results = list(default_world.sparql(query1))
for weapon, name, level, attack in results:
    print(f"  - {weapon.name}: {name} (레벨 {level}, 공격력 {attack})")

# SPARQL 쿼리 2: 드래곤이 드랍하는 아이템
print("\n쿼리 2: 드래곤이 드랍하는 아이템")
query2 = """
    SELECT ?item ?name
    WHERE {
        ?item <http://example.org/game.owl#droppedBy> <http://example.org/game.owl#Dragon> .
        OPTIONAL { ?item <http://example.org/game.owl#hasName> ?name }
    }
"""
results = list(default_world.sparql(query2))
for item, name in results:
    print(f"  - {item.name}: {name}")

print("\n" + "="*60)
print("🎉 완료!")
print("="*60)
print("\n다음 단계:")
print("  1. examples/game.owl 파일 확인")
print("  2. (선택) Protégé로 game.owl 열어서 시각화")
print("  3. 이 스크립트 수정해서 아이템/몬스터 추가해보기")
print("  4. SPARQL 쿼리 더 만들어보기")
