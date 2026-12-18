#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""check_words.py — 家长话术自检：说出口前（或发出去前）跑一遍。

用法：
  python3 check_words.py "你怎么这么笨，这道题讲了八百遍"     # 直接检查一句
  python3 check_words.py --file 话术稿.txt                    # 检查一个文件
  cat 话术稿.txt | python3 check_words.py                     # 从标准输入读
  python3 check_words.py --selftest                           # 自检（17 条断言）

退出码：0 = 没命中"炸雷话"；1 = 有命中；2 = 用法错误。
零依赖，Python 3.8+ 可跑。
"""

import argparse
import re
import sys

# 规则：pattern 命中 → 给出 类型 / 为什么 / 换成什么
RULES = [
    {
        "id": "R01", "type": "人格攻击",
        "pattern": r"你怎么这么(?:笨|傻|蠢|没用|废物)|真是个(?:笨蛋|废物)|笨死了",
        "why": "攻击的是人，不是事；孩子会把这句话当成对自己的定义记很久。",
        "fix": "这一步卡住了，我们看看卡在哪。",
    },
    {
        "id": "R02", "type": "情感绑架",
        "pattern": r"我都是为你好|我这么辛苦都是为了你|为了你我付出多少",
        "why": "堵住反驳，把关心变成债务；孩子只会内疚，不会改变。",
        "fix": "我担心的是……（说自己的担心，不摆功劳）",
    },
    {
        "id": "R03", "type": "比较",
        "pattern": r"你看看人家|你看人家|别人家的孩子|跟你说了看看.{0,6}同学",
        "why": "比较生敌意，不生动力。",
        "fix": "你上次做对过类似的，那次是怎么想的？",
    },
    {
        "id": "R04", "type": "威胁",
        "pattern": r"你再这样我(?:就|可)|再这样就不要你了",
        "why": "威胁说一次会失效，还会伤关系。",
        "fix": "我们定个规则，都遵守。",
    },
    {
        "id": "R05", "type": "泄愤",
        "pattern": r"说了多少次了|跟你说了多少遍|讲了多少回了",
        "why": "是情绪的出口，不是解决问题的办法。",
        "fix": "我们把它写下来贴墙上。",
    },
    {
        "id": "R06", "type": "撤回关系",
        "pattern": r"随便你|我不管了|爱咋咋地",
        "why": "撤回关系比骂更伤人——孩子感受到的是被丢下。",
        "fix": "我先想一下，半小时后再谈。",
    },
    {
        "id": "R07", "type": "否定情绪",
        "pattern": r"你还有脸哭|哭什么哭|不许哭|别哭了",
        "why": "禁止情绪表达，孩子只会学会把情绪藏起来。",
        "fix": "你想哭就哭，我在这儿。",
    },
    {
        "id": "R08", "type": "内疚绑架",
        "pattern": r"对得起谁|对得起我们吗|对得起这个家",
        "why": "用内疚绑架孩子，分数成了道德负担。",
        "fix": "这次哪部分丢分最多？",
    },
    {
        "id": "R09", "type": "否定存在",
        "pattern": r"早知道你这样|当初就不该(?:生你|要你)|没有你我|生你干嘛",
        "why": "这句话的伤害不可逆。",
        "fix": "不说。这句话没有替代句；先离开现场，等平静了再说。",
    },
    {
        "id": "R10", "type": "贴标签",
        "pattern": r"你怎么这么(?:懒|不认真|粗心|叛逆|胆小|内向)|你就是(?:懒|不认真|粗心|笨)",
        "why": "标签说出口，就会变成孩子的自我认知（“反正我就是这样”）。",
        "fix": "说事实：这周有 3 次作业到 23 点后才做完——我们看是哪卡住了。",
    },
    {
        "id": "R11", "type": "否定未来",
        "pattern": r"没出息|能有什么出息|这辈子就这样了|以后捡破烂|白养你了",
        "why": "把一次表现说成一生结果，孩子会信。",
        "fix": "这次哪部分丢分最多？我们一起看。",
    },
    {
        "id": "R12", "type": "恐吓",
        "pattern": r"再哭警察就来抓你|让老师把你|不要你了|把你扔掉|把你送给别人",
        "why": "用恐惧逼服从，会破坏安全感。",
        "fix": "我知道你不想停，再玩 2 分钟我们就走，你来定闹钟。",
    },
    {
        "id": "R13", "type": "攻击",
        "pattern": r"滚(?:开|出去)?|闭嘴|你有病吧",
        "why": "攻击的是人，不是事。",
        "fix": "我现在很生气，我需要 10 分钟。（说完先离开现场）",
    },
    {
        "id": "R14", "type": "偏心比较",
        "pattern": r"你是(?:哥哥|姐姐).{0,8}(?:让着|学学)他|你看看(?:你哥|你姐|你弟|你妹)",
        "why": "孩子之间的比较会变成长期的手足敌意。",
        "fix": "只说他自己：这次比上次多做了哪一件事？",
    },
    {
        "id": "R15", "type": "情绪否定",
        "pattern": r"这有什么(?:好哭|好怕|大不了|了不起)的|这点事都受不了",
        "why": "否定感受，孩子以后就不跟你说了。",
        "fix": "这件事让你挺难受的，我想听听。",
    },
]

COMPILED = [(r, re.compile(r["pattern"])) for r in RULES]


def check(text):
    """返回命中列表：[(rule, matched_text, line_no)]"""
    hits = []
    for line_no, line in enumerate(text.splitlines(), start=1):
        for rule, regex in COMPILED:
            for m in regex.finditer(line):
                hits.append((rule, m.group(0), line_no))
    return hits


def report(text):
    hits = check(text)
    if not hits:
        print("通过：没有命中'炸雷话'。说出口之前，再读一遍，确认语气是平的。")
        return 0
    print("命中 %d 处（说出口前请再看一眼）：\n" % len(hits))
    for i, (rule, matched, line_no) in enumerate(hits, start=1):
        loc = "" if line_no <= 1 and len(text.splitlines()) == 1 else " [第 %d 行]" % line_no
        print("%d. [%s] %s%s" % (i, rule["type"], matched, loc))
        print("   为什么：%s" % rule["why"])
        print("   换成：%s" % rule["fix"])
        print()
    print("记住：这句话说出口之前，先离开现场 10 分钟，再决定要不要说。")
    return 1


SELFTEST_CASES = [
    ("你怎么这么笨，这道题讲了几遍了", 1),
    ("这道题卡在哪一步？我们看看", 0),
    ("我都是为你好，你以后就知道了", 1),
    ("你看看人家小明，再看看你", 1),
    ("你上次做对过类似的，那次怎么想的？", 0),
    ("你再这样我就取消周末出游", 1),
    ("说了多少次了，就是改不了", 1),
    ("随便你，我不管了", 2),
    ("你想哭就哭，我在这儿", 0),
    ("考这点分对得起谁？", 1),
    ("早知道你这样就不该生你", 1),
    ("这周有 3 次作业到 23 点后才做完，我们看是哪卡住了", 0),
    ("这点事都受不了，以后怎么办", 1),
    ("我现在很生气，我需要 10 分钟，待会儿再说", 0),
    ("我是你妈，我能害你吗，我都是为你好", 1),
    ("你给我闭嘴", 1),
    ("今天老师说你作业没交，我回去核实一下，晚上我们俩一起看清单", 0),
]


def selftest():
    failed = 0
    for idx, (text, expect) in enumerate(SELFTEST_CASES, start=1):
        got = len(check(text))
        ok = got == expect
        if not ok:
            failed += 1
        print("%s #%02d 期望 %d 命中，实际 %d —— %r" % ("PASS" if ok else "FAIL", idx, expect, got, text))
    print("\n自检：%d 通过 / %d 失败（共 %d 条）" % (len(SELFTEST_CASES) - failed, failed, len(SELFTEST_CASES)))
    return 1 if failed else 0


def main():
    parser = argparse.ArgumentParser(description="家长话术自检：说出口前跑一遍")
    parser.add_argument("text", nargs="?", help="要检查的话（引号包起来）")
    parser.add_argument("--file", help="要检查的文本文件（UTF-8）")
    parser.add_argument("--selftest", action="store_true", help="自检 17 条断言")
    args = parser.parse_args()

    if args.selftest:
        sys.exit(selftest())

    if args.file:
        try:
            with open(args.file, "r", encoding="utf-8") as f:
                text = f.read()
        except OSError as e:
            print("读文件失败：%s" % e, file=sys.stderr)
            sys.exit(2)
    elif args.text:
        text = args.text
    elif not sys.stdin.isatty():
        text = sys.stdin.read()
    else:
        parser.print_help()
        sys.exit(2)

    if not text.strip():
        print("没有可检查的文本。", file=sys.stderr)
        sys.exit(2)

    sys.exit(report(text))


if __name__ == "__main__":
    main()
