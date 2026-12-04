"""Round-1 polish: replace stiff translations in out/*.tsv (keyed by English source)."""
import glob
import json

FIX = {
    "Seawater in your veins": "老水手",
    "Bare hull": "裸船体",
    "You're diving too deep": "你潜得太深了",
    "Flex race": "弹性起航赛",
    "Self through loop": "绳头穿环",
    "Trampoline": "网床",
    "Mark port": "左舷过标",
    "Mark starboard": "右舷过标",
    "Horizon steady": "地平线保持水平",
    "Marine growth": "海生物附着",
    "Test underwater growth": "测试水下海生物附着",
    "The waves are overruled": "波浪已改为手动设置",
    "Polar diagram": "极曲线图",
    "Compute polars": "计算极曲线",
    "Polar (Estimated for design values)": "极曲线（按设计值估算）",
    "Polar (Based on all boat performances)": "极曲线（基于所有船只的表现）",
    "Polar (Based on this boat's performance)": "极曲线（基于这艘船的表现）",
    "Recording polar speed data": "正在记录极曲线航速数据",
    "Polar recorded data is reset for change in conditions": "天气条件变化，已重置记录的极曲线数据",
    "Color telltales": "气流线颜色",
    "Sunroof or sprayhood": "遮阳篷或防浪篷",
    "% on this route": "%（在此航线上）",
    "% of all ships": "%（占全部船舶）",
    "% of traffic\n": "%（占交通量）\\n",
    "Closed club": "非公开俱乐部",
    "Delete membership": "取消会籍",
    "Tacking: Follow center line": "迎风折线航行：沿中线",
    "No recovery": "不自动扶正",
    "Steer to port": "向左转舵",
    "Steer to starboard": "向右转舵",
    "Web connection": "网页连接",
    "Hull speed barrier": "船体极限航速",
    "Adjust hull speed barrier": "调整船体极限航速",
    "Planing barrier": "滑行门槛",
    "planing barrier": "滑行门槛",
    "You've got plenty of bubbles ([balance])": "你的泡泡还很多（[balance]）",
    "Copy this boat to a new [boat]": "把这艘船复制成一艘新[boat]",
    "Add a new [boat] with this boat design": "用此船型设计新增一艘[boat]",
    "Got resupply": "已补给",
    "Stop sailing after": "多久后停止航行",
    "Nothing active to control": "当前没有可操控的对象",
    "Sailaway support needed": "需要联系 Sailaway 客服",
    "Meet others": "认识其他水手",
    "Use this": "用这个",
    "Oops, something went wrong": "哎呀，出了点问题",
    "Only the bare hull. Exclude the mast, bowsprit, trawler poles, sunroof, interior, sails, railings, stays, smaller parts that are invisible at a large distance or any movable parts.":
        "仅裸船体。不包括桅杆、船首斜桅、拖网杆、遮阳篷、内饰、帆、栏杆、支索、远处看不见的小部件以及任何可动部件。",
    "Sailing is always fun. But try to keep a close eye on what you do, what happens and how the boat behaves.":
        "航行总是很有趣。不过要多留意自己的操作、周围的变化和船的反应。",
    "You are in full controll of trimlines, sheets and everything else. But no mater what happens, the boat will not capsize.":
        "调帆索、帆脚索等一切都由你自己操作。不过无论怎样，船都不会翻。",
    "After all Sailaway III is created by sailors, including you.": "",
}
FIX = {k: v for k, v in FIX.items() if v}

n = 0
seen = set()
for fn in sorted(glob.glob('out/*.tsv')):
    lines = open(fn, encoding='utf-8').read().split('\n')
    for i, line in enumerate(lines):
        e, sep, z = line.partition('\t')
        if not sep:
            continue
        k = json.loads(e)
        if k in FIX and z != '-' and z != FIX[k]:
            lines[i] = e + '\t' + FIX[k]
            n += 1
        if k in FIX:
            seen.add(k)
    open(fn, 'w', encoding='utf-8', newline='\n').write('\n'.join(lines))
print('lines changed', n, 'keys not found', sorted(set(FIX) - seen))
