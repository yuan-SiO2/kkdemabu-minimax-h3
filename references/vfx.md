# 特效（官方没有特效专章；按官方约束＋社区 VFX 规范整理）

## 1 官方口径

- 官方 H3 文档把**创意特效**列为商用场景（《H3 亮点功能示例》「视觉创意与内容包装」）；官方没有专门的 VFX 公式。
- 官方 Ref2VA 只要求：**具体的视觉与声音细节**优先于 `cinematic`／`beautiful` 这类抽象词；`detailed_description` 350–500 词；每段 1–3 句（连续镜按内部 `At` 时间码拍检查）。多镜切镜模式 `[Shot 1]` 以风格＋构图开头，后续 `[Shot N]` 以切镜语开头（`the camera cuts to …`）；同一主体／空间／时间可用连续镜（1 个 `时间段`，内部 `At MM:SS` 分拍，不写 cut），不要为了段数强行切镜。
- 下面的特效公式来自社区整理的 MiniMax 提示词语料规范（MiniMax H3 Singularity，非官方）：**不要只写“加酷炫特效”；要写触发、形态、运动、环境响应。**

## 2 特效公式（一段一条链）

`触发 → 形态 → 运动 → 互动（环境／主体） → 余波`

1. **触发**：谁、用什么能力或武器、在哪一点／哪一部位发动（接触点、能量源、光源）。
2. **形态**：颜色、材质、几何（光束／弧／环／雾／碎片／火焰）、尺度（米／楼／手指长）。
3. **运动**：方向、速度、密度、路径、亮度、衰减、扩散或收缩。
4. **互动**：落点被什么击中；环境怎么反应（雪、尘、水、衣发、皮肉、墙、灯、影子、反射、声音）；头发与衣料要受力。
5. **余波**：回弹、残留、燃烧、冻结、涟漪、烟尘散去、光衰减。

**每段 1 个主特效＋1 个环境响应；同一镜主特效 ≤2 个；同一场大战／决战最多一次大招（不同战斗可各一次）。**
**冲击力三件**：尺度参照（船／车／楼／桥／人，至少一件）、速度（`splash`／`whip`／`instant`）、质量（`groan`／`crack`／`sink`／`heave`——写结构受力）。
**大招四拍**：前摇（亮／蓄／震）→ 释放（形态成形）→ 峰值（命中／淹没）→ 余波（退去／残骸）。
**写层级**：同一个特效给远／中／近三种读法；巨构先给尺、再给毁。
**一次只演一次**：同一揭示（云层裂开、巨手探出、门被推开）在同一镜只写一次；后续段写后果的扩散（新的受力对象、光、影、声），不回到原动作。跨镜写递进（更低／更近／更暗），不重演“从天而降”。

## 3 按类型取词 → `fx.md` 索引

`fx.md` 是索引；五组文件共 29 类：`fx-element`／`fx-carrier`／`fx-medium`／`fx-feedback`／`fx-combo`——只读当前镜头用到的组。**元素**（雷霆／电流／火焰／水浪／冰霜／风旋／土岩裂）；**载体**（光能量束／发射弹道／刀光斩击／法阵符文／光柱光幕／爆裂碎晶／裂隙传送门／护盾屏障）；**介质**（爆破／烟尘／火花碎片／雨／雪／雾／血液液体／粒子散景光斑）；**反馈**（打击／光与影／材质／衣发）；**复合配方**。每类给了构成、运动、环境互动、声音、英文范例和常见错误——按本册的链组装，别整段照抄。

## 4 词表（英文，可直接用）

- 形态：`beam, arc, ring, wave, shockwave, ripple, trail, afterimage, sparks, embers, flame, smoke, dust, particles, mist, frost, shards, fragments, glow, aura, halo, shimmer, lightning, bolt, sandstorm`
- 运动：`bursts out, spirals inward, sweeps, races, spills, spreads, climbs, curls, coils, detaches, scatters, drifts, hangs, fades, dissipates, recoils`
- 响应：`hair lifts, cloth snaps, snow bursts, dust rises, stone cracks, water hisses, glass fogs, shadows stretch, lanterns gutter`
- 尺度：`a hand-span, a metre, the height of a tower, a wall of water, hundreds of…`

## 5 档案里的特效定义（跨镜一致）

- 会放特效的主体在**角色／道具档案主描述**里写 `特效：`（颜色／发光部位／形状／尺度／轨迹），紧跟形制锚／资产子句之后。
  例：`特效：掌心白金光刃，刃心一线金，长三十米，拖尾留白`。
- 同一个特效全片同一套写法：颜色、形状、发光部位、声音；状态变了就写变化（缺口、余烬、熄灭）。
- 正文里只写这一条链的**一次发生**与后果；特效名与档案一致。

## 6 强／弱对照

弱：`金光大盛，天空裂开。`

强：`the fissure splits the cloud deck from the ridge toward the towers; gold light pours down the cloud walls in a slow sheet, the snow on the broken roofs turns amber, and the shadows of the towers swing away from the arch.`

弱：`她挥出一道光，击中敌人。`

强：`the blade of light draws a white arc from her hip to her shoulder; a band of gold leaks from the cut and the nearest golem's bronze mask splits along the jaw, its chin spinning off into the snow.`

## 7 自检

- 去掉“特效”这个词，还能画出形状、光、尘、动作吗？不能 → 抽象。
- 触发点、形态、方向、强度、轨迹、环境响应：至少写到 4 项。
- 环境有没有反应（雪／尘／水／衣发／灯／影／声音）？
- 同一事件是否只写一次？同一镜有没有重复揭示？
- 每段是否都有**新事实**（新受力对象／新介质／新人物反应）？
- 颜色、形状、尺度与档案一致吗？
