"""h3check — 机械校验器。用法：python tools/h3check.py <产物> --stage 1|2|3|spine|docs [--strict] [--partial] [--json] [--summary]
只报规则号与行号，不判改法；判不了的留人工。"""; import argparse; import glob; import json; import math; import os; import re; import sys
for _s in (sys.stdout, sys.stderr):
    try: _s.reconfigure(errors='replace')
    except Exception:
        pass
CJK = re.compile('[\\u3400-\\u9fff\\uf900-\\ufaff]'); PUNCT = '，。！？、；：…—·「」『』（）《》〈〉“”‘’"\'.,!?;:()[]{}-–—~ \t\n'; HOOKS = ['巨构揭示', '奇观', '危机逼近', '爆发', '反转', '静默余波', '情绪特写', '追逐', '压迫', '悬念']; TYPES = ['文戏', '武戏', '场面', 'MV']
CAMERA_VERBS = ['The camera zooms in', 'The camera zooms out', 'The camera pans left', 'The camera pans right', 'The camera tilts up', 'The camera tilts down', 'The camera pushes in', 'The camera pulls out', 'The camera trucks left', 'The camera trucks right', 'The camera pedestals up', 'The camera pedestals down', 'The camera arcs around the subject', 'The camera tracks the subject', 'The camera holds a static shot', 'The camera holds the POV', 'The camera rolls clockwise', 'The camera rolls counterclockwise', 'The camera shakes slightly', 'The camera shakes strongly']
NO_PERSON = {'中文版': ['无人穿着', '无人体', '无手', '无模特'], '英文版': ['no person', 'no body', 'no hands', 'no mannequin']}
MODERN = {'中文版': ['电灯', '灯泡', '电线', '开关', '插座', '霓虹', '手机', '塑料', '拉链', '运动鞋', '牛仔裤', '西装', '汽车', '空调', '冰箱', '玻璃窗', '电扇'], '英文版': ['electric light', 'lightbulb', 'light bulb', 'neon', 'wiring', 'socket', 'smartphone', 'plastic', 'zipper', 'sneakers', 'denim', 'air conditioner', 'refrigerator', 'glass window']}
ANCIENT = {'中文版': ['古装', '古代', '仙侠', '武侠', '王朝', '朝代', '宫廷', '民国前'], '英文版': ['ancient', 'dynasty', 'imperial', 'pre-industrial', 'preindustrial', 'xianxia', 'wuxia', 'historical china']}
POSSESSIVE = re.compile("\\b(boy|girl|man|woman|child|mother|father|old man|servant)'s\\b", re.I)
ENTRY_EN = ['enters', 'entering', 'steps in', 'steps through', 'steps into', 'comes in', 'comes through', 'walks in', 'comes into frame', 'enters frame', 'strides in', 'shoulders through', 'picks his way in', 'ducks in', 'edges in']
ENTRY_ZH = ['走进', '跨进', '踏入', '进入', '入画', '迈进来', '推门进来', '进来', '踱进来']; FORCE_RE = re.compile('(door|gate|leaf|water|bucket|basin|jug)', re.I)
MOTION_RE = re.compile('(opens|swings|pours|splashes|spills|gushes|flies|bursts|kicks|shoves|slams|throws|wrenches|sweeps open|takes|scrapes|drives)', re.I)
BARE_PART = re.compile('\\b(?:a|an)\\s+(boot|shoulder|hand|arm|fist|foot|palm|forearm|sleeve|glove|leg)\\s+(?=(?:takes|scrapes|comes|pushes|kicks|opens|closes|reaches|grips|hits|strikes|shoves|slams|drives|sweeps|pulls|turns|swings|lands|rests|settles|rises|drops|lifts|slides|works|goes|finds|closes)\\b)', re.I)
MOTION_EN = set('turns lifts pushes pulls steps kicks opens swings reaches drops sets raises\nlowers shakes nods walks runs grips tightens slides rocks leans bows wipes drags hauls throws\ncatches presses stamps sweeps digs folds tucks shoves rises falls climbs kneels crawls pours\nsplashes spills spins twists wrenches yanks slams bursts settles shifts drums scoops blows\nexhales curls snaps rips tears cuts strikes hits taps knocks raps hoists plants traces brushes\nrubs clutches jabs stabs yanks heaves slings shoves'.split())
MOTION_ZH = '推拉抬转走跑踢开握收放落抖点俯直迈跨抓攥垂拎抱递接掀扯蹭按压塞抽挑蹲跪爬倒泼洒甩砸撞系解绑裹擦抹掰插拔挥扬拍敲捏撕折摊卷铺盖合低回'; EMPTY_MARK = re.compile('(空镜|无人|空无一人|空场|empty|no one|nobody|bare of feet)', re.I); VANISH_RE = re.compile('(消失|凭空|vanish|disappear)', re.I)
VAGUE_RE = re.compile('(还在动|仍在动|余势|微微动着|still moving|keeps moving|continues to move|motion continues|still in motion)', re.I)
EXIT_RE = re.compile(r'出画|离开|走开|退下|转身走|走出|只剩下|leaves|exits|walks away|out of frame|steps out|gone', re.I)
CONT_RE = re.compile(r'仍|还|一直|继续|正|将|准备|保持|盯着|看着|望着|听着|屏住|攥|握|等|忍|still|keeps|remains|continues|about to|waiting|watching|listening|holds|ready to|as if', re.I)
ACTION_RE = re.compile(r'\b(looks?|watches?|stares?|glances?|carries|carrying|holds?|holding|leans?|rolls?|brushes?|tightens?|lifts?|lowers?|presses?|pulls?|pushes?|turns?|steps?|walks?|comes?|goes|sits?|squats?|kneels?|crouches?|rises?|stands?|waits?|listens?|breathes?|shivers?|tucks?|folds?|rubs?|wipes?|digs?|scoops?|gathers?|sorts?|counts?|stacks?|slips?|picks?|sets?|keeps?)\b|看|望|盯|听|站|坐|蹲|跪|走|迈|抬|按|握|攥|搓|擦|收|放|数|抱|拖|推|拉|转身|低头|抬头|点头|摇头|等|忍', re.I)

TIME_OF_DAY_RE = [
    ('night', re.compile(r'\b(night|nighttime|midnight|nocturnal|moonlit|starlit|nightfall)\b|夜|午夜|凌晨|月光|星空|夜色', re.I)),
    ('dawn', re.compile(r'\b(dawn|daybreak|sunrise)\b|黎明|清晨|破晓|拂晓|日出', re.I)),
    ('dusk', re.compile(r'\b(dusk|twilight|sunset|evening)\b|黄昏|傍晚|日落|暮色', re.I)),
    ('day', re.compile(r'\b(day|daylight|daytime|morning|noon|afternoon|sunlight)\b|昼|白天|白昼|日间|上午|下午|正午', re.I)),
]
def time_of_day(text):
    for name, rx in TIME_OF_DAY_RE:
        if rx.search(text): return name
    return None

SCALE_REF_RE = re.compile(r'\b(city|town|village|roof|roofs|tower|towers|street|streets|lane|lanes|gate|gates|wall|walls|door|doors|window|windows|house|houses|cart|carts|bridge|bridges|boat|boats|ship|ships|human|humans|person|persons|people|figure|figures|child|children|boy|girl|man|men|woman|women|flag|flags|lamp|lamps|lantern|lanterns|eave|eaves|beam|beams|step|steps|mountain|mountains|hill|hills|tree|trees|bird|birds|iris|eye|eyes|blade|blades|metre|metres|meter|meters|feet|storey|storeys|story|stories|grain|grain of rice|rice|seed|coin|button|thumb|fingernail|nail)\b|半个人高|人的(?:一半|三分之一|几倍)|一条街|一条巷|一座楼|一栋楼|一座塔|一栋屋', re.I)
HUMAN_SCALE_RE = re.compile(r'\b(city|town|village|roof|roofs|tower|towers|street|streets|lane|lanes|gate|gates|door|doors|window|windows|house|houses|cart|carts|bridge|bridges|boat|boats|ship|ships|human|humans|person|persons|people|figure|figures|child|children|boy|girl|man|men|woman|women|flag|flags|lamp|lamps|lantern|lanterns|eave|eaves|beam|beams|step|steps|iris|eye|eyes|metre|metres|meter|meters|feet|storey|storeys|story|stories)\b|半个人高|人的(?:一半|三分之一|几倍)|一条街|一条巷|一座楼|一栋楼|一座塔|一栋屋', re.I)

def motions_en(text):
    low = re.sub('the camera\\s+[^.;!?]*[.;!?]', ' ', text.lower()); return [i for i, t in enumerate(re.findall('[a-z]+', low)) if t in MOTION_EN]

def motions_zh(text):
    return sum((text.count(ch) for ch in MOTION_ZH))

def first_motion_zh(text):
    idx = [text.find(ch) for ch in MOTION_ZH if ch in text]; return min(idx) if idx else None

def has_entry(p, name=None):
    """段里有没有「入画」动作。给了 name 就要求该动作贴着他（防止「天光横切进来」误判）。"""
    low = p.lower(); hits = []
    for w in ENTRY_EN: hits += [m.start() for m in re.finditer(re.escape(w), low)]
    for w in ENTRY_ZH: hits += [m.start() for m in re.finditer(re.escape(w), p)]
    if not hits: return False
    if not name: return True
    pos = p.find(name)
    if pos < 0: return False
    return any((abs(h - pos) <= 60 for h in hits))
FX_RE = re.compile(r'\b(glow|glows|glowing|glowed|beam|beams|spark|sparks|flame|flames|fire|shockwave|shockwaves|ripple|ripples|trail|trails|trailing|afterimage|afterglow|ember|embers|particle|particles|lightning|flash|flashes|aura|halo|shimmer|shimmers|glint|glints|radiance|luminous|blazing|blaze|bolt|energy|explosion|burst|bursts|blast|blasts|smoke|sandstorm|pressure wave|thunder|arc|arcs|current|currents|discharge|discharges|foam|spray|fireball|fireballs|shield|shields|barrier|barriers|rune|runes|portal|portals|tornado|vortex|whirlwind)\b', re.I)
SKY_REVEAL_RE = re.compile(r'\b(cloud|clouds|sky|fissure|fog|mist|veil|canopy|gap)\b[^.]{0,70}\b(heav|split|roll|peel|part|tear|rip|open|crack|burst|shudder|grind|opens?)\w*', re.I)
GIANT_REVEAL_RE = re.compile(r'\b(hand|hands|finger|fingers|fingertip|palm)\b[^.]{0,70}\b(push|press|descend|lower|emerge|rise|appear|come|comes|came)\w*', re.I)
BODY_RE = re.compile(r'\b(smile|grin|laugh|wink|nod|tilt|lift|rais|lowers?|reach|wave|point|shrug|lean|turn|brush|tuck|cross|fold|hug|pat|blow|blink|squint|bite|chew|sip|set down|pick up|rub|stretch|shake|touch|hold|clench|loosen|wipe|sit|stand|look|watch|gaze|stare|listen|bow|pour|open|close|write|read)\w*', re.I)
REACT_RE = re.compile(r'\b(eyes? (?:curve|narrow|widen|crinkle)|smile|grin|laugh|wink|blink|sigh|breath|gasp|frown|tears?|lip|jaw|shoulders? (?:drop|sag|rise|shake)|head (?:tilts?|drops?|lifts?)|glint|gleam|dimple|pout|shines?)\w*', re.I)
CLOSE_RE = re.compile(r'\\b(fade|fades|faded|fading|hold|holds|held|rest|rests|rested|stay|stays|stayed|settle|settles|settled|end|ends|ended|still|freeze|freezes)\\b|淡出|定格|停住|静止|结束', re.I)
ATK_RE = re.compile(r'\b(swing|slash|thrust|strike|struck|kick|punch|charge|lunge|jab|sweep|hack|stab|cleave|cleft|slam|batter|hit|headbutt|elbow|shove|grab|wrench|twist|throw|fling|bite|claw|fire|fires|fired|firing|shoot|shoots|shooting|aim|aims|aimed|discharge|discharges|discharged|blast|blasts|blasted)\w*', re.I)
DEF_RE = re.compile(r'\b(block|parr|duck|slip|slide|evade|dodge|sidestep|brace|catch|hook|wrench|twist|shield|guard|cover|dive|dives|dived|hunker|hunkers|bend|lean|absorb|take|turns? (?:inside|aside|away|under)|drops? (?:her|his) (?:shoulder|head|chin)|weaves?|rolls?|tucks?)\w*', re.I)
HIT_RE = re.compile(r'\b(stagger|reel|stumble|recoil|skid|fall|fell|drop|topple|knock|crack|split|sever|gash|bleed|bruise|thud|break|broke|burst|snap|shatter|shake|wince|gasp|cough|spit|slam|hit|hits|hitting|connect|connects|connected|slump|slumps|sprawl|sprawls|crumple|crumples|hurl|hurled|hurling|fling|flung|knocked|launch|launched)\w*', re.I)
CHASE_RE = re.compile(r'\b(run|runs|running|chase|chases|chased|dash|dashes|leap|leaps|jump|jumps|sprint|sprints|dive|dives|pursue|pursues|flee|flees|escape|escapes|climb|climbs|glide|glides|fly|flies|flew|swing|swings|sneak|sneaks|creep|creeps|stealth|stalk|stalks|track|tracks)\w*', re.I)
CONTACT_RE = re.compile(r'\b(strikes?|struck|hits?|slams?|punches?|kicks?|slashes?|pierc(?:es?|ed|ing)|stabs?|bites?|grabs?|catches?|seizes?|throws?|flings?|hurls?|crash(?:es|ed|ing)?|collid(?:e|es|ed|ing)|clash(?:es|ed|ing)?|blocks?|parr(?:y|ies|ied)|impacts?|knocks?|tackles?|shoves?|wrenches?|rips?|tears?|cracks?|splinters?|sever(?:s|ed|ing)?|plows?|ploughs?)\b|撞|击中|命中|打中|刺入|劈|砍|砸|抓|掐|甩开|撞飞|击退|格挡|挡住|弹开|撕', re.I)
DIRECTION_RE = re.compile(r'\b(back|backward|backwards|rear|away|recoil|hurled|flung|skid|slides? back|stagger|reels?|stumbles?|kneel|kneels|down|downward|upward|lifted|left|right|sideways|forward)\w*|后|退|倒|仰|侧|上|下', re.I)
ERA_SPECIFIC = re.compile(r'(秦|汉|唐|宋|元|明|清|民国|隋|晋|魏|蜀|吴|辽|金|西夏|吐蕃|大理|先秦|春秋|战国|五代|南北朝|北宋|南宋|东晋|西汉|东汉|唐末|宋末|明末|清末|\b(?:1[0-9]|20)\d{2}\s*(?:s|年代|年)\b|\b(?:tang|song|ming|qing|han|yuan|sui|liao|jin|republic|northern song|southern song)\b|\b(?:1[0-9]|20)\d0s\b)', re.I)
ERA_TAG = {'中文版': '形制锚', '英文版': 'era anchor'}; ASSET_TAG = {'中文版': '资产', '英文版': 'asset'}
LABELS = {'中文版': ['形制锚', '空间层次', '通道轴', '尺度层', '人群层', '介质层', '陈设', '可读文字', '光线锚', '资产'], '英文版': ['era anchor', 'spatial layers', 'axis', 'scale', 'crowd', 'medium', 'furnishings', 'readable text', 'light anchor', 'asset']}

def core_text(s, gl, drop=()):
    """按子标签切段，丢掉 drop 里那几段（形制锚／资产／陈设／可读文字…），其余拼回来。

    被丢的子句在第一个分号处收尾（规范要求子句内部不用分号），余下仍算正文。
    """
    labels = LABELS.get(gl, LABELS['中文版']); hits = sorted(((s.find(l), l) for l in labels if s.find(l) >= 0))
    if not hits: return s
    pieces, prev, lab = ([], 0, None)
    for pos, l in hits:
        if pos > prev: pieces.append((lab, s[prev:pos]))
        prev, lab = (pos, l)
    pieces.append((lab, s[prev:])); out = []
    for lb, txt in pieces:
        if lb in drop:
            cuts = [p for p in (txt.find('；'), txt.find(';')) if p >= 0]; cut = min(cuts) if cuts else -1; out.append(s[0:0] if cut < 0 else txt[cut + 1:])
        else: out.append(txt)
    return ''.join(out)
CAM_TAILS = [v.lower()[len('the camera '):] for v in CAMERA_VERBS]

def read(path):
    with open(path, encoding='utf-8') as f:
        return f.read()

class Report:

    def __init__(self, path):
        self.path = path; self.items = []

    def add(self, level, rule, line, msg):
        self.items.append({'level': level, 'rule': rule, 'line': line, 'msg': msg})

    def fail(self, rule, line, msg):
        self.add('FAIL', rule, line, msg)

    def warn(self, rule, line, msg):
        self.add('WARN', rule, line, msg)

    def ok(self, rule, msg):
        self.add('OK', rule, 0, msg)

def cjk(s):
    return len(CJK.findall(s))

def words(s):
    return len([w for w in re.split('\\s+', s.strip()) if w])

def unit(gen_lang, s):
    """字数口径：中文版数汉字，英文版数词。"""
    return words(s) if gen_lang == '英文版' else cjk(s)

def strip_jsonc(text):
    """去掉 // 行注释（保留字符串内的 //），返回（纯净文本，行号映射）。"""
    out, i, n = ([], 0, len(text)); in_str = esc = False
    while i < n:
        ch = text[i]
        if in_str:
            out.append(ch)
            if esc: esc = False
            elif ch == '\\': esc = True
            elif ch == '"': in_str = False
            i += 1; continue
        if ch == '"':
            in_str = True; out.append(ch); i += 1; continue
        if ch == '/' and i + 1 < n and (text[i + 1] == '/'):
            while i < n and text[i] != '\n': i += 1
            continue
        out.append(ch); i += 1
    return ''.join(out)

def shot_len(typ):
    m = re.match('^(文戏|武戏|场面|MV)：(\\d+)秒$', (typ or '').strip()); return (m.group(1), int(m.group(2))) if m else (None, None)

def seg_bands(L):
    """官方 H3 duration guidelines：~5s 2–3、~8s 3–4、~10s 4–5、~15s 5–8 段；其间线性。"""
    if L <= 5: return (2, 3)
    if L == 8: return (3, 4)
    if L == 10: return (4, 5)
    if L == 15: return (5, 8)
    return (max(2, int(L / 2.8 + 0.5)), min(8, int(L / 1.9 + 0.5)))

def seg_range(kind, L):
    """段数允许区间（官方时长分段）。"""
    return seg_bands(L)

def density_range(L, dialogue_heavy=False):
    """每镜（一次生成）密度，照官方 ref-en.txt：detailed_description 350–500 English words，
    不随镜长缩放；对白密集按台词时间轴优先、不硬凑字数（下限放开）。"""
    lo_c, hi_c, lo_e, hi_e = (550, 800, 350, 500) if not dialogue_heavy else (0, 800, 0, 500)
    return ((lo_c, hi_c), (lo_e, hi_e))
DIALOGUE_RE = re.compile('^([^〔\\s][^（）]*?)（([^（）]+)）：(.+)$'); INTERJ_MD = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'references', 'interjections.md')

def load_interjections():
    try: txt = read(INTERJ_MD)
    except OSError:
        return None
    m = re.search('```csv\\n(.*?)```', txt, re.S)
    if not m: return None
    rows = {}
    for ln in m.group(1).strip().splitlines()[1:]:
        parts = [p.strip() for p in ln.split(',')]
        if len(parts) < 5: continue
        cat, zh, en, act, era = parts[:5]; rows[zh] = (cat, en, act, era)
    return rows

def script_dialogue(path):
    """从 剧本.md 取出台词序列（按出现顺序，逐字，含叹词）。"""
    lines = read(path).splitlines(); out = []
    for ln in lines:
        s = ln.strip()
        if not s or s.startswith('〔') or (s.startswith('第') and '集' in s[:4]): continue
        m = DIALOGUE_RE.match(s)
        if m: out.append(m.group(3).strip())
    return out

def script_interjections(path):
    """剧本里标了「叹词」的短句（气口台词），阶段三这些 <d> 必须挂在动作上。"""
    out = set()
    for ln in read(path).splitlines():
        m = DIALOGUE_RE.match(ln.strip())
        if m and '叹词' in m.group(2): out.add(m.group(3).strip())
    return out

def dialogue_in_json(obj):
    """从阶段三产物取出 <d> 里的台词序列；<scenetrans> 跨段拼接，<cutoff> 剥离。"""
    raw = []
    for shot in obj.get('分镜序列', []):
        for para in shot.get('时间段', []):
            for m in re.finditer('<d>(?:\\[[^\\]]*\\])?(.*?)</d>', para, re.S): raw.append(m.group(1).strip())
    out = []; cur = None
    for i, chunk in enumerate(raw):
        marked = '<scenetrans>' in chunk
        text = chunk.replace('<scenetrans>', '').strip()
        if cur is None: cur = text
        else:
            need = ' ' if (cur and text and re.match(r'[A-Za-z0-9]', text) and re.search(r'[A-Za-z0-9]$', cur)) else ''
            cur += need + text
        if not marked or (i + 1 < len(raw) and '<scenetrans>' not in raw[i + 1]):
            out.append(cur.replace('<cutoff>', '').strip()); cur = None
    if cur is not None: out.append(cur.replace('<cutoff>', '').strip())
    return out

def check_stage1(path, rep, strict=False):
    text = read(path); lines = text.splitlines(); need = ['《', '画风：', '美术总则：', '手法：', '角色｜口音｜语速｜造型要点', '画外音｜口音｜语速｜无外形', '取材（', '时代与地域：', '人物外貌：', '道具：', '场景：', '拍摄检查表', '道具线闭合：', '因果线：', '夸张线：', '账目：', '时长：']
    for k in need:
        if k not in text: rep.fail('S1-01', 0, f'缺开头块／检查表条目：{k}')
    m = re.search('^画风：([A-F])｜(.+)$', text, re.M)
    if not m: rep.fail('S1-02', 0, '画风行不合格式「画风：<A–F>｜<候选名（导演名或艺术风格名）>」')
    if re.search('(?<![A-Za-z])[A-F] 档', text): rep.fail('S1-02', 0, '正文出现「X 档」')
    gl_m = re.search(r"^生成语言：\s*(中文版|英文版)", text, re.M)
    if gl_m and gl_m.group(1) == "英文版":
        for i, ln in enumerate(lines, 1):
            s = ln.strip()
            if s.startswith("〔") and re.search(r"[\u4e00-\u9fff]", s):
                rep.fail("S1-11", 0, f"L{i} 英文版剧本的〔〕动作行写了中文——剧本正文随生成语言")
    ep_re = re.compile('^第(\\d+)集 · 本集约 (\\d+) 秒\\s*$'); sc_re = re.compile('^(\\d+):(\\d+)[–\\-](\\d+):(\\d+)\\s·\\s(.+?)\\s·\\s(.+)$'); eps, scenes = ([], [])
    for i, ln in enumerate(lines, 1):
        s = ln.strip(); me = ep_re.match(s)
        if me: eps.append((i, int(me.group(1)), int(me.group(2))))
        ms = sc_re.match(s)
        if ms:
            a = int(ms.group(1)) * 60 + int(ms.group(2)); b = int(ms.group(3)) * 60 + int(ms.group(4)); scenes.append((i, a, b))
    if not eps: rep.fail('S1-03', 0, '缺集界行「第NN集 · 本集约 NN 秒」')
    _era = next((x for x in lines if x.strip().startswith('时代与地域：')), '')
    if _era and not ERA_SPECIFIC.search(_era):
        rep.fail('S1-13', 0, '时代与地域没有具体年代（朝代或公元纪年）——「古装／乡下」判不了时代；虚构王朝写「参照某朝」')
    if re.search(r'时代与地域：[^\n]*(古装|古代|王朝|仙侠|古风)', text):
        for i, ln in enumerate(lines, 1):
            if ln.count('｜') == 3 and re.search(r'发短|短发|寸头', ln):
                rep.fail('S1-12', 0, f'L{i} 古装角色写了「发短／短发」——未冠是指没戴冠，头发仍束起')
    if not scenes: rep.fail('S1-03', 0, '缺场行「时间码 · 场景 · 位置」')
    # S1-14 画面层（每场：画面／运镜／特效／声 四行；头部可带 镜头语法／声音骨架）
    if scenes:
        _names = set()
        for ln in lines:
            parts = [x.strip() for x in ln.split('｜')]
            if len(parts) >= 4 and parts[0] not in ('角色', '画外音', ''): _names.add(parts[0])
        for _i, _a, _b in scenes:
            _ms = sc_re.match(lines[_i - 1].strip())
            if _ms: _names.add(_ms.group(5))
        _en = bool(gl_m and gl_m.group(1) == '英文版')
        _labels = ('画面：', '动作：', '运镜：', '特效：', '声：')
        for _k, (_ln, _st, _en_t) in enumerate(scenes):
            _end = scenes[_k + 1][0] if _k + 1 < len(scenes) else len(lines) + 1
            _block = [x.strip() for x in lines[_ln - 1:_end - 1]]
            for _lab in _labels:
                _val = next((x[len(_lab):].strip() for x in _block if x.startswith(_lab)), None)
                if _val is None: rep.fail('S1-14', _ln, f'L{_ln} 场缺 `{_lab}` 行（画面与动作层：画面／动作／运镜／特效／声）')
                elif not _val: rep.fail('S1-14', _ln, f'L{_ln} `{_lab}` 行为空')
                elif _en:
                    _v2 = _val
                    for _nm in sorted(_names, key=len, reverse=True):
                        if _nm: _v2 = _v2.replace(_nm, '')
                    if re.search('[\u4e00-\u9fff]', _v2): rep.fail('S1-14', _ln, f'L{_ln} 英文版 `{_lab}` 行写了中文（人物/场景名除外）')
        if _en:
            for _ix, _s0 in enumerate(lines, 1):
                _s0 = _s0.strip()
                for _lab in ('镜头语法：', '声音骨架：'):
                    if _s0.startswith(_lab) and _s0[len(_lab):].strip():
                        _v2 = _s0[len(_lab):]
                        for _nm in sorted(_names, key=len, reverse=True):
                            if _nm: _v2 = _v2.replace(_nm, '')
                        if re.search('[\u4e00-\u9fff]', _v2): rep.fail('S1-14', _ix, f'L{_ix} 英文版 `{_lab}` 行写了中文（人物/场景名除外）')
    if scenes and eps:
        ep_bounds = [e[0] for e in eps] + [len(lines) + 1]
        for i, st, en in scenes:
            if not (4 <= en - st <= 60):
                rep.fail('S1-03', 0, f'L{i} 场长 {en - st} 秒不在 4–60 秒')
        for k, (ln, epno, total) in enumerate(eps):
            seg = [s for s in scenes if ep_bounds[k] < s[0] < ep_bounds[k + 1]]
            if not seg:
                rep.fail('S1-03', ln, f'第{epno:02d}集没有场'); continue
            if seg[0][1] != 0: rep.fail('S1-03', seg[0][0], f'第{epno:02d}集首场不从 0:00 起')
            for a, b in zip(seg, seg[1:]):
                if b[1] != a[2]: rep.fail('S1-03', b[0], '场与场时间码不相接')
            got = sum((b - a for _, a, b in seg))
            if got != total: rep.fail('S1-03', ln, f'第{epno:02d}集场长合计 {got} 秒 ≠ 集首 {total} 秒')
        if eps[0][1] != 1: rep.fail('S1-03', eps[0][0], '集号不从第01集起')
    if scenes:
        ep_bounds = [e[0] for e in eps] + [len(lines) + 1]
        for k in range(len(scenes)):
            start = scenes[k][0]; end = scenes[k + 1][0] if k + 1 < len(scenes) else len(lines); block = lines[start:end]
            if not any((x.strip().startswith('〔') for x in block)): rep.fail('S1-04', start, '该场没有〔〕动作行')
    lib = load_interjections(); era_line = next((x for x in lines if x.strip().startswith('时代与地域：')), ''); ancient = any((w in era_line for w in ('古装', '古代', '仙侠', '武侠', '王朝', '朝代'))); interj_by_scene = {}
    for i, ln in enumerate(lines, 1):
        mm = DIALOGUE_RE.match(ln.strip())
        if not mm or '叹词' not in mm.group(2): continue
        body = mm.group(3).strip()
        if CJK.search(body):
            n = len([c for c in body if c not in PUNCT and (not c.isspace())])
            if n > 4: rep.fail('S1-09', i, f'叹词 {n} 字 > 4 字{body[:12]}')
        else:
            n = len([w for w in re.split('\\s+', body.strip(PUNCT)) if w])
            if n > 3: rep.fail('S1-09', i, f'叹词 {n} 词 > 3 词：{body[:20]}')
        if lib is not None:
            key = body.strip(PUNCT).strip(); ent = lib.get(key)
            if ent is None: ent = next((v for k, v in lib.items() if v[1].lower() == key.lower()), None)
            if ent is None: rep.fail('S1-10', i, f'叹词「{key}」不在库中——从 `references/interjections.md` 取')
        near = lines[max(0, i - 3):i - 1] + lines[i:i + 2]
        if not any((x.strip().startswith('〔') for x in near)): rep.fail('S1-09', i, '叹词没挨着〔〕动作')
        for k, sc in enumerate(scenes, 1):
            s0 = sc[0]; s1 = scenes[k][0] if k < len(scenes) else len(lines) + 1
            if s0 <= i < s1: interj_by_scene[s0, s1] = interj_by_scene.get((s0, s1), 0) + 1
    for (s0, s1), n in interj_by_scene.items():
        if n > 2: rep.fail('S1-09', s0, f'该场叹词 {n} 处 > 2 处')
    in_cast = False
    for i, ln in enumerate(lines, 1):
        s = ln.strip()
        if s.startswith('角色｜口音｜语速｜造型要点'):
            in_cast = True; continue
        if s.startswith('画外音｜'):
            in_cast = False; continue
        if s.startswith('取材'): in_cast = False
    for i, ln in enumerate(lines, 1):
        s = ln.strip()
        if s.startswith('画外音｜'): continue
    for i, ln in enumerate(lines, 1):
        s = ln.strip()
        if s.startswith('动作：') and re.search(r'【(?:Skill|Ultimate|技能|大招)', s) and not re.search(r'【(?:Combat|战斗型)', s):
            rep.fail('S1-15', 0, f'L{i} 动作行有 Skill／Ultimate 但没有 `【Combat·类型】`／`【战斗型·类型】` 标记——从 fight.md §12 选战斗类型')
        if s.startswith('动作：') and re.search(r'【(?:Combat|战斗型)', s):
            _contacts = len(CONTACT_RE.findall(s))
            if _contacts < 4:
                rep.fail('S1-16', 0, f'L{i} 武戏动作行只有 {_contacts} 次身体接触——每 8–15 秒至少 4 次实际命中/格挡/抓摔/撞飞；站着、起身、张口服技、变身、吼叫不算武戏')
    tail = [x for x in lines if x.strip()]; return rep

def load_stage2(path):
    raw = read(path)
    if not raw.lstrip().startswith('{'): raise ValueError('JSON 须以 { 开头、零引言')
    return (json.loads(strip_jsonc(raw)), raw)

def check_stage2(path, rep, strict=False):
    try: obj, raw = load_stage2(path)
    except Exception as e:
        rep.fail('S2-01', 0, f'JSON 解析失败：{e}'); return rep
    need = ['作品名', '生成语言', '整体风格', '歌曲总时长', '口型对齐', '统计', '角色档案', '音色档案', '画外音档案', '道具档案', '场景档案', '分集分镜', '分镜情节']
    for k in need:
        if k not in obj: rep.fail('S2-01', 0, f'缺字段：{k}')
    gl = obj.get('生成语言', '中文版'); cast = obj.get('角色档案') or []; voice = obj.get('音色档案') or []; off = obj.get('画外音档案') or []; props = obj.get('道具档案') or []; scenes = obj.get('场景档案') or []; shots = obj.get('分镜情节') or []
    _script_path = os.path.join(os.path.dirname(os.path.abspath(path)), '剧本.md')
    _style_director = None
    if os.path.exists(_script_path):
        try:
            _m = re.search(r'^画风：E[｜|](.+)$', open(_script_path, encoding='utf-8').read(), re.M)
            if _m: _style_director = _m.group(1).strip()
        except Exception:
            pass
    if _style_director:
        _style_terms = [x.strip() for x in re.split('[,，]', str(obj.get('整体风格', ''))) if x.strip()]
        if len(_style_terms) < 4:
            rep.fail('S2-33', 0, f'整体风格只有 {len(_style_terms)} 项（{obj.get("整体风格")}）——选 E 导演时须带 2–3 条导演取词（如 desaturated／monumental scale／slow push／suspended dust），不能只写官方风格词')
    stat = obj.get('统计', ''); want = f'角色 {len(cast)} · 音色 {len(voice)} · 画外音 {len(off)} · 道具 {len(props)} · 场景 {len(scenes)}'; marks = re.findall('//\\*\\*第(\\d+)集，共 (\\d+) 分镜，本集约 (\\d+) 秒\\*\\*//', raw)
    if not marks: pass
    else:
        nos = [int(e) for e, _, _ in marks]; total_shots = sum((int(n) for _, n, _ in marks)); ep_decl = re.search('共 (\\d+) 集 · 共 (\\d+) 镜', obj.get('分集分镜', ''))
    nums = [s.get('编号') for s in shots]
    if nums != list(range(1, len(nums) + 1)):
        bad = next((i + 1 for i, v in enumerate(nums) if v != i + 1), None); rep.fail('S2-06', 0, f"编号须从 1 连续；第 {bad} 条是 {(nums[bad - 1] if bad and bad <= len(nums) else '?')}")
    names_cast = set()
    for s in cast: names_cast.add(s.split('，')[0].split('：')[0].strip())
    names_prop = set()
    for s in props: names_prop.add(s.split('，')[0].split('：')[0].strip())
    names_scene = set()
    for s in scenes: names_scene.add(s.split('，')[0].split('：')[0].strip())
    scene_tod = {}
    for s in scenes:
        _mt = re.search(r'(?:光线锚|light anchor)[：:]\s*([^;；]+)', s, re.I)
        if _mt:
            _tt = time_of_day(_mt.group(1))
            if _tt: scene_tod[s.split('，')[0].split('：')[0].strip()] = _tt
    all_names = names_cast | names_prop | names_scene
    for nm in all_names:
        if re.search(r'[，,：:；;、]', nm): rep.fail('S2-23', 0, f'名称「{nm}」含分隔符——插件会在此截断，名称必须干净')
    for a in all_names:
        for b in all_names:
            if a != b and a and a in b: rep.fail('S2-23', 0, f'名称「{a}」是「{b}」的子串——替换会切碎，名称须互不为子串')
    for items, label in ((cast, '角色档案'), (props, '道具档案'), (scenes, '场景档案')):
        for idx, s in enumerate(items):
            if '补充：' in s: rep.fail('S2-23', 0, f'{label}[{idx + 1}] 含「补充：」——插件在此截断，后面的描述不会进提示词')
    GENDER_RE = re.compile(r'女|男|\bwoman\b|\bman\b|\bfemale\b|\bmale\b|\bgirl\b|\bboy\b|\bactress\b|\bactor\b', re.I)
    NONHUMAN_RE = re.compile(r'非人形|non[- ]?human', re.I)
    for idx, s in enumerate(cast):
        if NONHUMAN_RE.search(s): continue
        if not GENDER_RE.search(s): rep.warn('S2-24', 0, f'角色档案[{idx + 1}] 没写性别词——人形角色请补性别；非人形请加「非人形：」标记')
    for idx, s in enumerate(scenes):
        body = core_text(s, gl, {'可读文字', 'readable text'}); hit = sorted({n for n in names_cast | names_prop if n and n in body})
        if hit: rep.fail('S2-18', 0, f'场景档案[{idx + 1}] 出现角色／道具名 {hit}——下游按整条出图，会把人和物画进空景')
    sp = os.path.join(os.path.dirname(os.path.abspath(path)), '剧本.md')
    cast_order = [c.split('，')[0].split('：')[0].strip() for c in cast]
    for sh in shots:
        tag = sh.get('编号'); seq = sh.get('出现角色') or []; idx = [cast_order.index(c) if c in cast_order else -1 for c in seq]
        if -1 in idx: continue
        if idx != sorted(idx): rep.fail('S2-20', 0, f'镜{tag} 出现角色顺序 {seq} 与角色档案序不一致')

    if gl == '英文版':
        names = names_cast | names_prop | names_scene
        def _strip(s):
            s = re.sub(r'(readable text|可读文字)\s*[：:]\s*[^;；]*', ' ', s, flags=re.I)
            for n in names: s = s.replace(n, ' ')
            return s
        for items, label in ((cast, '角色档案'), (props, '道具档案'), (scenes, '场景档案')):
            for idx, s in enumerate(items):
                if cjk(_strip(str(s))): rep.fail('S2-22', 0, f'{label}[{idx + 1}] 英文版正文里有中文（名称与可读文字除外）')
        for sh in shots:
            for key in ('标题', '情节', '在场位置', '尺度锚点', '镜头设计', '画面质感', '运镜方式'):
                v = str(sh.get(key, ''))
                if cjk(_strip(v)): rep.fail('S2-22', 0, f"镜{sh.get('编号')} `{key}` 英文版里写了中文")
    def band(items, lo, hi, label, rule='S2-07', drop=()):
        for idx, s in enumerate(items):
            n = unit(gl, core_text(s, gl, set(drop)))
            if n < lo: rep.warn(rule, 0, f'{label}[{idx + 1}] {n} 字/词 < {lo}')
            elif n > hi: rep.warn(rule, 0, f'{label}[{idx + 1}] {n} 字/词 > {hi}')
    if gl == '英文版':
        band(cast, 20, 80, '角色档案', drop=('era anchor',)); band(voice, 13, 40, '音色档案'); band(off, 13, 40, '画外音档案'); band(props, 20, 60, '道具档案', drop=('era anchor', 'asset'))
        band(scenes, 80, 160, '场景档案', drop=('furnishings', 'readable text', 'era anchor', 'asset'))
    else:
        band(cast, 30, 120, '角色档案', drop=('形制锚',)); band(voice, 20, 60, '音色档案'); band(off, 20, 60, '画外音档案'); band(props, 30, 90, '道具档案', drop=('形制锚', '资产')); band(scenes, 120, 240, '场景档案', drop=('陈设', '可读文字', '形制锚', '资产'))
    layer_tags = {'中文版': ['空间层次', '通道轴', '尺度层', '人群层', '介质层', '陈设'], '英文版': ['spatial layers', 'axis', 'scale', 'crowd', 'medium', 'furnishings']}
    for idx, s in enumerate(scenes):
        for t in layer_tags.get(gl, layer_tags['中文版']):
            if t not in s: rep.fail('S2-08', 0, f'场景档案[{idx + 1}] 缺子标签「{t}」')
        if gl == '英文版':
            if 'light anchor' not in s: rep.fail('S2-08', 0, f'场景档案[{idx + 1}] 缺 light anchor')
        elif '光线锚' not in s: rep.fail('S2-08', 0, f'场景档案[{idx + 1}] 缺光线锚')
        tags = layer_tags.get(gl, layer_tags['中文版'])
        for t in tags:
            if re.search(re.escape(t) + '\\s*[：:]?\\s*(无|没有|N/A)\\s*(?=[；;。，,、]|$)', s): rep.fail('S2-08', 0, f'场景档案[{idx + 1}]「{t}」写了「无」——要写空场的样子')
    era_tag = ERA_TAG.get(gl, ERA_TAG['中文版']); asset_tag = ASSET_TAG.get(gl, ASSET_TAG['中文版'])
    _sp2 = os.path.join(os.path.dirname(os.path.abspath(path)), '剧本.md')
    _era_line = next((x for x in read(_sp2).splitlines() if x.strip().startswith('时代与地域：')), '') if os.path.exists(_sp2) else ''
    _era_tok = ERA_SPECIFIC.search(_era_line)
    for items, label in ((cast, '角色档案'), (props, '道具档案'), (scenes, '场景档案')):
        for idx, s in enumerate(items):
            if era_tag not in s: rep.fail('S2-14', 0, f'{label}[{idx + 1}] 缺 `{era_tag}`——不写形制锚，出图会按默认现代画')
            else:
                _m = re.search(r'[，,：:；;、]', s)
                _rest = s[_m.end():].lstrip() if _m else s
                if not _rest.startswith(era_tag):
                    rep.fail('S2-14', 0, f'{label}[{idx + 1}] 形制锚没写在最前——必须「名称，形制锚…」，末尾写等于没强调')
                _clause = s.split(era_tag, 1)[1].split(';')[0].split('；')[0]
                if not ERA_SPECIFIC.search(_clause):
                    rep.fail('S2-14', 0, f'{label}[{idx + 1}] 形制锚没有具体年代（朝代或公元纪年）：「{_clause.strip()[:24]}」——「古装／乡下」判不了时代')
                if gl == '中文版' and _era_tok and _era_tok.group(0) not in _clause:
                    rep.fail('S2-14', 0, f'{label}[{idx + 1}] 形制锚的年代与剧本「{_era_tok.group(0)}」不一致——阶段一已定稿，阶段二只翻译')
                clause = s.split(era_tag, 1)[1].split(';')[0]
                if gl == '英文版' and re.search('[\u4e00-\u9fff]', clause): rep.fail('S2-14', 0, f'{label}[{idx + 1}] 英文版形制锚里混了中文：{clause.strip()[:20]}')
                if re.search('域·|大陆|世界|位面', clause): rep.fail('S2-14', 0, f'{label}[{idx + 1}] 形制锚写了世界观专名，模型不认识：{clause.strip()[:20]}')
    blob = ' '.join(cast + props + scenes).lower(); ancient = any((w.lower() in blob for w in ANCIENT[gl]))
    if ancient:
        HAIR_RE = re.compile(r'发髻|束发|总角|长发|披发|冠|巾|帽|簪|辫|光头|僧|topknot|bun\b|long hair|crown|cap\b|hairpin|queue|braid|shaved|monk', re.I)
        SHORT_RE = re.compile(r'短发|发短|寸头|short(?:\s+\w+){0,2}\s+hair|cropped hair|buzz cut|undercut', re.I)
        for idx, s in enumerate(cast):
            if NONHUMAN_RE.search(s): continue
            if SHORT_RE.search(s): rep.fail('S2-25', 0, f'角色档案[{idx + 1}] 古装写了短发——未冠＝没戴冠，头发仍束起')
            elif not HAIR_RE.search(s): rep.warn('S2-26', 0, f'角色档案[{idx + 1}] 没写发式（束发／发髻／冠巾帽）——出图会按默认短发画')
    for idx, s in enumerate(props):
        if asset_tag not in s: rep.fail('S2-15', 0, f'道具档案[{idx + 1}] 缺 `{asset_tag}:` 子句（单件／无人／纯白底）')
        else:
            seg = s.split(asset_tag, 1)[1].lower(); miss = [w for w in NO_PERSON[gl] if w.lower() not in seg]
            if miss: rep.fail('S2-15', 0, f'道具档案[{idx + 1}] 资产子句缺 {miss}——会被画成人穿着／拿着')
        m = POSSESSIVE.search(s)
    for idx, s in enumerate(scenes):
        if asset_tag not in s: rep.fail('S2-16', 0, f'场景档案[{idx + 1}] 缺 `{asset_tag}:` 子句（写该时代光源）')
        elif ancient:
            seg = s.split(asset_tag, 1)[1].lower()
            if not any((w in seg for w in ('油灯', '烛', '灯笼', '火把', '炭盆', '松明', '酥油灯', '月光', '雪光', '天光', '日光', 'lamp', 'candle', 'lantern', 'torch', 'brazier', 'firelight', 'moonlight', 'daylight', 'sunlight'))): rep.fail('S2-16', 0, f'场景档案[{idx + 1}] 古装场景的资产子句写该时代光源（油灯／烛／灯笼／火把／炭盆／月光）')
    if ancient:
        for items, label in ((cast, '角色档案'), (props, '道具档案'), (scenes, '场景档案')):
            for idx, s in enumerate(items):
                body = core_text(s, gl, {era_tag, asset_tag}); hit = [w for w in MODERN[gl] if w.lower() in body.lower()]
                if hit: rep.fail('S2-16', 0, f'{label}[{idx + 1}] 形制锚是古装却出现现代物：{hit[:3]}')
    for idx, s in enumerate(scenes):
        _m27 = re.search(r'(cloud|sky|云|天空)[^.;；。]{0,70}(fissure|split|tear|open|wound|裂|开)|(fissure|split|tear|open|wound|裂)[^.;；。]{0,70}(cloud|sky|云|天空)|(giant|colossal|giant hand|垂天之手)[^.;；。]{0,40}(hand|palm|掌|手)|starfield|star field|星野', s, re.I)
        if _m27: rep.fail('S2-27', 0, f'场景档案[{idx + 1}] 写进了场面事件「{_m27.group(0)[:32]}」——场景档案只写中性空间与基础光；天裂／巨手／星野写在场面镜的 画面／特效 里')
    for idx, s in enumerate(shots):
        ln = 0; tag = s.get('编号', idx + 1); kind, L = shot_len(s.get('类型'))
        if not kind: rep.fail('S2-09', 0, f'镜{tag} 类型格式须「文戏：8秒」这类')
        elif kind not in TYPES: rep.fail('S2-09', 0, f"镜{tag} 类型只取 {'／'.join(TYPES)}")
        if kind and kind in TYPES:
            _sec = shot_len(str(s.get('类型')))[1]
            if _sec is None or not (4 <= _sec <= 15):
                rep.fail('S2-09', 0, f'镜{tag} 时长 {s.get("类型")} 不在 4–15 秒——超过 15 秒必须拆镜')
            if kind == '武戏' and _sec is not None and _sec < 8:
                rep.fail('S2-30', 0, f'镜{tag} 武戏 {_sec} 秒偏短——完整武戏镜不低于 8 秒（推荐 10 秒／5 段）；短促动作并入相邻镜或作过场')
        if '→' not in str(s.get('情节', '')): rep.fail('S2-09', 0, f'镜{tag} 情节须写 A → B')
        if not str(s.get('动作', '')).strip():
            rep.fail('S2-34', 0, f'镜{tag} 缺 `动作` 字段——把阶段一该场的 Beat／Combat／Skill／Ultimate 动作拍带进阶段二，不能只留一句情节')
        if kind == '武戏':
            _contacts = len(CONTACT_RE.findall(str(s.get('动作', ''))))
            if _contacts < 4:
                rep.fail('S2-35', 0, f"镜{tag} 武戏 `动作` 字段只有 {_contacts} 次身体接触——至少 4 次命中／格挡／抓摔／撞飞；不能只写蓄力、变身、张口服技或吼叫")
        if s.get('视觉钩子') not in HOOKS: rep.fail('S2-09', 0, f"镜{tag} 视觉钩子不在枚举内：{s.get('视觉钩子')}")
        it = s.get('强度')
        if not isinstance(it, int) or not 1 <= it <= 5: rep.fail('S2-09', 0, f'镜{tag} 强度须 1–5 整数')
        anchor = s.get('尺度锚点')
        if not isinstance(anchor, str) or not anchor.strip(): rep.fail('S2-09', 0, f'镜{tag} 缺 `尺度锚点`（没有写「无」）')
        elif anchor.strip() not in ('无', 'none', 'N/A') and not SCALE_REF_RE.search(anchor):
            rep.fail('S2-32', 0, f'镜{tag} 尺度锚点没有可读对照物：{anchor[:42]}——不能只写占画面几分之几；补 city／tower／roof／street／person／flag 至少一件（camera §6.2）')
        title = str(s.get('标题', ''))
        if '-' not in title: rep.warn('S2-09', 0, f'镜{tag} 标题应为「场景全名-中文短语」')
        for c in s.get('出现角色') or []:
            if c not in names_cast: rep.fail('S2-10', 0, f'镜{tag} 出现角色「{c}」不在角色档案')
        for p in s.get('出现道具') or []:
            if p not in names_prop: rep.fail('S2-10', 0, f'镜{tag} 出现道具「{p}」不在道具档案')
        sc = s.get('出现场景')
        if sc not in names_scene: rep.fail('S2-10', 0, f'镜{tag} 出现场景「{sc}」不在场景档案')
        _exp_t = scene_tod.get(str(sc))
        if _exp_t:
            _got_t = time_of_day(str(s.get('画面质感', '')))
            if _got_t != _exp_t:
                rep.fail('S2-31', 0, f'镜{tag} 时段未写／漂移：场景「{sc}」是 {_exp_t}，`画面质感` 识别为 {_got_t or "无"}——每镜画面质感写清本时段')
        if kind in ('文戏', '武戏'):
            _env = ' '.join(str(s.get(k, '')) for k in ('情节', '画面质感', '标题', '在场位置', '镜头设计'))
            _ev = re.search(r'(cloud|clouds|cloud deck|sky|fissure|giant hand|垂天之手|giant palm|巨手|天空|天裂)', _env, re.I)
            _chg = re.search(r'\b(open|opens|opened|opening|close|closes|closed|knit|knits|knots|heal|heals|healed|split|splits|tear|tears|peel|peels|turn over|crumbles|collapse|collapses|breaks|break|light up|lights up|go dark|goes dark)\b|开|合|裂|愈合|崩|掀|推', _env, re.I)
            _ref = re.search(r'reflect|reflection|reflected|iris|pupil|\beyes?\b', _env, re.I)
            _combat = ATK_RE.search(_env) or DEF_RE.search(_env) or CHASE_RE.search(_env)
            if _ev and _chg and not _ref and not _combat:
                rep.warn('S2-28', 0, f'镜{tag} 是{kind}但只有环境／天象／巨物变化、没有对抗交换——按 R3 类型应写场面（场景是发生地，不是场面背景）')
        pos = str(s.get('在场位置', '')); q = str(s.get('镜头设计', '')); n = unit(gl, q); lo, hi = (5, 13) if gl == '英文版' else (8, 20); tex = str(s.get('画面质感', '')); n = unit(gl, tex); lo, hi = (10, 65) if gl == '英文版' else (15, 100)
        mv = str(s.get('运镜方式', ''))
        if CJK.search(mv): pass
        else:
            n = words(mv); head = mv.strip()
    return rep

def check_stage3(path, rep, strict=False, partial=False):
    try:
        raw = read(path); obj = json.loads(strip_jsonc(raw))
    except Exception as e:
        rep.fail('S3-01', 0, f'JSON 解析失败：{e}'); return rep
    for k in ['作品名', '生成语言', '分镜序列']:
        if k not in obj:
            if partial and k in ('作品名', '生成语言'): rep.warn('S3-01', 0, f'分片缺 {k}（装配时以 骨架.json 为准）')
            else: rep.fail('S3-01', 0, f'缺字段：{k}')
    shots = obj.get('分镜序列') or []; gl = obj.get('生成语言', '中文版')
    _s2map = {}; _action_map = {}
    _sp2 = os.path.join(os.path.dirname(os.path.abspath(path)), '阶段二事件档案.json')
    if os.path.exists(_sp2):
        try:
            _a2 = json.loads(re.sub(r'^\s*//.*$', '', read(_sp2), flags=re.M))
            _s2map = {int(x.get('编号', 0)): (x.get('出现角色') or []) for x in (_a2.get('分镜情节') or [])}
            _action_map = {int(x.get('编号', 0)): str(x.get('动作', '')) for x in (_a2.get('分镜情节') or [])}
        except Exception:
            _s2map = {}
    if not shots:
        rep.fail('S3-01', 0, '分镜序列为空'); return rep
    marks = re.findall('//\\*\\*第(\\d+)集，共 (\\d+) 分镜，本集约 (\\d+) 秒\\*\\*//', raw)
    VFX_RE = re.compile(r'crack|buckle|snap|shatter|splash|crush|collapse|smash|tear|burst|explode|sink|scatter|topple|plunge|surge|flood|debris|shard|heave|grind|scrape|裂|崩|塌|碎|炸|掀|翻|砸|折断|摧毁|淹没|激起|塌陷|迸', re.I)
    for s in shots:
        _all = ' '.join(str(x) for x in (s.get('时间段') or []))
        _action = _action_map.get(int(s.get('编号', 0)), '')
        for _name in re.findall(r'【(?:Skill|Ultimate|技能|大招)[·:：]?([^】]+)】', _action):
            if _name.strip() and _name.strip() not in _all:
                rep.fail('S3-43', 0, f"镜{s.get('编号')} 阶段二动作有技能／大招「{_name.strip()}」，阶段三正文没有——把名称和机制写进正文，ComfyUI 只读时间段")
        if str(s.get('类型', '')).startswith('武戏'):
            _contacts = len(CONTACT_RE.findall(_all))
            if _contacts < 4:
                rep.fail('S3-44', 0, f"镜{s.get('编号')} 武戏正文只有 {_contacts} 次身体接触——至少 4 次命中／格挡／抓摔／撞飞；镜头／光效／站起蹲下／张嘴吼叫不算")
        if gl == '英文版':
            if len(re.findall(r'[A-Za-z]+', _all)) > 500: rep.fail('S3-45', 0, f"镜{s.get('编号')} 正文超过 500 英文词——H3 detailed_description 350–500 词，删形容词、保动作与接触")
        elif len(re.findall(r'[\u4e00-\u9fff]', _all)) > 800:
            rep.fail('S3-45', 0, f"镜{s.get('编号')} 正文超过 800 汉字——H3 detailed_description 控制在 550–800 字，删形容词、保动作与接触")
        if str(s.get('类型', '')).startswith('场面') and not VFX_RE.search(_all):
            rep.fail('S3-29', 0, f"镜{s.get('编号')} 是{s.get('类型')}却没有破坏／形变——加一次接触后的结构变化（裂／崩／碎／淹没）")
        _chars = s.get('出现角色') or _s2map.get(s.get('编号'), [])
        if str(s.get('类型', '')).startswith('武戏') and (len(_chars) >= 2 or not _s2map):
            for _si, _seg in enumerate(s.get('时间段') or [], 1):
                _atk = len(ATK_RE.findall(str(_seg))); _def = len(DEF_RE.findall(str(_seg))); _res = len(HIT_RE.findall(str(_seg)))
                _chase = len(CHASE_RE.findall(str(_seg)))
                _precise = re.search(r'\b(assassin|silent|stab|pierce|throat|heart|neck|temple|spine|hidden|sleeve|ambush|assassination)\b|刺杀|偷袭|暗器|袖|喉|心|颈|太阳穴', str(_seg), re.I)
                _ok = (_chase >= 1 and _atk + _def + _chase >= 3) or (_atk >= 2 and _res >= 1) or (_atk >= 1 and _def >= 2 and _res >= 1) or (_atk >= 1 and _res >= 1 and _precise)
                if not _ok:
                    rep.fail('S3-31', 0, f"镜{s.get('编号')} 段{_si} 武戏动作链不成立：攻{_atk}／守{_def}／结果{_res}／追逐{_chase}——按类型补成交手、碾压、清场、追逐或对轰链（见 fight.md §12）")
                if _res and ATK_RE.search(str(_seg)) and not DIRECTION_RE.search(str(_seg)):
                    rep.warn('S3-31', 0, f"镜{s.get('编号')} 段{_si} 受击没有方向／反冲——正面击→后仰后退、背面→前扑、侧击→侧移；补位移、支撑或挡住")
        _fx = len(FX_RE.findall(_all))
        if str(s.get('类型', '')).startswith('场面'):
            if _fx == 0:
                rep.fail('S3-34', 0, f"镜{s.get('编号')} 场面没有特效——按 vfx.md 写触发→形态→运动→环境响应")
            elif _fx == 1:
                rep.warn('S3-34', 0, f"镜{s.get('编号')} 场面只有 1 处特效词——按 vfx.md 补成链（形态＋环境响应）")
            _rev = []
            for _i, _x in enumerate(s.get('时间段') or [], 1):
                for _rx in (SKY_REVEAL_RE, GIANT_REVEAL_RE):
                    if any('camera' not in _m.group(0).lower() for _m in _rx.finditer(str(_x))):
                        _rev.append(_i); break
            if len(_rev) >= 2:
                rep.fail('S3-35', 0, f"镜{s.get('编号')} 第{'/'.join(str(x) for x in _rev)}段重复「云层裂开／巨物探出」——同一揭示只写一次，后续写后果")
        elif str(s.get('类型', '')).startswith('武戏'):
            for _si, _seg in enumerate(s.get('时间段') or [], 1):
                if not FX_RE.search(str(_seg)) and not VFX_RE.search(str(_seg)):
                    rep.warn('S3-34', 0, f"镜{s.get('编号')} 段{_si} 武戏没有特效／冲击特效——每段至少一个接触特效（刀光／火花／碎屑／尘雪／冲击环）")
        if str(s.get('类型', '')).startswith('文戏'):
            _all32 = ' '.join(str(x) for x in (s.get('时间段') or []))
            if '<d>' in _all32:
                _body = len(BODY_RE.findall(_all32)); _react = len(REACT_RE.findall(_all32))
                if _body < 2 or _react < 1:
                    rep.warn('S3-32', 0, f"镜{s.get('编号')} 文戏有台词但动作／反应偏少：动作{_body}／反应{_react}（至少 2／1）——按 stage3-drama.md 补动作链与回响")
        _sec = shot_len(str(s.get('类型')))[1]
        if _sec is not None and not (4 <= _sec <= 15):
            rep.fail('S3-28', 0, f"镜{s.get('编号')} 时长 {_sec} 秒不在 4–15 秒——超过 15 秒必须拆镜")
        if _sec and s.get('时间段'):
            _n = len(s.get('时间段')); _lo, _hi = seg_bands(_sec)
            if _n != 1 and not (_lo <= _n <= _hi):
                rep.fail('S3-28', 0, f"镜{s.get('编号')} {_n} 段与 {_sec} 秒不匹配（连续镜可 1 段；切镜模式官方 {_lo}–{_hi} 段）")
    if marks and (not partial):
        idx0 = 0
        for e, n, sec in marks:
            n = int(n); sc = shots[idx0:idx0 + n]
            got = sum((shot_len(s.get('类型'))[1] or 0 for s in sc))
            if got != int(sec):
                rep.fail('S3-28', 0, f'第{e}集镜长合计 {got} 秒 ≠ 集界 {sec} 秒')
            if not (90 <= int(sec) <= 180):
                rep.fail('S3-28', 0, f'第{e}集 {sec} 秒不在 90–180 秒')
            idx0 += n
    nums = [s.get('编号') for s in shots]
    if partial:
        if not nums: rep.fail('S3-03', 0, '分片为空')
        elif nums != list(range(nums[0], nums[0] + len(nums))): rep.fail('S3-03', 0, '分片内编号须连续')
    elif nums != list(range(1, len(nums) + 1)): rep.fail('S3-03', 0, '编号须全剧连续')
    d_script = None; interj = set(); base = os.path.dirname(os.path.abspath(path)); sp = os.path.join(base, '剧本.md')
    if os.path.exists(sp):
        d_script = script_dialogue(sp); interj = script_interjections(sp)
    d_out = dialogue_in_json(obj)
    if d_script is not None:
        if partial:
            pos = 0
            for b in d_out:
                while pos < len(d_script) and d_script[pos] != b: pos += 1
                if pos >= len(d_script):
                    rep.fail('S3-04', 0, f'分片台词「{b}」在剧本里找不到（或次序颠倒）'); break
                pos += 1
        elif d_script != d_out:
            for i, (a, b) in enumerate(zip(d_script, d_out)):
                if a != b:
                    rep.fail('S3-04', 0, f'第 {i + 1} 句台词与剧本不同：剧本「{a}」／正文「{b}」'); break
            else: rep.fail('S3-04', 0, f'台词句数不符：剧本 {len(d_script)} 句，正文 {len(d_out)} 句（不增删）')
    else: rep.warn('S3-04', 0, '同目录没找到 剧本.md，跳过逐字核对')
    for idx, s in enumerate(shots):
        tag = s.get('编号', idx + 1); kind, L = shot_len(s.get('类型'))
        if not kind: continue
        segs = s.get('时间段') or []; lo, hi = seg_range(kind, L)
        for j, para in enumerate(segs, 1):
            p = str(para); opens, closes = (p.count('<d>'), p.count('</d>'))
            if opens != closes: rep.fail('S3-06', 0, f'镜{tag} 第{j}段 <d> 不成对')
            if opens > 1: rep.fail('S3-06', 0, f'镜{tag} 第{j}段有 {opens} 个 <d>，一段只放一句')
            if opens == 1:
                if not re.search('<d>\\[[^\\]]*\\]', p): rep.fail('S3-06', 0, f'镜{tag} 第{j}段 <d> 缺 [语言] 标签')
            for m in re.finditer('<d>(?!\\[)', p): rep.fail('S3-06', 0, f'镜{tag} 第{j}段有 <d> 未跟 [语言] 标签')
            for m in re.finditer('<d>(?:\\[[^\\]]*\\])?(.*?)</d>', p, re.S):
                if m.group(1).strip() in interj:
                    if not motions_en(p) and first_motion_zh(p) is None: rep.fail('S3-23', 0, f'镜{tag} 第{j}段是叹词段却没有动作')
            plain = re.sub('<d>.*?</d>', ' ', p, flags=re.S); mv = VANISH_RE.search(plain)
            if mv: rep.fail('S3-24', 0, f'镜{tag} 第{j}段出现「{mv.group(0)}」——画面不能诡异消失，写清去哪了（落点／出画方向／被什么挡住）')
            vg = VAGUE_RE.search(plain); body = p.strip()
            motion = 0
            for m in re.finditer('[Tt]he camera\\s+', p):
                tail = p[m.end():m.end() + 48].lower()
                if tail.startswith(('cuts to', 'dynamically follows')): continue
                if any((tail.startswith(v) for v in CAM_TAILS)): motion += 1
            low = p.lower()
        body_all = ''.join((str(x) for x in segs)); heavy = body_all.count('<d>') >= 2; (lo_c, hi_c), (lo_e, hi_e) = density_range(L, heavy); n = cjk(body_all) if gl != '英文版' else words(body_all)
        lo_v, hi_v = (lo_c, hi_c) if gl != '英文版' else (lo_e, hi_e)
        if n < lo_v * 0.6: rep.fail('S3-11', 0, f'镜{tag} 密度 {n}，不到该镜长下限 {lo_v:.0f} 的六成——写太稀，模型会自己补门、补人、补动作，逻辑就崩了')
        elif n < lo_v * 0.9: rep.warn('S3-11', 0, f'镜{tag} 密度 {n}，低于该镜长下限 {lo_v:.0f}')
        elif n > hi_v * 1.2: rep.warn('S3-11', 0, f'镜{tag} 密度 {n}，高于上限 {hi_v:.0f}')
        amb, bgm = (str(s.get('环境音', '')).strip(), str(s.get('BGM', '')).strip())
        if not amb or amb in ('无', 'N/A'): rep.fail('S3-12', 0, f'镜{tag} 缺环境音')
        else:
            ns = len([x for x in re.split('[.!?]\\s+|[。！？]', amb) if x.strip()])
            if ns < 1 or ns > 4: rep.warn('S3-12', 0, f'镜{tag} 环境音 {ns} 句，应 1–4 句')
        if not bgm: rep.fail('S3-12', 0, f'镜{tag} 缺 BGM（无配乐写 N/A）')
        elif bgm != 'N/A':
            ns = len([x for x in re.split('[.!?]\\s+|[。！？]', bgm) if x.strip()])
            if ns < 1 or ns > 3: rep.warn('S3-12', 0, f'镜{tag} BGM {ns} 句，应 1–3 句')
    cast_map = {}; scene_map = {}; scene_tod = {}; hook_map = {}; arch = os.path.join(os.path.dirname(os.path.abspath(path)), '阶段二事件档案.json')
    if os.path.exists(arch):
        try:
            a2 = json.loads(strip_jsonc(read(arch)))
            for sh in a2.get('分镜情节', []): cast_map[sh.get('编号')] = sh.get('出现角色') or []
            scene_map = {sh.get('编号'): sh.get('出现场景') for sh in a2.get('分镜情节', [])}
            hook_map = {sh.get('编号'): str(sh.get('视觉钩子', '')) for sh in a2.get('分镜情节', [])}
            for _sc in a2.get('场景档案', []):
                _mt = re.search(r'(?:光线锚|light anchor)[：:]\s*([^;；]+)', _sc, re.I)
                if _mt:
                    _tt = time_of_day(_mt.group(1))
                    if _tt: scene_tod[_sc.split('，')[0].split('：')[0].strip()] = _tt
            type_map = {sh.get('编号'): str(sh.get('类型')) for sh in a2.get('分镜情节', [])}
            for s in shots:
                old = type_map.get(s.get('编号'))
                if old and old != str(s.get('类型')):
                    rep.fail('S3-28', 0, f"镜{s.get('编号')} 类型「{s.get('类型')}」与阶段二「{old}」不一致")
        except Exception:
            pass
    for s in shots:
        _sc = scene_map.get(s.get('编号')); _exp_t = scene_tod.get(_sc)
        if not _exp_t: continue
        _got_t = time_of_day(' '.join(str(x) for x in (s.get('时间段') or [])))
        if _got_t != _exp_t:
            rep.fail('S3-41', 0, f"镜{s.get('编号')} 时段未写／漂移：场景「{_sc}」是 {_exp_t}，正文识别为 {_got_t or '无'}——每镜正文必须写清时段，不能只靠风格头")
    for s in shots:
        if hook_map.get(s.get('编号')) not in ('巨构揭示', '奇观', '爆发', '压迫'): continue
        _first = str((s.get('时间段') or [''])[0])
        if not HUMAN_SCALE_RE.search(_first):
            rep.fail('S3-42', 0, f"镜{s.get('编号')} {hook_map.get(s.get('编号'))}镜首段缺可读尺度对照物（city／tower／roof／street／person／flag）——不能只写占满画面；按 camera §6.2 先给尺")
    if not cast_map and (not any((s.get('出现角色') for s in shots))): rep.warn('S3-15', 0, '没找到阶段二档案，跨镜状态机检查跳过（人／门／水那条）')

    def named(txt, cast):
        return {c for c in cast if c in txt}
    info = []; door_open, door_scene = (False, None)
    for s in shots:
        segs = [str(x) for x in s.get('时间段') or []]; cast = s.get('出现角色') or cast_map.get(s.get('编号'), [])
        if not segs:
            info.append((s, segs, cast, set(), set())); continue
        first, last = (named(segs[0], cast), named(segs[-1], cast)); empty_last = bool(segs) and bool(EMPTY_MARK.search(segs[-1]))
        if cast:
            if not first: rep.fail('S3-15', 0, f"镜{s.get('编号')} 段1 没点名在画的人（用全名，别用「他／两人」）")
            if not last and (not empty_last): rep.fail('S3-15', 0, f"镜{s.get('编号')} 末段 没点名在画的人")
        if cast and segs:
            p1 = segs[0]; en, zh = (motions_en(p1), first_motion_zh(p1)); short_pin = len(re.findall('[A-Za-z]+', p1)) + len(re.findall('[\\u4e00-\\u9fff]', p1)) <= 25
            if not en and zh is None and (not short_pin): rep.fail('S3-20', 0, f"镜{s.get('编号')} 段1 没有动作动词——给这一拍一个可见动作")
        if segs and (not empty_last) and (not motions_en(segs[-1])) and (first_motion_zh(segs[-1]) is None) and not CLOSE_RE.search(segs[-1]): rep.fail('S3-21', 0, f'镜{s.get("编号")} 末段没有收势（动作／定格／淡出／空镜）')
        scene_key = str(s.get('标题', '')).split('-')[0]
        if scene_key != door_scene: door_open, door_scene = (False, scene_key)
        opened = door_open
        for j, p in enumerate(segs, 1):
            plain = re.sub('<d>.*?</d>', ' ', p, flags=re.S)
            for sent in re.split('[.;!?。；！？]', plain):
                if not re.search('(门|gate|door|窗|window)', sent, re.I): continue
                if re.search('((推开|拉开|撞开|打开|踹开)|opens|swings open|pushes open|pulls open|throws open)', sent, re.I): opened = True
                elif opened and (cm := re.search('(shuts|closes|slams shut|swings shut|关上|合上|掩上|锁上)', sent, re.I)):
                    pre = sent[:cm.start()]; clause = re.split('[，,。；]', pre)[-1]; has_op = bool(re.search('(把|将)[^，。；]{0,6}(关上|合上|掩上|锁上)', sent)) or any((c in clause for c in cast))
                    if not has_op: rep.fail('S3-26', 0, f"镜{s.get('编号')} 第{j}段把先前打开的门关上了，却没写谁关的")
                    opened = False
        door_open = opened
        if segs: total = sum((len(motions_en(x)) for x in segs)) + sum((motions_zh(x) for x in segs))
        for j, p in enumerate(segs, 1):
            if FORCE_RE.search(p) and MOTION_RE.search(p) and cast:
                if not named(p, cast): rep.fail('S3-16', 0, f"镜{s.get('编号')} 第{j}段写了门／水的动作却没点名操手")
            if gl == '英文版':
                _p = re.sub('<d>.*?</d>', ' ', p, flags=re.S)
                for _n in cast: _p = _p.replace(_n, ' ')
                if cjk(_p): rep.fail('S3-27', 0, f"镜{s.get('编号')} 第{j}段英文版正文里有中文（名称与台词除外）")
            for m in BARE_PART.finditer(p): rep.fail('S3-19', 0, f"镜{s.get('编号')} 第{j}段出现无主肢体「{m.group(0).strip()}」——写「X 的靴子／X 的手」，别让肢体自己动")
            _pred = re.search(r'\b(will|going to|is going to|are going to|soon|next shot|in the next shot|before long)\b|\babout to\s+(?:open|close|heal|fall|break|crash|collapse|end|stop|arrive|die|cut|change|turn|clear|fade)\b', re.sub('<d>.*?</d>', ' ', p, flags=re.S), re.I)
            if _pred: rep.warn('S3-36', 0, f"镜{s.get('编号')} 第{j}段写了未发生的事（{_pred.group(0)}）——只写这一拍已发生／正在发生的；预判只写身体起势")
            _cnt_txt = re.sub('<d>.*?</d>', '', p, flags=re.S)
            _cnt_n = len([x for x in re.split('[.!?。！？]', _cnt_txt) if x.strip()])
            _continuous = len(segs) == 1 and bool(re.search(r'\bAt\s+\d{1,2}:\d{2}', p))
            if _cnt_n > 3 and not _continuous: rep.warn('S3-33', 0, f"镜{s.get('编号')} 第{j}段 {_cnt_n} 句（官方：每段 1–3 句）")
        seen = set(first)
        for j, p in enumerate(segs[1:], 2):
            here = named(p, cast)
            for nm in here - seen:
                if not has_entry(p, nm): rep.fail('S3-17', 0, f"镜{s.get('编号')} 第{j}段 {nm} 首次点名却没有入画动作")
            seen |= here
        info.append((s, segs, cast, first, last))

    def scene_key(t):
        return str(t).split('-')[0]
    for (a, sa, ca, fa, la), (b, sb, cb, fb, lb) in zip(info, info[1:]):
        if not sa or not sb or scene_key(a.get('标题')) != scene_key(b.get('标题')): continue
        ALLN = set().union(*[set(v) for v in cast_map.values()]) if cast_map else set()
        for v in (ca, cb): ALLN |= set(v)
        prev_text = '\n'.join(sa); cur_text = '\n'.join(sb)

        for c in sorted(named(prev_text, ALLN)):
            pos = prev_text.rfind(c)
            exited = bool(EXIT_RE.search(prev_text[max(0, pos - 40):pos + 120]))
            if c not in cur_text:
                if not exited:
                    rep.fail('S3-18', 0, f"镜{a.get('编号')}→{b.get('编号')} 「{c}」上一镜还在画，本镜没提、也没写出画——人凭空消失")
                continue
            sent = next((x for x in re.split(r'[.;!?。；！？]', cur_text) if c in x), '')

            if not (motions_en(sent) or motions_zh(sent) or ACTION_RE.search(sent) or CONT_RE.search(sent)):
                rep.warn('S3-18', 0, f"镜{a.get('编号')}→{b.get('编号')} 「{c}」本镜只有位置、没写他在做什么——补延续上一拍的动作或正要做的动作")
        if la:
            missing = {c for c in la if c in cb} - fb
            if missing and all((not has_entry(sb[0], nm) for nm in missing)): rep.fail('S3-18', 0, f"镜{a.get('编号')}→{b.get('编号')} 交接断裂：上一镜末段在画 {sorted(missing)}，本镜段1 既没点名也没入画")
        elif cb:
            named_b = named(sb[0], cb)
            if named_b and (not any((has_entry(sb[0], nm) for nm in named_b))): rep.fail('S3-18', 0, f"镜{a.get('编号')}→{b.get('编号')} 上一镜末段无人，本镜段1 直接站了人")
    _ENV_OPEN_RE = re.compile(r'(fissure|seam|cloud deck|clouds?|sky|veil|curtain|deck)\b[^.]{0,70}\b(tears? open|splits? open|parts?|opens?|opened|opening|peels? (?:back|apart|away)|rolls? (?:back|apart)|widens?)|(tears? open|splits? open|opens?|opened|opening|peels? (?:back|apart|away)|rolls? (?:back|apart)|widens?)\b[^.]{0,50}\b(fissure|cloud deck|clouds?|sky|seam)', re.I)
    _ENV_CLOSE_RE = re.compile(r'(fissure|seam|cloud deck|clouds?|sky|veil|curtain|deck)\b[^.]{0,60}\b(closes|closed|closing|shuts|knits|seals|heals|narrows|falls? back|sinks? back)|(closes|closed|closing|shuts|knits|seals|heals|narrows|falls? back|sinks? back)\b[^.]{0,60}\b(fissure|seam|cloud deck|clouds?|sky|veil|curtain|deck)', re.I)
    for s in shots:
        _segs = [str(x) for x in (s.get('时间段') or [])]
        _op = [i for i, p in enumerate(_segs, 1) if _ENV_OPEN_RE.search(p)]
        _cl = [i for i, p in enumerate(_segs, 1) if _ENV_CLOSE_RE.search(p)]
        if any(o < c for o in _op for c in _cl):
            rep.fail('S3-37', 0, f"镜{s.get('编号')} 第{'/'.join(map(str, _op))}段打开云层／天裂，第{'/'.join(map(str, _cl))}段又收窄／合上——同一镜内状态反转；余波只写残余，不把状态改回去")
    for a_sh, b_sh in zip(shots, shots[1:]):
        if str(a_sh.get('标题', '')).split('-')[0] != str(b_sh.get('标题', '')).split('-')[0]: continue
        _last = (a_sh.get('时间段') or [''])[-1]; _first = (b_sh.get('时间段') or [''])[0]
        if _ENV_CLOSE_RE.search(_last) and _ENV_OPEN_RE.search(_first):
            rep.warn('S3-38', 0, f"镜{a_sh.get('编号')} 末段把云层／天裂收窄或合上，镜{b_sh.get('编号')} 又打开／穿云——状态不接（R30）")
    for s in shots:
        if not str(s.get('类型', '')).startswith('武戏'): continue
        _segs = [str(x) for x in (s.get('时间段') or [])]
        if not _segs: continue
        _last = _segs[-1]
        if re.search(r'camera holds a static shot|static shot|freeze frame|frozen moment|stands? still|remains? (?:still|motionless)|站定|定格', _last, re.I):
            rep.fail('S3-39', 0, f"镜{s.get('编号')} 武戏末段静态收尾（static／freeze／站定／定格）——按 fight.md 写动作余势、位移或对手再起")
        _first = _segs[0]
        _first_sent = re.split(r'[.!?。！？]', _first, 1)[0]
        _static = re.search(r'\b(stands?|standing|kneels?|kneeling|rises?|squats?|crouches?|faces?|facing|poses?|posture)\b|站|蹲|跪|起身|站姿', _first_sent, re.I)
        _phys = re.search(r'\b(kicks?|strikes?|hits?|slams?|blocks?|grabs?|catches?|throws?|tackles?|drives?|punches?|slashes?|lunges?|charges?|dodges?|twists?|whips?|bites?|crashes?|smash(?:es|ed|ing)?|bursts?|pulls?|shoves?|stomps?|swings?|clashes?|collides?|impacts?|knocks?|hurls?|flings?|scrapes?|rips?|tears?)\b|踢|打|撞|抓|甩|刺|砍|劈|扑|闪|击|挥|扫', _first_sent, re.I)
        _neg = re.search(r'never the standing pose|standing pose of the reference|参考图.{0,10}站姿', _first, re.I)
        if _neg:
            rep.fail('S3-40', 0, f"镜{s.get('编号')} 武戏首段写了负向站姿句（never the standing pose／参考图站姿）——H3 对否定不可靠；删掉，第一句直接写动作中段")
        elif _static and not _phys:
            rep.fail('S3-40', 0, f"镜{s.get('编号')} 武戏首句以站／蹲／起身／摆姿开场，没有攻击、接触或位移——第一句必须从动作中段开始")
    return rep

def check_spine(path, rep, strict=False):
    try: obj = json.loads(strip_jsonc(read(path)))
    except Exception as e:
        rep.fail('SP-01', 0, f'JSON 解析失败：{e}'); return rep
    for k in ['作品名', '生成语言', '骨架']:
        if k not in obj: rep.fail('SP-01', 0, f'缺字段：{k}')
    rows = obj.get('骨架') or []; nums = [r.get('编号') for r in rows]
    for r in rows:
        tag = r.get('编号'); kind, L = shot_len(r.get('类型'))
        if not kind: continue
        lo, hi = seg_range(kind, L)
        for f in ('首态', '末态'):
            if not str(r.get(f, '')).strip(): rep.fail('SP-04', 0, f'骨架镜{tag} 缺 {f}')
        if not isinstance(r.get('台词'), list): rep.fail('SP-04', 0, f'骨架镜{tag} 台词须为数组（没有写 []）')
        if r.get('承接') not in ('承接', '断点'): rep.fail('SP-04', 0, f'骨架镜{tag} 承接须写 承接／断点')
        if r.get('视觉钩子') not in HOOKS: rep.fail('SP-04', 0, f'骨架镜{tag} 视觉钩子不在枚举')
        if not (isinstance(r.get('强度'), int) and 1 <= r['强度'] <= 5): rep.fail('SP-04', 0, f'骨架镜{tag} 强度须 1–5')
        ev = r.get('物证')
        if not isinstance(ev, list) or len(ev) < 2: rep.fail('SP-04', 0, f'骨架镜{tag} 物证至少两项（两个恒定标识＋光）')
        if not str(r.get('尺度锚点', '')).strip(): rep.fail('SP-04', 0, f'骨架镜{tag} 缺 尺度锚点（没有写「无」）')
    return rep

def _yaml_blocks(text):
    """Lightweight YAML shape check: top-level key blocks and their indented bodies."""
    blocks = []; errs = []; lines = text.splitlines(); i = 0
    while i < len(lines):
        line = lines[i]
        if not line.strip() or line.lstrip().startswith('#'):
            i += 1; continue
        if line[0].isspace():
            errs.append((i + 1, '顶层行不应缩进')); i += 1; continue
        m = re.match(r'^([A-Za-z][\w-]*):(.*)$', line)
        if not m:
            errs.append((i + 1, '顶层行不是 key: value')); i += 1; continue
        key, val = m.group(1), m.group(2).strip(); i += 1; body = []
        while i < len(lines):
            nxt = lines[i]
            if not nxt.strip() or nxt[0].isspace():
                body.append((i + 1, nxt)); i += 1; continue
            break
        blocks.append((key, val, body))
    return blocks, errs


def check_docs(path, rep, strict=False):
    """文档自洽：控制字符、§ 引用、规则号、README 树、四节齐、R 区间、枚举同源。"""
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    texts = {os.path.normpath(p): read(p) for p in glob.glob(os.path.join(root, "**", "*.md"), recursive=True)}
    heads = set()
    for t in texts.values():
        heads |= set(re.findall(r"^#{2,4}[ \t]+(\d+(?:\.\d+)?)", t, re.M))
    for p, t in texts.items():
        rel = os.path.relpath(p, root)
        if any(ord(c) < 32 and c not in "\n\t" for c in t):
            rep.fail("DOC-01", 0, f"{rel} 有控制字符／野 CR")
        for m in re.finditer(r"§\s*(\d+(?:\.\d+)?)", t):
            g = m.group(1)
            if not (g in heads or any(h.startswith(g + ".") for h in heads)):
                rep.fail("DOC-02", 0, f"{rel} 引用 §{g} 解析不到")
    rm = texts.get(os.path.normpath(os.path.join(root, "README.md")), "")
    code = read(os.path.join(root, "tools", "h3check.py"))
    defined = set(re.findall(r"(S[123]-\d+|SP-\d+|DOC-\d+)", code))
    for p, t in texts.items():
        for rid in set(re.findall(r"\b(S[123]-\d+|SP-\d+)\b", t)):
            if rid not in defined:
                rep.fail("DOC-05", 0, f"{os.path.relpath(p, root)} 引用了代码里不存在的规则号 {rid}")
    stage2 = texts.get(os.path.normpath(os.path.join(root, "stages", "2-archive.md")), "")
    m = re.search(r"`视觉钩子` 取 ([^。\n]+)", stage2)
    if m and set(m.group(1).split("／")) != set(HOOKS):
        rep.fail("DOC-03", 0, "视觉钩子枚举与代码不一致")
    tree_m = re.search(r"```text\n(.*?)```", rm, re.S)
    tree = tree_m.group(1) if tree_m else rm
    dirs = [root] + [os.path.join(root, d) for d in ("stages", "references", "tools", "agents", "history")]
    for name in set(re.findall(r"([\w\-]+\.(?:md|py|yaml))", tree)):
        if not any(os.path.exists(os.path.join(d, name)) for d in dirs):
            rep.fail("DOC-04", 0, f"README 结构树提到但不存在的文件：{name}")
    counts = {}
    for st in ("stages/1-script.md", "stages/2-archive.md", "stages/3-prompts.md"):
        t = texts.get(os.path.normpath(os.path.join(root, st)), "")
        nums = [int(n) for n in re.findall(r"^R(\d+) ", t, re.M)]
        counts[st] = len(nums)
        for head in ("### 读什么", "### 规则", "### 输出格式", "### 验收"):
            if head not in t:
                rep.fail("DOC-06", 0, f"{st} 缺「{head}」节")
        if nums != list(range(1, len(nums) + 1)):
            rep.fail("DOC-07", 0, f"{st} 规则编号不连续：{nums[:8]}")
        for mm in re.finditer(r"R1–R(\d+)", t):
            if int(mm.group(1)) != len(nums):
                rep.fail("DOC-07", 0, f"{st} 实际 {len(nums)} 条，区间写 R1–R{mm.group(1)}")
    for st, pre in (("stages/1-script.md", "S1"), ("stages/2-archive.md", "S2"), ("stages/3-prompts.md", "S3")):
        t = texts.get(os.path.normpath(os.path.join(root, st)), "")
        line = next((l for l in t.splitlines() if "机判" in l), "")
        listed = set(re.findall(r"(S[123]-\d+)", line))
        actual = {i for i in defined if i.startswith(pre)}
        if listed != actual:
            rep.fail("DOC-08", 0, f"{st} 机判清单与代码不一致：漏 {sorted(actual - listed)} 多 {sorted(listed - actual)}")
    for mm in re.finditer(r"(\d-[a-z]+)\.md\s+阶段.*?R1–R(\d+)", rm):
        st = "stages/" + mm.group(1) + ".md"
        if st in counts and int(mm.group(2)) != counts[st]:
            rep.fail("DOC-07", 0, f"README 写 {mm.group(1)} R1–R{mm.group(2)}，实际 {counts[st]} 条")
    skill = texts.get(os.path.normpath(os.path.join(root, "SKILL.md")), "")
    fm_m = re.match(r'^---\n(.*?)\n---(?:\n|$)', skill, re.S)
    if not fm_m:
        rep.fail('DOC-09', 0, 'SKILL.md 缺 YAML frontmatter（--- ... ---）')
    else:
        blocks, errs = _yaml_blocks(fm_m.group(1))
        for no, msg in errs:
            rep.fail('DOC-09', 0, f'SKILL.md frontmatter 第 {no} 行：{msg}')
        by = {k: (v, b) for k, v, b in blocks}
        for k in ('name', 'description'):
            if k not in by: rep.fail('DOC-09', 0, f'SKILL.md frontmatter 缺 {k}')
        if 'name' in by:
            nv, nb = by['name']
            if not nv or not re.match(r'^[a-z0-9][a-z0-9-]*$', nv): rep.fail('DOC-09', 0, "SKILL.md name 须为小写字母/数字/连字符")
            if nb: rep.fail('DOC-09', 0, "SKILL.md name 后不应有缩进块")
        if 'description' in by:
            dv, db = by['description']
            if dv in ('|', '>', '|+', '|-', '>+', '>-'): 
                if not any(x[1].strip() for x in db): rep.fail('DOC-09', 0, "SKILL.md description 为空")
            elif not dv: rep.fail('DOC-09', 0, "SKILL.md description 为空")
        for k, v, body in blocks:
            if k not in ('name', 'description', 'metadata'):
                rep.fail('DOC-09', 0, f"SKILL.md frontmatter 顶层多出 {k}（应在 metadata 下缩进）")
            if k == 'metadata':
                if v: rep.fail('DOC-09', 0, "SKILL.md metadata 应为空映射")
                if not body: rep.fail('DOC-09', 0, "SKILL.md metadata 缺子项")
                for no, line in body:
                    if not line.strip() or line.lstrip().startswith('#'): continue
                    if len(line) - len(line.lstrip()) < 2 or not re.match(r'^[ \t]{2,}[A-Za-z][\w-]*:', line):
                        rep.fail('DOC-09', 0, f"SKILL.md metadata 第 {no} 行缩进/键格式错误")
            elif body and v not in ('|', '>', '|+', '|-', '>+', '>-') and not v.startswith(('[', '{')):
                rep.fail('DOC-09', 0, f"SKILL.md {k} 是标量却带缩进块")
    _agent_yaml = os.path.join(root, "agents", "openai.yaml")
    if os.path.exists(_agent_yaml):
        blocks, errs = _yaml_blocks(read(_agent_yaml))
        if errs:
            rep.fail('DOC-10', 0, f"agents/openai.yaml 顶层格式错误：{errs[:2]}")
        by = {k: (v, b) for k, v, b in blocks}
        if 'interface' not in by: rep.fail('DOC-10', 0, "agents/openai.yaml 缺 interface")
        else:
            iv, ib = by['interface']
            if iv: rep.fail('DOC-10', 0, "agents/openai.yaml interface 应为空映射")
            if not ib: rep.fail('DOC-10', 0, "agents/openai.yaml interface 缺子项")
            for want in ('display_name', 'short_description', 'default_prompt'):
                if not any(re.match(r'^[ \t]+' + want + ':', line) for _, line in ib):
                    rep.fail('DOC-10', 0, f"agents/openai.yaml interface 缺 {want}")
            for _, line in ib:
                if line.strip() and not line.startswith((' ', '\t')):
                    rep.fail('DOC-10', 0, "agents/openai.yaml interface 子项未缩进")
        for k, v, body in blocks:
            if k != 'interface':
                rep.fail('DOC-10', 0, f"agents/openai.yaml 顶层多出 {k}")
    return rep
STAGES = {'1': check_stage1, '2': check_stage2, '3': check_stage3, 'spine': check_spine, 'docs': check_docs}

def main(argv=None):
    ap = argparse.ArgumentParser(description='kkdemabu-minimax-h3 机械校验'); ap.add_argument('path', nargs='?', default='.'); ap.add_argument('--stage', required=True, choices=sorted(STAGES))
    ap.add_argument('--strict', action='store_true', help='WARN 也算失败'); ap.add_argument('--partial', action='store_true', help='阶段三分片：只核片内连续与台词子序列，不核集界／全剧编号'); ap.add_argument('--json', action='store_true', help='机器可读输出')
    ap.add_argument('--summary', action='store_true', help='按规则聚合，只列计数与首例（产物问题多时用）'); a = ap.parse_args(argv)
    if a.stage != 'docs' and (not os.path.exists(a.path)):
        print(f'FAIL 文件不存在：{a.path}'); return 1
    rep = Report(a.path)
    if a.stage == '3': check_stage3(a.path, rep, a.strict, a.partial)
    else: STAGES[a.stage](a.path, rep, a.strict)
    fails = [i for i in rep.items if i['level'] == 'FAIL']; warns = [i for i in rep.items if i['level'] == 'WARN']
    if a.json: print(json.dumps({'path': a.path, 'stage': a.stage, 'items': rep.items, 'fail': len(fails), 'warn': len(warns)}, ensure_ascii=False, indent=2))
    else:
        shown = [i for i in rep.items if i['level'] in ('FAIL', 'WARN')]
        if a.summary:
            groups = {}
            for i in shown: groups.setdefault((i['level'], i['rule']), []).append(i)
            for (lv, rule), items in sorted(groups.items(), key=lambda kv: -len(kv[1])):
                first = items[0]; loc = f"L{first['line']}" if first['line'] else '--'; print(f"{lv} {rule} ×{len(items)}  首例 {loc} {first['msg'][:70]}")
        else:
            for i in shown:
                loc = f"L{i['line']}" if i['line'] else '--'; print(f"{i['level']} {i['rule']} {loc} {i['msg']}")
        print(f'\n{a.stage}: {len(fails)} FAIL / {len(warns)} WARN')
        if not fails and (not warns or not a.strict): print('全绿：没有失败项。')
    if fails: return 1
    if a.strict and warns: return 1
    return 0
if __name__ == '__main__': sys.exit(main())
