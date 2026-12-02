# Boss 战施工方案

> 依据 2026-12-02 的 Boss 设计草案整理。分 6 个阶段，阶段 0 是地基，必须先完成。

## 一、决策记录

| 项目 | 决定 | 理由 |
|---|---|---|
| Boss 模型 | `SK_Mannequin` 缩放 1.7，胶囊体 HalfHeight 150 | 零成本，现有蒙太奇全部可直接播 |
| Boss 基类 | `Character`，**不**继承 `BP_ThirdPersonCharacter` | 需要重写伤害结算，继承过来还得覆盖父类 `AnyDamage` / `HandleDeath` |
| AI 架构 | 蓝图状态机（Enum + Timer），不用行为树 | 招式是确定性序列，装饰器反而绕；行为树资产难以脚本化创建 |
| 玩家攻击 | warrior 近战 + witch 魔法 同时做 | 一次打通物理与魔法两条伤害链路 |
| 伤害类型载体 | `UDamageType` 子类 + 蓝图枚举参数 | 枚举做倍率表索引比 Class 比较直观 |
| 数值系数 | Boss 侧 `DamageScale = 0.3` | 玩家血 30/50/30 与 Boss 威力 6~25 不匹配 |

## 二、阶段 0：地基（当前阶段）

### 0.1 伤害类型系统

**新建资产**

| 路径 | 类型 | 说明 |
|---|---|---|
| `/Game/ThirdPerson/enum/E_DamageKind` | 枚举 | `Physical` / `Magic` |
| `/Game/ThirdPerson/Damage/DT_Physical` | 蓝图，父类 `DamageType` | 空实现，仅作标记 |
| `/Game/ThirdPerson/Damage/DT_Magic` | 同上 | 同上 |

**改动 `BP_ThirdPersonCharacter`**

1. `ApplyDamageAmount` 增加入参 `DamageKind`（类型 `E_DamageKind`，默认 `Physical`）。
2. 新增成员变量 `LastDamageKind`（`E_DamageKind`），每次结算时记录，供反伤 / 打断逻辑读取。
3. `Event AnyDamage` 中读取 `DamageType` 引脚，`IsChildOf DT_Magic` 为真则传 `Magic`，否则 `Physical`。

改动后 `ApplyDamageAmount` 的执行链保持不变：

```
Entry(Amount, DamageKind)
  → Branch(IsDead?)  then → 结束
                     else → SetHealth(Clamp(Health - Amount, 0, MaxHealth))
                          → CallOnHealthChanged(Health, MaxHealth)
                          → Branch(Health <= 0)  then → SetIsDead?(true)
                                                       → CallOnDeath
                                                       → HandleDeath
```

### 0.2 定身能力

`BP_ThirdPersonCharacter` 新增函数 `ApplyRooted(Duration)`：

1. 记录 `OriginalMaxWalkSpeed = CharacterMovement.MaxWalkSpeed`
2. `SetMaxWalkSpeed(0)`，并置 `bRooted = true`（`Jump` 前置判断读它）
3. 起一个 `Delay(Duration)` 或 Timer，到点恢复 `MaxWalkSpeed` 并清 `bRooted`

沥青定身时长按目标类型区分：物攻手 5s、魔攻手 2s、辅助手 3.5s。目标类型用现有的 `controllerswitcher` 索引或角色类判断。

### 0.3 warrior 近战

**输入**

- 新建 `IA_Attack`（`/Game/Input/Actions/IA_Attack`），映射鼠标左键
- 在 `IMC_Default` 中注册

**流程**

```
IA_Attack.Pressed
  → Branch(IsAlive() AND NOT bAttacking)
      then → SetbAttacking(true)
           → PlayAnimMontage(Jab_1)
           → Delay(0.25)
           → SphereOverlap(中心 = 角色位置 + 前向*120, 半径 60, 只查 Pawn)
           → ForEach → Cast BP_ThirdPersonCharacter → ApplyDamage(8, Physical)
           → Delay(剩余后摇) → SetbAttacking(false)
```

**参数**：威力 8，物理，判定半径 60，前摇 0.25s，总时长取 `Jab_1` 蒙太奇长度。

### 0.4 witch 魔法

**输入**：复用 `IA_Attack`

**新建 `BP_MagicBolt`**（父类 `Actor`）

| 组件 | 说明 |
|---|---|
| `SphereCollision`（半径 20） | 碰撞检测 |
| `ProjectileMovement` | 初速 1200，重力 0 |
| `StaticMesh`（Sphere） | 临时表现，后期换特效 |

命中逻辑：`OnComponentHit` → Cast `BP_ThirdPersonCharacter` → `ApplyDamage(10, Magic)` → `DestroyActor`

**施法流程**

```
IA_Attack.Pressed
  → Branch(IsAlive() AND NOT bCasting)
      then → SetbCasting(true)
           → PlayAnimMontage(Magic_Spell_Casting)
           → Delay(0.6)              // 蒙太奇里的出手帧
           → SpawnActor(BP_MagicBolt, 位置 = 手部骨骼, 朝向 = 相机前向)
           → Delay(剩余后摇) → SetbCasting(false)
```

**参数**：威力 10，魔法，飞行速度 1200。

### 0.5 验证标准

阶段 0 完成的判据：

1. warrior 按左键能打掉 Boss 的血，日志显示 `Physical` 伤害
2. witch 按左键能发射弹体并命中 Boss，日志显示 `Magic` 伤害
3. Boss 能对玩家造成伤害，玩家血条正常刷新
4. 调用 `ApplyRooted(3)` 后玩家 3 秒内无法移动，之后自动恢复

## 三、阶段 1：Boss 骨架

### 1.1 蓝图结构

`BP_Boss`（父类 **`BP_ThirdPersonCharacter`**，已实施）

> **决策变更（2026-12-02）**：原方案写的是父类 `Character`，实际改成了 `BP_ThirdPersonCharacter`。
> 原因是 MCP 建不了运算符节点（`float - float`、`float * float` 这类），
> 而伤害结算必须有减法。继承 `BP_ThirdPersonCharacter` 可以白拿父类已经跑通的
> `ApplyDamageAmount` / `Event AnyDamage` / `HandleDeath` / `IsAlive` / `MaxHealth` / `Health`，
> 一个节点都不用建。代价是会继承父类的输入绑定和 Tick，但 Boss 由 AIController 控制，
> Enhanced Input 事件不会触发，实测无副作用。

| 组件 | 实际配置 |
|---|---|
| `CollisionCylinder` | HalfHeight 153，Radius 60（1.7 倍） |
| `CharacterMesh0` | `SKM_Manny_Simple`，缩放 1.7，Z 偏移 -151，动画蓝图 `ABP_Unarmed` |
| `CharMoveComp` | MaxWalkSpeed 420，bOrientRotationToMovement = true，RotationRate Z 240 |
| `AIControllerClass` | `BP_BossAIController` |
| `AutoPossessAI` | `PlacedInWorldOrSpawned` |
| `bUseControllerRotationYaw` | false |

### 1.2 变量

血量与抗性直接复用父类的 `Health` / `MaxHealth` / `PhysicalResist` / `MagicResist`，
**不要**在 Boss 上再建一份同名变量。

Boss 自己的变量（已建好，共 11 个）：

| 变量 | 类型 | 默认 | 说明 |
|---|---|---|---|
| `BossState` | int | 0 | 0 普通 / 1 物攻 / 2 魔攻（枚举建不了，先用 int） |
| `StateTimer` | float | 0 | 状态停留计时 |
| `bPhase2` | bool | false | 是否已进入 2 阶段 |
| `CurrentMove` | int | 0 | 正在执行的招式 ID，0 = 空闲 |
| `bActing` | bool | false | 是否正在出招（出招期间不选新招） |
| `AttackCooldown` | float | 0 | 两招之间的间隔 |
| `bWindowActive` | bool | false | 后摇倍率窗口是否生效 |
| `WindowKind` | int | 0 | 0 无 / 1 物理后 / 2 魔法后 |
| `WindowEndTime` | float | 0 | 窗口结束时间戳 |
| `DamageScale` | float | 0.3 | 全局伤害系数（**当前未接进结算**，见 1.6） |
| `CurrentTarget` | Pawn | null | 当前目标引用 |

### 1.3 枚举

原计划建 `E_BossState` / `E_BossMove` 两个枚举，**实际没建** —— MCP 建不了枚举资产。
当前用 int 常量代替，等招式表落地时再统一改成枚举（那时需要手动建资产或换工具）。

约定：

- `BossState`：`0` 普通 / `1` 物攻 / `2` 魔攻
- `WindowKind`：`0` 无窗口 / `1` 物招后（受魔伤 ×1.5）/ `2` 魔招后（受物伤 ×1.5）
- `CurrentMove`：`0` 空闲，`1~5` 物理五招，`6~10` 魔法五招

### 1.4 招式表

用 `DataTable` 或蓝图 `Map<E_BossMove, FBossMoveData>` 存。推荐 `DataTable`，改数值不用动蓝图。

`FBossMoveData` 结构体字段：

| 字段 | 类型 | 说明 |
|---|---|---|
| `MoveKind` | `E_DamageKind` | 物系 / 魔系，决定后摇窗口类型 |
| `Power` | float | 原始威力 |
| `Windup` | float | 前摇时长 |
| `Recovery` | float | 后摇时长（同时是倍率窗口时长） |
| `AllowedStates` | `E_BossState` 数组 | 哪些状态可用 |
| `MinPhase` | int | 最早出现的阶段 |
| `TelegraphShape` | 枚举 | 扇形 / 圆形 / 直线 |
| `TelegraphRadius` | float | 预警范围 |
| `TelegraphAngle` | float | 扇形张角 |

### 1.5 主循环

```
Event Tick
  → Branch(CurrentMove == None AND bCanAct)
      then → StateTimer += DeltaSeconds
           → Branch(StateTimer >= StateDuration)
               then → SwitchState(随机选一个新状态) → StateTimer = 0
           → PickMove()        // 按 BossState 过滤招式池，排除刚用过的
           → ExecuteMove()
```

`ExecuteMove` 是所有招式的公共骨架，见阶段 2。

> **当前状态：未实现。** 主循环需要累加 `StateTimer` 和比较时间，都要运算符节点，
> MCP 建不了。等解决运算符节点问题（或手动补节点）后再做。

### 1.6 施工记录（2026-12-02 已完成部分）

已落地并实测通过：

| 项 | 状态 | 说明 |
|---|---|---|
| `BP_Boss` 蓝图 | ✅ | 父类 `BP_ThirdPersonCharacter`，模型放大 1.7，血量 150 |
| `BP_BossAIController` 蓝图 | ✅ | 父类 `AIController` |
| 自动接管 AI | ✅ | `AutoPossessAI = PlacedInWorldOrSpawned`，`AIControllerClass` 已指定 |
| 追击玩家 | ✅ | Tick 里查 `GetMoveStatus`，`Idle` 时调 `AI MoveTo`，`AcceptanceRadius = 150` |
| 挨打 / 掉血 / 死亡 | ✅ | 全部继承父类，实测血量 150 正常 |
| 状态变量 | ✅ | 11 个变量已建，尚未被逻辑驱动 |
| Boss 血条 UI | ❌ | 未做，等招式系统完成一起做 |
| 招式表 / 状态机 / 倍率 | ❌ | 未做，卡在运算符节点 |

**AIController 的追击逻辑**（`BP_BossAIController.EventGraph`）：

```
Event Tick
  → GetMoveStatus(self)
  → Switch(Selection)
       Idle  → AI MoveTo(Pawn = GetControlledPawn(self),
                         TargetActor = GetPlayerPawn(0),
                         AcceptanceRadius = 150)
                 OnFail → PrintString("寻路失败")
```

用 `GetMoveStatus` 判断而不是每帧无脑调 `AI MoveTo`，是为了避免移动中不断重置路径导致原地抽搐。

**实测结果**：Boss 从关卡坐标 (1200, 0, 300) 出发，主动走到玩家身边 (138, -41, 155) 停下，
朝向也随之转向玩家。AI 接管、寻路、移动全部正常。

**关卡里放了一个测试实例** `BossTest`（`BP_Boss_C_0`），坐标 (1200, 0, 300)。
不需要的话直接在关卡里删掉即可。

**遗留问题**：

1. `DamageScale` 变量定义了但没接进结算 —— 父类的 `ApplyDamageAmount` 只做 `Health - Amount`，
   没有倍率钩子。要接倍率必须覆盖 `AnyDamage` 并做乘法，而乘法节点建不了。
2. Boss 现在吃原始伤害，玩家 jab 威力 1/2/3，打 150 血要很久。平衡等玩家招式做完再调。
3. Boss 死亡后尸体留在场上（继承父类 `HandleDeath`，只设 `NoCollision` 不销毁）。
   要不要销毁 / 播长死亡动画，等表现阶段再定。

## 四、阶段 2：物理招式

先做两个，覆盖两种判定形状，验证管线。

### 2.1 铁拳（IronFist）

- 物系，威力 10，前摇 0.8s，后摇 1.2s，仅普通/物攻态
- 判定：面前 60 度扇形，半径 250
- 预警：扇形面片，前摇期间由透明渐变为高亮
- 蒙太奇：`MM_Attack_02`（重击）

### 2.2 扫堂腿（SweepKick）

- 物系，威力 6，前摇 0.5s，后摇 0.9s，全状态可用
- 判定：以自身为圆心半径 300 的圆，`Z` 高度限制在脚踝到膝盖之间（玩家跳跃可躲）
- 预警：圆环面片
- 蒙太奇：`Kicking_Warrior`

跳跃躲避的实现要点：判定时检查玩家 `CharacterMovement.IsFalling()` 且 `Velocity.Z > 0` 或 `ActorLocation.Z > BossZ + 60`，满足则跳过伤害。

## 五、阶段 3：魔法招式

### 3.1 硫酸炸弹（AcidBomb）

- 魔系，前摇 0.9s，3 瓶，抛射
- 落点：记录主角 1 秒前的位置为基准点，三瓶落点在该点周围 200 半径内随机
- 落地前碰到主角：直接 20 伤害
- 落地后生成 `BP_AcidPool`（3 个）

`BP_AcidPool` 参数：半径 150，存在 5 秒，每 1 秒对区域内目标造成 5 伤害。

**简化说明**：原设计的计时器规则（累计 1 秒造成伤害、5 秒重置）有歧义，此处按"每秒判定一次，离开即停"实现。

### 3.2 氨气喷射（AmmoniaSpray）

- 魔系，前摇 1.0s，喷射持续 3s
- 喷射方向：每帧朝主角方向插值旋转，转速 60 度/秒
- 判定：跟随朝向的胶囊（长 400，半径 80）
- 首次命中 10 伤害，之后按 `BP_AcidPool` 同款每秒 5 伤害
- 可走位躲开（转速慢于玩家移速）

### 3.3 沥青抛射（AsphaltShot）

- 魔系，威力 15，前摇 0.6s
- 直线投射物，命中后 `ApplyDamage(15, Magic)` + `ApplyRooted(时长)`
- 定身时长：物攻手 5s、魔攻手 2s、辅助手 3.5s，再乘以本次伤害倍率

### 3.4 高锰酸钾（Permanganate）

- 魔系，2 阶段专属，前摇 1.5s
- 施放后进入 5 秒反伤状态：受到物理伤害时，对攻击者反弹 `伤害 × 0.25`
- 反伤不再触发反伤（用一个 `bReflecting` 标记防递归）

### 3.5 盐酸冲锋枪（AcidSMG）

- 魔系，威力 20，魔攻态专属
- 前摇 0.8s，之后持续追踪发射 3 秒，每 0.15s 一发
- 可被威力 > 10 的伤害打断（`BossTakeDamage` 里检查 `CurrentMove == AcidSMG AND Amount > 10`）
- 打断后进入 1.5s 硬直

## 六、阶段 4：倍率与阶段

### 4.1 状态倍率表

| Boss 状态 | 出招伤害 | 受物理 | 受魔法 |
|---|---|---|---|
| 普通 | 1.0 | 1.0 | 1.0 |
| 物攻 | 1.25 | 0.5 | 1.25 |
| 魔攻 | 1.25 | 1.25 | 0.5 |

### 4.2 后摇窗口倍率

Boss 放完物系招式后 `PostMoveWindow` 期间（等于该招式的 Recovery）：

- 受魔法伤害 × 1.5
- 受物理伤害 × 0.5

放完魔系招式则反过来。

### 4.3 结算公式

```
最终伤害 = 原始威力
         × 状态倍率（按 Boss 当前状态和伤害类型查表）
         × 窗口倍率（按 LastMoveKind 和伤害类型查表）
         × DamageScale
最终伤害 = Clamp(最终伤害, 原始威力 * 0.25, 原始威力 * 2.0)
```

### 4.4 二阶段

触发条件：`BossHealth <= 50 AND Phase == 1`

```
BossHealth = 100
Phase = 2
StateDuration = 3.0        // 切状态更频繁
MoveSpeedScale = 1.3       // 招式更快
// 解锁 HellThrow 和 Permanganate
// 状态切换时播放一次全身爆发特效
```

注意：二阶段不是从 50 回满 150，而是回 100。有效总血量为 150 + 50 + 100 = 300。

## 七、阶段 5：表现

| 项目 | 做法 |
|---|---|
| 预警区域 | 新建 `M_Telegraph`（Unlit + Translucent，参数化颜色/透明度），用 `Plane` 网格 + `Decal` 或直接缩放面片 |
| 红蓝光状态特效 | 用 `PointLight` 组件 + 颜色切换，比粒子便宜且立刻可见 |
| Boss 血条 | `WBP_BossHealthBar`，顶部居中，显示 `BossHealth / BossMaxHealth` 和阶段标记 |
| 招式音效 | 后置，等招式逻辑稳定 |

## 八、待确认项

1. **硫酸计时器**：本方案按"每秒判定一次、离开即停"实现，与原文的"5 秒重置"不同。
2. **倍率上限**：`Clamp` 到原始威力的 0.25~2.0 倍，防止物攻态 + 后摇窗口叠加出 1.875 倍。
3. **数值系数**：`DamageScale = 0.3` 是起手值，实测后再调。
4. **当身**：工程内无当身 / 弹反机制，"地狱投无视当身"这条暂不实现。
5. **玩家血量**：本方案不动玩家数值，全部通过 Boss 侧 `DamageScale` 平衡。

## 九、资产清单

### 需新建

| 路径 | 类型 |
|---|---|
| `/Game/ThirdPerson/enum/E_DamageKind` | 枚举 |
| `/Game/ThirdPerson/enum/E_BossState` | 枚举 |
| `/Game/ThirdPerson/enum/E_BossMove` | 枚举 |
| `/Game/ThirdPerson/Damage/DT_Physical` | 蓝图（DamageType） |
| `/Game/ThirdPerson/Damage/DT_Magic` | 蓝图（DamageType） |
| `/Game/ThirdPerson/Blueprints/BP_Boss` | 蓝图（Character） |
| `/Game/ThirdPerson/Blueprints/BP_MagicBolt` | 蓝图（Actor） |
| `/Game/ThirdPerson/Blueprints/BP_AcidPool` | 蓝图（Actor） |
| `/Game/Input/Actions/IA_Attack` | 输入动作 |
| `/Game/ThirdPerson/UI/WBP_BossHealthBar` | 控件蓝图 |

### 需修改

| 路径 | 改动 |
|---|---|
| `BP_ThirdPersonCharacter` | `ApplyDamageAmount` 加参数、`AnyDamage` 读类型、新增 `ApplyRooted`、`bAttacking` / `bCasting` / `bRooted` 变量 |
| `warrior` | 加攻击输入与判定 |
| `witch` | 加施法输入与弹体生成 |
| `IMC_Default` | 注册 `IA_Attack` |

---

## 十、队友 AI（伴随战斗）

主控角色由玩家操作，另外两个角色由 AI 接管。不站桩、会跟随主控、会主动平A。

### 10.1 决策优先级

每 0.2 秒从上往下检查一次，命中即执行并跳过其余：

| 优先级 | 条件 | 动作 |
|---|---|---|
| 1 | 自己已死亡 | 停手，什么都不做 |
| 2 | 队友血量低于 30%（仅辅助） | 跑去治疗，放弃攻击 |
| 3 | 离主控角色超出理想距离 | `AI MoveTo` 靠近 |
| 4 | 平A冷却已结束 | 平A，重置冷却 |
| 5 | 以上都不满足 | 围绕主控角色走位，不贴脸 |

判定基准是**主控角色**而不是 Boss：队友围绕玩家活动，玩家移动时队友跟着移动，而不是全扑向 Boss 各打各的。

### 10.2 为什么挂在 AIController 上

AI 逻辑写在 `BP_CompanionAIController`（父类 `AIController`）里，不写在角色蓝图中。这样天然互斥：

- 被玩家控制的角色 → 身上是 `PlayerController`，AIController 不存在，逻辑根本不跑
- 被切走的角色 → 身上是 AIController，自动接管

如果写在角色 EventGraph 里，就得自己判断"当前是否被玩家控制"，很容易出"玩家操控时角色还在自己走"的 bug。

配置要求（漏一条就失效）：

- 三个角色的 `AIControllerClass` 都设为 `BP_CompanionAIController`
- 三个角色的 `AutoPossessAI` 设为 `PlacedInWorldOrSpawned`

`AIControllerClass` 为 null 时，切走后的角色会变成木头人，且不报任何错误，很难查。

### 10.3 切人时的控制器交接

```
SwitchTo(NewIndex):
  旧角色 = PlayerController.GetPawn()
  新角色 = charactorarray[NewIndex]

  PlayerController.UnPossess()
  旧角色.SpawnDefaultController()

  如果 新角色.Controller 是 AIController:
      新角色.Controller.UnPossess()
  PlayerController.Possess(新角色)
```

顺序不能反：必须先 `UnPossess` 再 `SpawnDefaultController`。反过来的话旧角色身上还挂着 PlayerController，`SpawnDefaultController` 会直接返回，什么都不做。

### 10.4 三个角色的参数

| 角色 | 理想距离 | 平A间隔 | 行为特征 |
|---|---|---|---|
| warrior | 180 | 2.5s | 贴身缠斗，物理伤害 |
| witch | 600 | 3.5s | 中距离，被靠近时后退到 500 |
| auxiliary | 800 | 5s | 优先治疗，无人受伤才丢法术 |

建议存 `DataTable`，一行一个角色，调手感时只改表格。

### 10.5 设计约束

- 队友 DPS 控制在玩家的 40% 左右，两个队友合计不超过玩家的 80%
- 平A间隔 3~5 秒，节奏上让玩家保持主力地位
- 队友会吃 Boss 的 AOE，不给免伤，制造"需要去救"的压力
- Boss 的指向性招式（盐酸冲锋枪）仍只锁玩家，不追队友
- 队友死亡 20 秒后按 30% 血量自动起身，避免辅助先死导致死局

### 10.6 顺带修复：无限治疗

`auxiliary.HealTick` 目前没有停止条件，`StopHeal` 全工程无人调用，一旦开始治疗就每秒无限刷"治疗 +1"，`bHealing` 永久为 true。

队友 AI 正好可以作为这个调用者：

- 目标血量 ≥ 95% → `StopHeal`
- 目标不再是当前治疗对象 → `StopHeal`
- 自己死亡 → `StopHeal`

### 10.7 实施顺序

1. `BP_CompanionAIController` + 只做"靠近主控角色"，先验证控制器交接
2. 加平A + 冷却，伤害走阶段 0 的伤害类型系统
3. 加 auxiliary 的治疗优先级，清掉无限治疗的遗留问题

第 1 步优先做。控制器交接是整套系统里唯一会静默失败的地方：出问题时角色只是站着不动，不报错，事后很难定位。
