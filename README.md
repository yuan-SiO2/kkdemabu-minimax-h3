# kkdemabu-minimax-h3

故事→剧本→分镜档案→H3 视频提示词，三阶段（阶段一按需；输入已是剧本就跳过阶段一）。

## 结构（V43.89）

```text
SKILL.md              入口：§0 全局契约 + 分派 + 三拍 + 校验（必读）
agents/openai.yaml    调用侧默认提示词
stages/
  1-script.md         阶段一：改编契约 + R1–R15 + 剧本模板
  2-archive.md        阶段二：R1–R22 + 档案模板
  3-prompts.md        阶段三：R1–R34 + 提示词模板
  2-3-parallel.md    并行三拍与 worker 契约（串行跳过）
references/
  writing.md          段／镜写法、状态机、动作延伸、守恒、物证
  camera.md           景别、机位、20 句官方运镜词、剪辑、构图
  stage3-camera-pov.md       POV／过肩／侧面双人／信息镜／光学（按需）
  aesthetics.md       全画风美学 + 画风落地表
  styles.md           画风候选（导演／艺术风格／喜剧表演；含中国水墨画／3D CG）+ 内部落地 A–F + 官方词 + 库关联 + 脚本风格
  directors.md        导演拍摄手法库（全局；含适合题材、写实怎么拍、喜剧／动画导演候选）
  gags.md             C／D 机关库（按类读）
  interjections.md    叹词库（写气口按类读）
  fight.md            武戏：质量门／接触链／方向受击／§12 武戏库（32 类、机动、单镜密度）
  action.md           动作／表演编排：文戏／武戏／场面的多线动作、节拍、技能／大招、§7 小动作与微表情
  forms.md            形态与变身：角色／道具多形态、非人形、每态独立参考图、变身镜
  stage3-drama.md            文戏灵动
  vfx.md              特效写法规程
  fx.md               特效索引（按组取读）
  fx-element.md       1–7 元素类
  fx-carrier.md       8–15 载体类
  fx-medium.md        16–23 介质类
  fx-feedback.md      24–27 反馈类
  fx-combo.md         28–29 复合与自检
history/learnings.md  经验记录（开工读一次）
tools/
  h3check.py          机械校验；--stage docs 查 skill 自洽
  h3assemble.py       并行分片按编号合并
```

## 用法

```text
python tools/h3check.py 剧本.md --stage 1
python tools/h3check.py 阶段二事件档案.json --stage 2
python tools/h3check.py 阶段三视频文本.json --stage 3 --strict
python tools/h3check.py shards/镜01.json --stage 3 --partial
python tools/h3check.py --stage docs
python tools/h3assemble.py <项目目录>
```

退出码 0＝无 FAIL；`--strict` 把 WARN 也算失败。没有 python 就按册末人判逐条核。

## 边界

- ComfyUI-Yuan-Tool 的 `detailed_description` 只读阶段三 `时间段`；阶段二 `动作` 字段不直接进 H3。最终技能/大招/接触必须落在阶段三正文。
- 一镜一张场景 `<Picture 1>`；同一空间可按需拆档，不按类型强制拆分。更多参考图需升级插件。
- 武戏只用公开 H3 方法的结构（h3-fight、AIKSK、h3-combat-impact 等），不照抄角色、招式、剧情；角色、技能、场景按项目写。
- 连续镜参考 10 秒 vlog 结构：1 段、4 个时间码拍、无硬切；文戏用道具/镜头反应，武戏换接触链。
- 武戏首句从动作中段开始；不写 `stands`／`kneels`／`never the standing pose`。站起、蹲下、蓄力、变身、张口服技、吼叫单独成镜不算武戏；每镜至少 4 次对手身体接触。
