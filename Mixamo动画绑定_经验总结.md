# Mixamo 动画绑定到 UE5 Mannequin · 经验总结

> 环境：Unreal Engine 5.8 / 项目 `threepersonswitch` / 素材 `E:\Epic\sucai`
> 目标：把 Mixamo 下载的蹲下动画（Crouch Idle、Crouched Walking）绑到 UE 自带的 `SK_Mannequin` 角色上，实现按 C 蹲下 / 起立
> 本文档记录完整流程、踩过的坑、以及可以复用的判断方法，供后续同类任务参考。

---

## 一、五条铁律（先看这个，能省掉 80% 的返工）

1. **纯动画 FBX 在 UE5.8 导不进来**。Mixamo 下载时必须勾 **With Skin**（带模型），否则导入按钮永远是灰的，脚本导入会报 `produced no assets`。
2. **不要让 Mannequin 的骨架当 Mixamo 动画的宿主**。骨骼名不同（`mixamorig:Hips` vs `pelvis`），强行指定会导致"人头分离"。
3. **导入后绝对不要删 SkeletalMesh**。AnimSequence 靠 Skeleton 的 **Preview Mesh** 渲染，删了预览就空白，看起来像"动画坏了"。
4. **IK Rig 的右键菜单只在 SkeletalMesh 上**，不在 Skeleton 上。找错对象会以为"插件没装"。
5. **重定向预览窗口刚打开是 T-pose 是正常的**，必须**双击资产**才开始播放动画。

---

## 二、完整流程（照着做）

### 步骤 0：素材准备

在 Mixamo 上下载时：

| 选项 | 设置 |
|---|---|
| Format | FBX Binary |
| Skin | **With Skin** ← 关键 |
| Frames per Second | 30 |
| Keyframe Reduction | none（或 uniform）|

下载下来是 `.fbx` 压缩包，解压后得到 `xxx.fbx` + `xxx.fbm/`（贴图文件夹）。

> 我们第一次下载的是**不带 Skin** 的纯动画文件，结果卡了整整一轮：导入按钮灰色 → 勾 Import Mesh 仍失败 → 脚本导入报错。最后只能重新下载。

### 步骤 1：导入第一个动画（带模型）

1. 内容浏览器进目标目录（我们用的 `Content/Characters/Mannequins/Anims/Unarmed/crouch/`）；
2. 把 FBX 拖进去，弹出 **FBX 导入选项**：

| 选项 | 填什么 |
|---|---|
| Skeleton（骨骼）| **留空**（新建）|
| Import Mesh（导入网格体）| ✔ 勾上 |
| Import Animations（导入动画）| ✔ 勾上 |
| Import Materials / Textures | ✔ 勾上 |
| Convert Scene | UE5.8 的 Interchange 导入器里**没有这个选项**，别找了 |

3. 导入后应该得到 4 个资产：

```
Crouch_Idle              ← SkeletalMesh（实体网格，约 28312 顶点）
Crouch_Idle_Skeleton     ← Skeleton
Crouch_Idle_Anim         ← AnimSequence（动画本体）
Crouch_Idle_PhysicsAsset ← 物理资产
```

4. **立刻验证**：双击 `Crouch_Idle_Anim`，预览里应该是完整蹲姿的角色。
   - 如果空白 → 说明 Skeleton 的 Preview Mesh 没指向 `Crouch_Idle`，到 Skeleton 编辑器里手动指定。

### 步骤 2：导入第二个动画（复用骨骼）

1. 拖入第二个 FBX；
2. 这次 **Skeleton 选第一个导入生成的 `Crouch_Idle_Skeleton`**；
3. **不勾** Import Mesh（网格已经不需要了）；
4. 得到 `Crouched_Walking_Anim`（+ 可能又有 mesh，没关系，留着）。

### 步骤 3：批量重定向（5.4+ 的捷径，跳过手建 IK Rig）

**这是整件事里最省力的地方。** 5.4 之后引擎提供了"一键自动生成 Retargeter"的入口，不需要手建 IK Rig、不需要填 22 条链映射。

1. 内容浏览器 **Ctrl 多选**两个 AnimSequence；
2. 右键 → 菜单**上半部分**（和"编辑/复制/重命名"同一区）的 **`Retarget Animations`**（中文：重定向动画）；
3. 弹出 **Retarget Animations** 窗口（1280×720），填三个字段：

| 字段 | 填什么 |
|---|---|
| Source Skeletal Mesh | 打开时**自动填好**（取自动画的 Preview Mesh）；为空就手动指 `Crouch_Idle` |
| Target Skeletal Mesh | 手动选 `/Game/Characters/Mannequins/Meshes/SKM_Quinn_Simple`（角色蓝图用的那个）|
| **bAutoGenerateRetargeter** | **保持勾选**（默认就是勾的）← 这就是"跳过手建 IK Rig"的开关 |

4. 填完 Target 的瞬间，右下角警告条从 `Assign a source and target mesh...` 变成 **`Ready to export!`**；
5. **双击右侧资产列表里的动画**，视口里会出现两个并排的角色（左源右目标），同时播放。按住右键转视角，从侧面看膝盖朝向和脚掌贴地；
6. 确认没问题 → 勾选要导出的动画 → 点 **`Export Animations`**：

| 项 | 建议值 |
|---|---|
| Export Path | **换新目录**，如 `.../crouch/crouch_rt` |
| Use Source Path | 不勾 |
| Suffix | `_RT`（得到 `Crouch_Idle_Anim_RT`）|

7. 导出后验收三点：
   - 骨架必须是 `SK_Mannequin`；
   - 时长与源一致（1.667s / 1.033s，说明没被采样压缩）；
   - 预览里是完整蹲姿。
8. 两个动画都勾上 **Loop Animation**（双击打开 → 资产详情 → Loop Animation）。

### 步骤 4：混合空间（Blend Space）

1. 内容浏览器右键 → 动画 → **混合空间 1D**（Blend Space 1D）→ 命名 `BS_Crouch_1D` → 骨骼选 `SK_Mannequin`；
2. 轴（Axis Settings）：名字 `Speed`，Min `0`，Max `200`；
3. 把 `Crouch_Idle_Anim_RT` 拖到横轴 **0**，`Crouched_Walking_Anim_RT` 拖到 **200**；
4. 保存。

> **用 1D 而不是 2D**：蹲下只有"停"和"走"两个动画，2D 需要方向轴、还要靠采样点防三角剖分退化，纯属自找麻烦。

### 步骤 5：动画蓝图状态机

在 `ABP_Unarmed` 的 `Locomotion` 状态机里：

1. 加状态 `Crouch`，里面放 `BS_Crouch_1D`，`Speed` 引脚接 `GroundSpeed`；
2. 加 4 条转换：

| 从 → 到 | 条件 |
|---|---|
| Idle → Crouch | `Character → Is Crouched` |
| WalkRun → Crouch | `Character → Is Crouched` |
| Crouch → Idle | `NOT Is Crouched` **AND** `NOT ShouldMove` |
| Crouch → WalkRun | `NOT Is Crouched` **AND** `ShouldMove` |

3. 转换时长（Blend Duration）设 `0.15`。

> **Crouch 状态必须加在 Locomotion 内层**。如果加在外层 `Main States`，会出现 `Fall → Crouch`（条件 IsCrouched）和 `Crouch → Fall`（条件 IsFalling）同时成立，状态机每帧来回切，表现为角色在空中"反复横跳"。

### 步骤 6：角色蓝图里驱动 Crouch

```
IA_Crouch.Started → Branch(Is Crouched)
   ├─ 真 → UnCrouch
   └─ 假 → Branch(Is Falling)
             ├─ 真 → 什么都不做（空中不蹲）
             └─ 假 → Set MaxWalkSpeed(450) → Set Sprinting(false)
                    → Set MaxWalkSpeedCrouched(200) → Crouch
```

**还有一个必须做的开关**：CharacterMovement 组件 → 细节面板搜 `Can Crouch`（在 **Nav Agent Settings** 分区）→ **勾上**。

不勾的话 `ACharacter::Crouch()` 会直接 return，`bIsCrouched` 永远是 false，日志里会刷：

```
LogCharacter: xxx is trying to crouch, but crouching is disabled on this character!
(check CharacterMovement NavAgentSettings)
```

---

## 三、踩坑对照表

| 现象 | 根因 | 解决 |
|---|---|---|
| 导入对话框没有 `Convert Scene`，导入按钮灰色 | 素材是**纯动画 FBX（无 mesh）**，UE5.8 的 Interchange 导入器不支持 | 重新以 **With Skin** 下载 |
| 勾了 Import Mesh 还是导不进来 | 文件里根本没有 mesh 数据 | 同上 |
| 脚本导入报 `Import of "xxx.fbx" produced no assets` | 同上 | 同上 |
| 指定 `SK_Mannequin` 当宿主后"人头分离" | Mixamo 骨骼名 `mixamorig:Hips` vs Mannequin `pelvis`，只有 `Head` 碰巧匹配 | 不要指定 Mannequin 骨架；用 Mixamo 自己的骨架 + 重定向 |
| 删掉 SkeletalMesh 后动画预览空白 | AnimSequence 依赖 Skeleton 的 **Preview Mesh** 渲染 | **不要删**；删了就重新指定 Preview Mesh |
| 右键 Skeleton 找不到 IK Rig | IK Rig 菜单只挂在 **SkeletalMesh** 上 | 右键 `xxx`（网格体）而不是 `xxx_Skeleton` |
| 重定向窗口里是 T-pose | 没播放动画时显示的是**绑定姿势**（Mixamo 和 Mannequin 的 Bind Pose 都是 T-pose）| **双击资产**才播放 |
| 视口里只有一个角色 | Target Skeletal Mesh 空着 | 指定目标网格体 |
| 混合空间保存时崩溃 | 用脚本改了 `SampleData`，但 `GridSamples`/`BlendSpaceData` 缓存没重建 | 采样点只能在**编辑器 UI** 里改 |

---

## 四、几个关键技术结论（有源码依据）

### 4.1 为什么"自动生成 Retargeter"一定能成

引擎 `IKRigAutoCharacterizer.cpp` 里内置了一个名为 **`Mixamo`** 的角色特征模板，骨骼清单是固定的 65 根。

我们做了一件事：用 MCP 把导入后网格体的骨骼名全拉出来，和这个模板逐个比对：

```
Crouch_Idle 骨骼数：65
内置 Mixamo 模板：65
缺失：无    多余：无    匹配率：100%
```

**匹配率 100% ⇒ 自动生成的重定向器必然有效**，不需要手建 IK Rig、不需要填链映射。

> 这套素材的骨骼名是干净的 `Hips / Spine / LeftArm`（没有 `mixamorig:` 前缀），比默认 Mixamo 输出更好识别。
> 如果用的是带前缀的版本，需要手建 IK Rig 并逐条填链映射，其中 `LeftArm → upperarm_l` 那组最容易错。

### 4.2 为什么必须"With Skin"

UE5.8 的 Interchange 导入器在处理 FBX 时，如果文件里既没有 mesh 也没有可识别的骨架根，会认为"没有可导入资产"，于是：

- 导入按钮灰色；
- 勾 Import Mesh 无效（无 mesh 可导）；
- 脚本接口报 `produced no assets`。

**这不是设置问题，是文件问题。** 唯一的解是重新下载带 Skin 的版本。

### 4.3 为什么不能删 SkeletalMesh

AnimSequence 本身不含渲染信息，它靠 Skeleton 的 **Preview Mesh** 来显示。删掉 mesh 之后：

- 预览空白；
- 但如果用脚本走的"无 mesh 模式"导入，生成的网格本身就是空网格，即使不删也是空白 —— 这时唯一解还是重新导入带 Skin 的版本。

### 4.4 BlendSpace 为什么不能用脚本改采样点

`UBlendSpace` 里有三份数据：

| 数据 | 说明 |
|---|---|
| `SampleData` | 采样点列表（脚本改的就是它）|
| `GridSamples` | 网格缓存（**非 transient**，随包保存）|
| `BlendSpaceData` | 三角剖分缓存（**非 transient**，随包保存）|

重建网格的函数 `ResampleData()` **不是 UFUNCTION**，属性系统改 `SampleData` 不会触发重建。于是保存/生成缩略图时，三角剖分还指向第 18 个采样，而数组只剩 4 个：

```
Assertion failed: Array index out of bounds: 18 into an array of size 4
```

**结论：采样点只能在混合空间编辑器里拖，不能用脚本改。**

---

## 五、给 AI 协作的提示（UE MCP 工具限制清单）

这一轮我们大量用脚本操作 UE，踩到不少工具边界，记下来省得重复试：

| 限制 | 说明 |
|---|---|
| `create_node` 不能传 `declaring_class` | 除"成员变量 Set/Get"这类节点外，传了会报 `does not exist` |
| 新建变量后节点注册表不刷新 | `变量\|默认\|设置xxx` 会报不存在，需要**打开一次蓝图编辑器**或重开标签页 |
| `add_function_param` **不能传 EventGraph** | 会**直接让编辑器崩溃**（我们崩过一次）。只能用于函数图 / 分发器图 |
| `set_create_event_function` | 必须**先连好** `OutputDelegate → Delegate`，并且**先编译一次**，否则报 `not a compatible function. Valid functions: []` |
| 泛型运算符节点 id | `工具\|运算符\|减`、`工具\|运算符\|小于等于（<=）`；`数学\|浮点数\|float-float` 这种只出现在回读结果里，不能用于创建 |
| `add_function_graph` 的参数名 | 是 `graph_name`，不是 `name` |
| 分发器图读不到 | `read_graph_dsl` 对分发器图/函数图返回空，要用 `get_node_infos` 查 `K2Node_FunctionEntry_0` 的引脚 |
| `GetAllActorsOfClass` 顺序不固定 | 涉及"多角色固定顺序"的逻辑不能依赖它 |
| 别用脚本改 BlendSpace 采样点 | 会崩（见 4.4）|

---

## 六、遗留问题（下次接手注意）

1. **两个动画的 Hips 高度差 27.6cm**：`Crouch Idle` 是深蹲（61.46cm），`Crouched Walking` 是半蹲（89.09cm）。重定向不会改变这个差异，从静止过渡到行走时角色会平滑"抬升"约 28cm。要消除得改动画的 pelvis 曲线或调混合曲线。
2. **根位移为 0（In Place）**：两个动画都没有根运动，移动靠 CharacterMovement 驱动，符合预期。
3. 如果以后要做"空中也能蹲"，得把 `Crouch` 状态从外层挪进 `Locomotion`，并给 `Crouch → Fall` 加 `IsFalling` 条件做优先级。

---

## 七、一句话总结

> Mixamo 素材要 **With Skin** 下载 → 用**自己的骨架**导入 → 用 **`Retarget Animations` + 勾 `bAutoGenerateRetargeter`** 一键重定向到 Mannequin → 混合空间用 **1D** → 状态机里 Crouch **加在 Locomotion 内层** → 别忘了 CharacterMovement 的 **`Can Crouch`** 开关。
> 全程**不要删 SkeletalMesh**，采样点**只在 UI 里改**。
