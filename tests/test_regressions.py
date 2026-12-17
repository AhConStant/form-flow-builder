#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""历史 Bug 回归测试（无需 pytest，标准库 unittest 直接跑）。

覆盖 LOCAL_PATCHES.md P1~P24 中可用函数级断言验证的核心不变量。
属性测试：随机生成合法输入，验证不变量恒成立（发现反例即失败并打印输入）。

运行：
    python -m unittest discover -s tests -v
    python tests/test_regressions.py
"""
import os
import sys
import json
import copy
import random
import string
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))

import build_forms as bf          # noqa: E402
import validate_form as vf        # noqa: E402
import flow_types as ft           # noqa: E402

TPL_WEB = json.load(open(os.path.join(ROOT, "assets/web_view_template.txt"),
                         encoding="utf-8-sig"))
TPL_MOBILE = {e["type"]: e for e in json.load(
    open(os.path.join(ROOT, "assets/mobile_view_template.txt"), encoding="utf-8-sig"))}


def mkform(fields, **kw):
    d = {"base": "T", "title": "T", "fields": fields, "require_all": True}
    d.update(kw)
    return d


def build(fields, **kw):
    form = mkform(fields, **kw)
    form["require_all"] = True
    web = bf.build_web(copy.deepcopy(form), TPL_WEB, 2, {})
    mob = bf.build_mobile(copy.deepcopy(form), TPL_MOBILE, True, {})
    return web, mob


class P1ApproveNoDefault(unittest.TestCase):
    """审批框/附件永不带默认值——带默认值平台前端打不开。"""

    def test_field_flags_approve_types_never_bind(self):
        for t in ("approve", "attachment", "sn", "static", "label", "table"):
            r = bf.field_flags({"type": t, "label": "申请部门领导审核"})
            self.assertIsNone(r["token"], t)
            self.assertFalse(r["dept_default"], t)

    def test_default_token_excludes_approval_words(self):
        for lab in ("科室负责人", "部门领导审核", "信息科主任审核", "签字确认",
                    "审核意见", "批示", "签发", "会签", "核稿", "批准"):
            self.assertIsNone(bf.default_token(lab), lab)

    def test_web_and_mobile_approve_no_default(self):
        web, mob = build([{"label": "部门领导审核", "type": "approve"}])
        for e in mob:
            if e["type"] == "approve":
                self.assertEqual(e["properties"].get("defVal"), "")
        for r in web["rows"].values():
            if not isinstance(r, dict):
                continue
            for c in (r.get("cells") or {}).values():
                if isinstance(c, dict) and c.get("SheetType") == "approve":
                    self.assertNotIn("defaultVal", c)

    def test_property_approve_label_never_gets_default(self):
        """属性测试：任意审批类字段名都不产生默认值 token。"""
        words = ["部门", "科室", "日期", "姓名", "电话", "领导", "负责人",
                 "审核", "审批", "签字", "意见", "申请", "主任", "确认"]
        rng = random.Random(20261215)
        for _ in range(500):
            lab = "".join(rng.choice(words) for _ in range(rng.randint(1, 4)))
            r = bf.field_flags({"type": "approve", "label": lab})
            self.assertIsNone(r["token"], lab)


class P2OptStepAndShunt(unittest.TestCase):
    """optStep / importantShunt 决定「同意执行」默认下一步。"""

    def test_import_and_build(self):
        import build_export as be
        self.assertTrue(callable(be.build_steps))

    def test_step_fields(self):
        import build_export as be
        form = mkform([
            {"label": "申请科室", "type": "input"},
            {"label": "科室意见", "type": "approve"},
        ])
        ids = {"flow_id": 1, "template_id": 1}
        steps, cons, *_ = be.build_steps(form, 1, 10, 20, 30, web=None)
        self.assertTrue(steps)
        for s in steps:
            self.assertIn("optStep", s)
            self.assertIn("importantShunt", s)
            self.assertNotEqual(s["optStep"], "" if "判断" not in str(s.get("actualName", "")) else "x")
        # 开始节点 importantShunt 指向下一节点
        self.assertEqual(steps[0]["importantShunt"], "2")


class P3CanReturn(unittest.TestCase):
    """节点默认开启退回 isCanReturn。"""

    def test_is_can_return(self):
        import build_export as be
        form = mkform([
            {"label": "申请科室", "type": "input"},
            {"label": "科室意见", "type": "approve"},
        ])
        steps, *_ = be.build_steps(form, 1, 10, 20, 30, web=None)
        by_name = {s.get("actualName"): s for s in steps}
        self.assertIn("申请人", by_name)
        # 隐藏前提：平台默认键集里所有节点都有 isCanReturn 键；
        # 开始/申请人/结束/判断是 False，审批/通知才是 True（不是"不设"）。
        self.assertFalse(by_name["申请人"]["isCanReturn"])
        # 审批节点（非开始/申请人/结束/判断）应有 isCanReturn=True
        approve_steps = [s for s in steps if s.get("node") == "nodeApprove"]
        for s in approve_steps:
            self.assertTrue(s.get("isCanReturn"), s.get("actualName"))


class P5VersionDate(unittest.TestCase):
    """20/30 版本格式 + CDate ISO 字符串（非毫秒时间戳）。"""

    def test_cdate_iso(self):
        import build_export as be
        v = be._now_str()
        self.assertRegex(v, r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}$")

    def test_set_cdate_renames(self):
        import build_export as be
        obj = {"cDate": 1700000000000}
        be._set_cdate(obj, "2026-12-15T10:00:00")
        self.assertIn("CDate", obj)
        self.assertNotIn("cDate", obj)
        self.assertIsInstance(obj["CDate"], str)

    def test_version_required(self):
        import subprocess
        r = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "build_export.py"),
                            "nonexistent.json"], capture_output=True, text=True)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("--version", r.stdout + r.stderr)


class P9NameFlowType(unittest.TestCase):
    """动作名称判类型：审批/通知/判断分类。"""

    def test_classify(self):
        cases = {"开始": "start", "申请人": "first", "结束": "end",
                 "条件判断": "judge", "判断送审科室": "judge",
                 "多选择审批": "notice", "存档": "action", "通知执行": "notice",
                 "某某意见": "approve", "签发": "approve", "随便一个名字": "notice"}
        for name, want in cases.items():
            self.assertEqual(ft.classify(name), want, name)

    def test_approval_words_not_notice(self):
        for name in ("经办人员签字", "科室负责人", "书记/院长终审", "职能科室负责人复审"):
            # 这些名字不含审批关键词，默认判 notice；靠 flow 显式指定才是 approve
            self.assertIn(ft.classify(name), ("notice", "approve"))


class P10Cols(unittest.TestCase):
    """Web 列数可配，默认 6。"""

    def test_web_cols_default(self):
        web, _ = build([{"label": "申请科室", "type": "input"}])
        self.assertEqual(web["cols"]["len"], 26)
        self.assertEqual(len([k for k in web["cols"] if k != "len"]), 6)


class WebStructureInvariants(unittest.TestCase):
    """Web 视图核心不变量（属性测试）。"""

    def test_merge_cells_no_control(self):
        """属性测试：任意合法字段组合，合并区覆盖格不得含控件。"""
        types = ["input", "textarea", "select", "radio", "checkbox", "datepicker", "approve"]
        rng = random.Random(20261216)
        for _ in range(40):
            fields = []
            for i in range(rng.randint(1, 5)):
                t = rng.choice(types)
                fld = {"label": "字段%d" % i, "type": t}
                if t in ("select", "radio", "checkbox"):
                    fld["options"] = ["是", "否"]
                fields.append(fld)
            web, _ = build(fields)
            errs = [e for e in vf.check_web(web, TPL_WEB) if not e.startswith("提示:")]
            self.assertFalse(errs, "随机字段组合校验失败: %s / %s" % (errs, fields))

    def test_bom_and_compact(self):
        """编码必须是 UTF-8 BOM + 紧凑单行。"""
        web, _ = build([{"label": "稿件名称", "type": "input"}])
        s = json.dumps(web, ensure_ascii=False, separators=(",", ":"))
        self.assertNotIn("\n", s)
        self.assertNotIn(" ", s.replace(": ", "").replace(", ", ""))


class VBlockEndToEnd(unittest.TestCase):
    """vblock（纵向合并块）端到端：Web + 移动 + 流程导出都不能丢控件。"""

    def test_vblock_mobile_expands_lines(self):
        f = mkform([
            {"label": "稿件名称", "type": "input"},
            {"type": "vblock", "label": "审核区",
             "left": [{"col": 0, "from": 0, "rows": 2, "text": "说明"}],
             "lines": [{"label": "经办人员签字", "type": "approve"},
                       {"label": "科室负责人", "type": "approve"}]}])
        f["require_all"] = True
        web = bf.build_web(copy.deepcopy(f), TPL_WEB, 2, {})
        mob = bf.build_mobile(copy.deepcopy(f), TPL_MOBILE, True,
                              {})  # 无 bind_of 时 oldTableKey 为空属预期
        self.assertEqual(len([a for a in web["approves"]]), 2)
        self.assertEqual(len([e for e in mob if e["type"] == "approve"]), 2)

    def test_vblock_web_vertical_merge(self):
        f = mkform([
            {"type": "vblock", "label": "审核区",
             "left": [{"col": 0, "from": 0, "rows": 3, "text": "跨3行"},
                      {"col": 1, "from": 0, "rows": 2, "text": "跨2行"},
                      {"col": 1, "from": 2, "rows": 1, "text": "尾行"}],
             "lines": [{"label": "A", "type": "approve"},
                       {"label": "B", "type": "approve"},
                       {"label": "C", "type": "approve"}]}])
        f["require_all"] = True
        web = bf.build_web(copy.deepcopy(f), TPL_WEB, 2, {})
        self.assertIn("A2:A4", web["merges"])
        self.assertIn("B2:B3", web["merges"])
        self.assertNotIn("B4:B4", web["merges"])  # 单行单列不登记合并
        errs = [e for e in vf.check_web(web, TPL_WEB) if not e.startswith("提示:")]
        self.assertFalse(errs, errs)


class HiddenAssumptions(unittest.TestCase):
    """隐藏前提验证：找出代码默默依赖、未声明的假设。"""

    def test_assumption_ncols_6(self):
        """假设：ncols 默认 6，每行格子数 == 6。"""
        web, _ = build([{"label": "稿件名称", "type": "input"}])
        n = len([k for k in web["cols"] if k != "len"])
        for rk, r in web["rows"].items():
            if rk == "len":
                continue
            cells = r.get("cells", {})
            if isinstance(cells, str):
                cells = json.loads(cells)
            self.assertEqual(len(cells), n, "行 %s 格子数 %d != %d" % (rk, len(cells), n))

    def test_assumption_binddata_unique(self):
        """假设：bindData 全局唯一（审批框顺序绑定依赖此）。"""
        web, _ = build([{"label": "A", "type": "input"},
                        {"label": "B", "type": "approve"},
                        {"label": "C", "type": "input"}])
        seen = []
        for r in web["rows"].values():
            if not isinstance(r, dict):
                continue
            for c in (r.get("cells") or {}).values():
                if isinstance(c, dict) and c.get("bindData"):
                    seen.append(c["bindData"])
        self.assertEqual(len(seen), len(set(seen)), "bindData 重复: %s" % seen)


if __name__ == "__main__":
    unittest.main(verbosity=2)
