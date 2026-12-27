"""字幕清單 -> 念的文字。say.py 清單.txt say.json（清單由 NARRATION_LIST 產生）"""
import sys, os, json, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) ); import spoken
PRE = {"zh": {"像 99、": "像九九、", "TASVideos 9806 號": "TASVideos 九八零六號", "FF": "F F ", "HDMI": "H D M I "},
       "en": {" min ": " minutes ", " s, using": " seconds, using", "99 plus": "Nine nine plus", "submission 9806": "submission nine eight zero six", "HDMI": "H D M I", "pad 1": "pad one", "pad 2": "pad two"}}
o = {}
for l in open(sys.argv[1]):
    k, g, t = json.loads(l); s = t
    for a, b in PRE[g].items(): s = s.replace(a, b)
    o[k] = {"lang": g, "text": t, "say": re.sub(r"  +", " ", getattr(spoken, g)(s))}
json.dump(o, open(sys.argv[2], "w"), ensure_ascii=False, indent=0); print(len(o), "句")
