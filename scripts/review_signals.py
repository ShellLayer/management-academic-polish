"""Local review cues. These compare patterns, never decide what a claim means."""
import re
from collections import Counter

# Preserve order inside lists. Changed ordering may also be a legitimate rewrite.
VALUE = r"[+−-]?(?:\d+(?:\.\d+)?|\.\d+)(?:[eE][+-]?\d+)?[%％]?"
SERIES = re.compile(
    r"(?:分别(?:为|是|达到|等于)?|依次(?:为|是)?)\s*[:：]?\s*"
    rf"({VALUE}(?:\s*(?:、|，|,|和|及|与|以及)\s*{VALUE})+)"
)
MODEL = re.compile(
    r"((?:表|模型|列|Table|Model|Column)\s*[(（]?\d+[a-zA-Z]?[)）]?)"
    r"\s*(?:中|的)?\s*[,，:]?\s*(β|系数|估计值|coef|beta|p)\s*(?:为|是|=|：)\s*"
    rf"({VALUE})", re.I
)
GROUP = re.compile(r"较高|较低|高组|低组|高水平|低水平|高风险|低风险|对照组|实验组|处理组|控制组|[甲乙丙丁A-Z]组")
SIGNIFICANCE = re.compile(r"(?:不|未达|未达到|并不|未发现)?显著(?:为正|为负|正向|负向)?")
METHOD = re.compile(r"(?:使用|采用|基于|运用|利用|借助)([^。，,；;\n]{1,24}?(?:模型|分析法|回归法|实验法|访谈法))")
TASK = re.compile(r"检验|估计|识别|比较|探究|考察|测算|预测|评估|测度|解释|分析|验证")
SPEAKER = re.compile(r"受访(?:者|对象|人)|被访者|访谈对象|研究者|研究团队|作者|课题组|受调查者|当事人")
REPORT = re.compile(r"(?:所言|说|表示|回忆|指出|称|写道|提到|认为)[，,：:]?\s*[“‘\"]")
CUES = {
    "project_stage": r"(?:计划|拟|打算|已经|已)(?:于|在|开展|选|调查|实施|访谈|收集|完成|建立|构建|采集|招募|采用|使用|纳入)",
    "population_scope": r"所有|全部|全体|部分|仅限|少数|多数",
    "question_task": r"如何(?:判断|区分|确定|衡量|识别|评估|测量|解释|界定|选择)|是否|多大程度|何种程度",
    "negation": r"未能|未发现|未观察到|未检出|不显著|不足以|无法|不能|并未|并不|没有",
    "uncertainty": r"可能|或许|尚未|未必|有待|不一定",
}
POLARITY = re.compile(r"抑制|阻碍|削弱|降低|减少|压制|推动|促进|增强|提高|增加|推波助澜")
NEGATIVE = {"抑制", "阻碍", "削弱", "降低", "减少", "压制"}


def series(text):
    return [tuple(re.findall(VALUE, x)) for x in SERIES.findall(text)]


def series_keys(text):
    """Look for reordered Latin variable labels close to a numeric list."""
    keys = []
    for m in SERIES.finditer(text):
        left = re.split(r"[。；;，,：:\n]", text[:m.start()])[-1]
        labels = re.findall(r"[a-zA-Z][A-Za-z_0-9]*(?:\s*[×*]\s*[A-Za-z_0-9]+)*", left)
        n = len(re.findall(VALUE, m[1]))
        if len(labels) >= n:
            keys.append(tuple(re.sub(r"\s+", "", v) for v in labels[-n:]))
    return keys


def qualified_actions(text):
    """Notice shifts in which predicate is hedged, even with equal hedge counts."""
    return re.findall(r"(?:可能|或许|未必)(?:会|将|进一步)?(强化|增强|减弱|抑制|促进|产生|引起|造成|导致|改变|影响)", text)


def group_results(text):
    pairs = []
    for sentence in re.split(r"[。；;!?！？\n]", text):
        group = None
        for m in re.finditer(f"(?:{GROUP.pattern})|(?:{SIGNIFICANCE.pattern})", sentence):
            if GROUP.fullmatch(m[0]):
                group = m[0]
            elif group:
                pairs.append((group, m[0]))
    return Counter(pairs)


def method_tasks(text):
    pairs = []
    for clause in re.split(r"[。；;!?！？\n]", text):
        hits = list(METHOD.finditer(clause))
        for i, m in enumerate(hits):
            end = hits[i+1].start() if i+1 < len(hits) else len(clause)
            pairs.extend((m[1], verb) for verb in TASK.findall(clause[m.end():end]))
    return Counter(pairs)


def speakers(text):
    roles = []
    for m in REPORT.finditer(text):
        nearby = SPEAKER.findall(text[max(0, m.start()-18):m.start()])
        if nearby:
            roles.append(nearby[-1])
    return roles


def signals(before, after):
    """Return only rule names. Retain paragraph numbers in the calling gate."""
    if before == after:
        return []
    flags = []
    def models(s):
        return Counter((re.sub(r"\s+", "", m[1]), m[2], m[3]) for m in MODEL.finditer(s))

    for name, extract in (("ordered_values", series), ("ordered_variables", series_keys),
                          ("model_value", models), ("qualified_action", qualified_actions),
                          ("group_result", group_results), ("quote_source", speakers),
                          ("method_task", method_tasks)):
        if extract(before) != extract(after):
            flags.append(name)
    for name, pattern in CUES.items():
        if Counter(re.findall(pattern, before)) != Counter(re.findall(pattern, after)):
            flags.append(name)
    def directions(s):
        return [v in NEGATIVE for v in POLARITY.findall(s)]
    b, a = directions(before), directions(after)
    if set(b) != set(a) or (len(b) == len(a) and b != a):
        flags.append("direction")
    return flags
