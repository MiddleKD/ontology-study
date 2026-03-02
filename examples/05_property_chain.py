"""
Property Chain Axiom 실습: 복잡한 체인 관계

시나리오: 아이템 → 드랍테이블 → 몬스터 → 몬스터등급 → 등급보상

체인 관계:
  엑스칼리버
    ↓ inDropTable (1% 확률)
  드랍테이블#123
    ↓ droppedBy
  드래곤
    ↓ hasRank
  보스 등급
    ↓ grantsReward
  보스 처치 보상 (골드 +50%, 경험치 +100%)

Property Chain으로 간소화:
  - obtainedFromMonster: 아이템 → 몬스터 (2-hop 체인)
  - droppedByRank: 아이템 → 몬스터등급 (3-hop 체인)
  - earnedWithReward: 아이템 → 등급보상 (4-hop 체인)
"""

from owlready2 import *

print("=" * 70)
print("🔗 Property Chain Axiom 실습")
print("=" * 70)
print()

# ============================================================================
# 1. 온톨로지 생성
# ============================================================================

print("📦 1. 온톨로지 생성 중...")
print("-" * 70)

onto = get_ontology("http://example.org/game_chain.owl")

with onto:
    # === 클래스 ===
    class Item(Thing):
        pass

    class DropTable(Thing):
        """드랍테이블 (중간 노드)"""
        pass

    class Monster(Thing):
        pass

    class MonsterRank(Thing):
        """몬스터 등급 (일반, 엘리트, 보스)"""
        pass

    class RankReward(Thing):
        """등급별 보상"""
        pass

    # === 기본 Object Properties (저수준 체인) ===
    class inDropTable(ObjectProperty):
        """아이템이 포함된 드랍테이블"""
        domain = [Item]
        range = [DropTable]

    class droppedBy(ObjectProperty):
        """드랍테이블이 속한 몬스터"""
        domain = [DropTable]
        range = [Monster]

    class hasRank(ObjectProperty):
        """몬스터의 등급"""
        domain = [Monster]
        range = [MonsterRank]

    class grantsReward(ObjectProperty):
        """등급이 부여하는 보상"""
        domain = [MonsterRank]
        range = [RankReward]

    # === 고수준 Object Properties (Property Chain으로 정의할 예정) ===
    class obtainedFromMonster(ObjectProperty):
        """아이템을 획득할 수 있는 몬스터 (2-hop 체인)"""
        domain = [Item]
        range = [Monster]

    class droppedByRank(ObjectProperty):
        """아이템을 드랍하는 몬스터의 등급 (3-hop 체인)"""
        domain = [Item]
        range = [MonsterRank]

    class earnedWithReward(ObjectProperty):
        """아이템 획득 시 받는 보상 (4-hop 체인)"""
        domain = [Item]
        range = [RankReward]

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

    class hasHP(DataProperty, FunctionalProperty):
        domain = [Monster]
        range = [int]

    class dropRate(DataProperty, FunctionalProperty):
        domain = [DropTable]
        range = [float]

    class tier(DataProperty, FunctionalProperty):
        domain = [MonsterRank]
        range = [int]

    class goldBonus(DataProperty, FunctionalProperty):
        domain = [RankReward]
        range = [float]

    class expBonus(DataProperty, FunctionalProperty):
        domain = [RankReward]
        range = [float]

print("  ✓ 클래스 정의 완료 (5개)")
print("  ✓ 기본 속성 정의 완료 (4개): inDropTable, droppedBy, hasRank, grantsReward")
print("  ✓ 고수준 속성 정의 완료 (3개): obtainedFromMonster, droppedByRank, earnedWithReward")

# 🔥 Property Chain Axiom 정의 (클래스 정의 후)
print("\n🔗 Property Chain Axiom 정의 중...")

# 2-hop: 아이템 → 드랍테이블 → 몬스터
with onto:
    obtainedFromMonster.is_a.append(PropertyChain([inDropTable, droppedBy]))
print("  ✓ obtainedFromMonster = inDropTable → droppedBy")

# 3-hop: 아이템 → 드랍테이블 → 몬스터 → 등급
with onto:
    droppedByRank.is_a.append(PropertyChain([inDropTable, droppedBy, hasRank]))
print("  ✓ droppedByRank = inDropTable → droppedBy → hasRank")

# 4-hop: 아이템 → 드랍테이블 → 몬스터 → 등급 → 보상
with onto:
    earnedWithReward.is_a.append(PropertyChain([inDropTable, droppedBy, hasRank, grantsReward]))
print("  ✓ earnedWithReward = inDropTable → droppedBy → hasRank → grantsReward")

# ============================================================================
# 2. 인스턴스 생성
# ============================================================================

print("\n📦 2. 인스턴스 생성 중...")
print("-" * 70)

with onto:
    # === 등급 및 보상 ===
    boss_rank = MonsterRank("BossRank")
    boss_rank.hasName = "Boss"
    boss_rank.tier = 3

    elite_rank = MonsterRank("EliteRank")
    elite_rank.hasName = "Elite"
    elite_rank.tier = 2

    normal_rank = MonsterRank("NormalRank")
    normal_rank.hasName = "Normal"
    normal_rank.tier = 1

    boss_reward = RankReward("BossKillBonus")
    boss_reward.goldBonus = 0.5
    boss_reward.expBonus = 1.0

    elite_reward = RankReward("EliteKillBonus")
    elite_reward.goldBonus = 0.2
    elite_reward.expBonus = 0.5

    normal_reward = RankReward("NormalKillBonus")
    normal_reward.goldBonus = 0.0
    normal_reward.expBonus = 0.0

    # 등급 → 보상 연결
    boss_rank.grantsReward = [boss_reward]
    elite_rank.grantsReward = [elite_reward]
    normal_rank.grantsReward = [normal_reward]

    # === 몬스터 ===
    dragon = Monster("Dragon")
    dragon.hasName = "Dragon"
    dragon.hasLevel = 55
    dragon.hasHP = 5000
    dragon.hasRank = [boss_rank]

    dragon_king = Monster("DragonKing")
    dragon_king.hasName = "Dragon King"
    dragon_king.hasLevel = 70
    dragon_king.hasHP = 10000
    dragon_king.hasRank = [boss_rank]

    troll = Monster("Troll")
    troll.hasName = "Troll"
    troll.hasLevel = 30
    troll.hasHP = 1500
    troll.hasRank = [elite_rank]

    goblin = Monster("Goblin")
    goblin.hasName = "Goblin"
    goblin.hasLevel = 15
    goblin.hasHP = 100
    goblin.hasRank = [normal_rank]

    # === 드랍테이블 ===
    dragon_drop_table = DropTable("DragonDropTable")
    dragon_drop_table.hasName = "Dragon Drop Table"
    dragon_drop_table.dropRate = 0.01
    dragon_drop_table.droppedBy = [dragon]

    dragon_king_drop_table = DropTable("DragonKingDropTable")
    dragon_king_drop_table.hasName = "Dragon King Drop Table"
    dragon_king_drop_table.dropRate = 0.005
    dragon_king_drop_table.droppedBy = [dragon_king]

    troll_drop_table = DropTable("TrollDropTable")
    troll_drop_table.hasName = "Troll Drop Table"
    troll_drop_table.dropRate = 0.05
    troll_drop_table.droppedBy = [troll]

    goblin_drop_table = DropTable("GoblinDropTable")
    goblin_drop_table.hasName = "Goblin Drop Table"
    goblin_drop_table.dropRate = 0.1
    goblin_drop_table.droppedBy = [goblin]

    # === 아이템 ===
    excalibur = Item("Excalibur")
    excalibur.hasName = "Excalibur"
    excalibur.hasLevel = 50
    excalibur.hasAttack = 150
    excalibur.inDropTable = [dragon_drop_table]

    legendary_sword = Item("LegendarySword")
    legendary_sword.hasName = "Legendary Sword"
    legendary_sword.hasLevel = 60
    legendary_sword.hasAttack = 200
    legendary_sword.inDropTable = [dragon_king_drop_table]

    steel_axe = Item("SteelAxe")
    steel_axe.hasName = "Steel Axe"
    steel_axe.hasLevel = 25
    steel_axe.hasAttack = 80
    steel_axe.inDropTable = [troll_drop_table]

    iron_sword = Item("IronSword")
    iron_sword.hasName = "Iron Sword"
    iron_sword.hasLevel = 10
    iron_sword.hasAttack = 30
    iron_sword.inDropTable = [goblin_drop_table]

print("  ✓ 등급 3개 생성 (Boss, Elite, Normal)")
print("  ✓ 보상 3개 생성")
print("  ✓ 몬스터 4개 생성")
print("  ✓ 드랍테이블 4개 생성")
print("  ✓ 아이템 4개 생성")
print("  ✓ 체인 관계 설정 완료")

# 저장
onto.save(file="examples/game_chain.owl", format="rdfxml")
print("  ✓ 저장: examples/game_chain.owl")

# ============================================================================
# 3. Reasoner 실행 전 상태
# ============================================================================

print("\n📊 3. Reasoner 실행 전 상태")
print("-" * 70)

print("\nExcalibur의 관계 (명시적):")
print(f"  - inDropTable: {excalibur.inDropTable}")
print(f"  - obtainedFromMonster: {excalibur.obtainedFromMonster}")
print(f"  - droppedByRank: {excalibur.droppedByRank}")
print(f"  - earnedWithReward: {excalibur.earnedWithReward}")
print("\n  → Property Chain 관계가 없음 (추론 필요)")

# ============================================================================
# 4. Reasoner 실행
# ============================================================================

print("\n🧠 4. Reasoner 실행 중...")
print("-" * 70)

reasoner_success = False

print("  시도: HermiT Reasoner...")
try:
    with onto:
        sync_reasoner_hermit(infer_property_values=True, debug=False)
    print("✅ HermiT Reasoner 실행 완료!")
    reasoner_success = True
except Exception as e:
    print(f"  ❌ HermiT 실패: {str(e)[:80]}")
    print("  ⚠️  Property Chain 추론 실패")

# ============================================================================
# 5. Reasoner 실행 후 상태
# ============================================================================

if reasoner_success:
    print("\n🔮 5. Reasoner 실행 후 추론 결과")
    print("-" * 70)

    print("\n✨ Property Chain 추론 결과:")

    print("\n1️⃣ Excalibur:")
    print(f"  - inDropTable: {excalibur.inDropTable}")
    print(f"  - obtainedFromMonster: {excalibur.obtainedFromMonster}")
    if excalibur.obtainedFromMonster:
        print("    ✅ 2-hop 체인 자동 추론!")
        print(f"       (inDropTable → droppedBy = {[m.name for m in excalibur.obtainedFromMonster]})")

    print(f"  - droppedByRank: {excalibur.droppedByRank}")
    if excalibur.droppedByRank:
        print("    ✅ 3-hop 체인 자동 추론!")
        print(f"       (inDropTable → droppedBy → hasRank = {[r.name for r in excalibur.droppedByRank]})")

    print(f"  - earnedWithReward: {excalibur.earnedWithReward}")
    if excalibur.earnedWithReward:
        print("    ✅ 4-hop 체인 자동 추론!")
        for reward in excalibur.earnedWithReward:
            print(f"       (골드 +{reward.goldBonus*100}%, 경험치 +{reward.expBonus*100}%)")

    print("\n2️⃣ LegendarySword:")
    print(f"  - obtainedFromMonster: {legendary_sword.obtainedFromMonster}")
    print(f"  - droppedByRank: {legendary_sword.droppedByRank}")
    print(f"  - earnedWithReward: {legendary_sword.earnedWithReward}")

    print("\n3️⃣ SteelAxe (Elite 드랍):")
    print(f"  - obtainedFromMonster: {steel_axe.obtainedFromMonster}")
    print(f"  - droppedByRank: {steel_axe.droppedByRank}")
    print(f"  - earnedWithReward: {steel_axe.earnedWithReward}")
    if steel_axe.earnedWithReward:
        for reward in steel_axe.earnedWithReward:
            print(f"       (골드 +{reward.goldBonus*100}%, 경험치 +{reward.expBonus*100}%)")

    # 저장
    print("\n💾 추론 결과 저장...")
    onto.save(file="examples/game_chain_inferred.owl", format="rdfxml")
    print("  ✓ 저장: examples/game_chain_inferred.owl")

# ============================================================================
# 6. SPARQL 쿼리
# ============================================================================

print("\n" + "=" * 70)
print("🔍 6. SPARQL 쿼리 실습 (Property Chain 활용)")
print("=" * 70)

# 쿼리 1: 간단! "엑스칼리버를 드랍하는 몬스터는?"
print("\n📝 쿼리 1: 엑스칼리버를 드랍하는 몬스터는?")
print("-" * 70)
if reasoner_success:
    print("복잡한 방법 (Neo4j 스타일):")
    print("  MATCH (item)-[:IN_DROP_TABLE]->(dt)-[:DROPPED_BY]->(monster)")
    print("\n간단한 방법 (Property Chain):")
    print("  SELECT ?monster WHERE { :Excalibur :obtainedFromMonster ?monster }")
    print()

query1 = """
    PREFIX game: <http://example.org/game_chain.owl#>

    SELECT ?monster ?monsterName ?monsterLevel
    WHERE {
        game:Excalibur game:obtainedFromMonster ?monster .
        ?monster game:hasName ?monsterName ;
                 game:hasLevel ?monsterLevel .
    }
"""
results1 = list(default_world.sparql(query1))
print(f"결과 ({len(results1)}개):")
for monster, name, level in results1:
    print(f"  - {name} (레벨 {level})")

# 쿼리 2: "보스 몬스터가 드랍하는 모든 아이템"
print("\n📝 쿼리 2: 보스 몬스터가 드랍하는 모든 아이템")
print("-" * 70)
query2 = """
    PREFIX game: <http://example.org/game_chain.owl#>

    SELECT ?item ?itemName ?itemLevel ?itemAttack
    WHERE {
        ?item game:droppedByRank game:BossRank ;
              game:hasName ?itemName ;
              game:hasLevel ?itemLevel ;
              game:hasAttack ?itemAttack .
    }
    ORDER BY DESC(?itemAttack)
"""
results2 = list(default_world.sparql(query2))
print(f"결과 ({len(results2)}개):")
for item, name, level, attack in results2:
    print(f"  - {name}: 레벨 {level}, 공격력 {attack}")

# 쿼리 3: "아이템별 획득 보상"
print("\n📝 쿼리 3: 아이템별 획득 보상")
print("-" * 70)
query3 = """
    PREFIX game: <http://example.org/game_chain.owl#>

    SELECT ?item ?itemName ?goldBonus ?expBonus
    WHERE {
        ?item game:earnedWithReward ?reward ;
              game:hasName ?itemName .
        ?reward game:goldBonus ?goldBonus ;
                game:expBonus ?expBonus .
    }
    ORDER BY DESC(?goldBonus)
"""
results3 = list(default_world.sparql(query3))
print(f"결과 ({len(results3)}개):")
for item, name, gold, exp in results3:
    print(f"  - {name}: 골드 +{gold*100}%, 경험치 +{exp*100}%")

# 쿼리 4: 복잡한 조건 "레벨 50 이하 플레이어가 얻을 수 있는 보스 드랍"
print("\n📝 쿼리 4: 레벨 50 이하 플레이어가 얻을 수 있는 보스 드랍")
print("-" * 70)
print("조건:")
print("  - 아이템 레벨 ≤ 50")
print("  - 보스 드랍 (tier >= 3)")
print("  - 몬스터 레벨 ≤ 55 (플레이어가 잡을 수 있음)")
print()
query4 = """
    PREFIX game: <http://example.org/game_chain.owl#>

    SELECT ?item ?itemName ?monster ?monsterName ?rank ?rankName
    WHERE {
        ?item game:obtainedFromMonster ?monster ;
              game:droppedByRank ?rank ;
              game:hasLevel ?itemLevel ;
              game:hasName ?itemName .

        ?monster game:hasLevel ?monsterLevel ;
                 game:hasName ?monsterName .

        ?rank game:tier ?rankTier ;
              game:hasName ?rankName .

        FILTER (?itemLevel <= 50 && ?rankTier >= 3 && ?monsterLevel <= 55)
    }
"""
results4 = list(default_world.sparql(query4))
print(f"결과 ({len(results4)}개):")
for item, item_name, monster, monster_name, rank, rank_name in results4:
    print(f"  - {item_name}")
    print(f"    → {monster_name} (레벨 {monster.hasLevel})")
    print(f"    → {rank_name} 등급")

# ============================================================================
# 7. 요약
# ============================================================================

print("\n" + "=" * 70)
print("🎉 완료!")
print("=" * 70)

print("\n📚 배운 내용:")
print("  1. ✅ Property Chain Axiom으로 복잡한 체인 간소화")
print("     - 2-hop: obtainedFromMonster")
print("     - 3-hop: droppedByRank")
print("     - 4-hop: earnedWithReward")
print("  2. ✅ Reasoner로 자동 추론")
print("  3. ✅ SPARQL로 간단한 쿼리 작성")
print("  4. ✅ 복잡한 조건 조합 (레벨, 등급, 드랍률)")

print("\n🔗 Property Chain의 장점:")
print("  ✅ 중간 노드(DropTable) 숨김")
print("  ✅ 쿼리 간소화 (4-hop → 1-hop)")
print("  ✅ 구조 변경에 강함")
print("  ✅ LLM 통합 시 추상화된 개념 사용 가능")

print("\n📁 생성된 파일:")
print("  - examples/game_chain.owl")
print("  - examples/game_chain_inferred.owl")

if reasoner_success:
    print("\n✅ Property Chain이 성공적으로 작동합니다!")
else:
    print("\n⚠️  Reasoner 실행 실패 - Property Chain 추론 불가")

print("\n다음 단계:")
print("  1. WebVOWL로 Property Chain 시각화")
print("  2. 더 복잡한 체인 조합")
print("  3. LLM과 통합 테스트")
