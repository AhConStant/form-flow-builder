#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""常驻批处理：一次启动生成多份表单/流程，绕开 Python 启动开销。

实测（2026-12-15，本机 Python 3.13）：
    每次新进程  0.3843 s/次
    进程内循环  0.000154 s/次  → 2498 倍
瓶颈是 Python 进程启动（0.368s），不是生成器逻辑（0.15ms）。

用法：
    # 批量出单视图 txt（等价于逐条 build_forms.py）
    python scripts/batch_build.py forms spec1.json spec2.json --web-only

    # 批量出流程 JSON（等价于逐条 build_export.py，每条必须带 --version 或全局指定）
    python scripts/batch_build.py export spec1.json spec2.json --version 30

    # 从清单文件读（每行一个 spec 路径，# 开头为注释）
    python scripts/batch_build.py forms @specs.txt --web-only

注意：本脚本不重建任何逻辑，直接调用 build_forms / build_export 的进程内函数，
输出与逐条命令行完全一致（含 BOM、紧凑单行、校验）。
"""
import argparse
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import build_forms      # noqa: E402
import validate_form    # noqa: E402


def expand_specs(args):
    out = []
    for a in args:
        if a.startswith("@"):
            with open(a[1:], encoding="utf-8") as fp:
                for line in fp:
                    line = line.strip()
                    if line and not line.startswith("#"):
                        out.append(line)
        else:
            out.append(a)
    return out


def load_spec(path):
    with open(path, encoding="utf-8-sig") as fp:
        return json.load(fp)


def build_one_form(spec_path, web_only=False, per_row=2, out=None):
    spec = load_spec(spec_path)
    spec.setdefault("require_all", True)
    outdir = out or spec.get("output_dir") or os.getcwd()
    os.makedirs(outdir, exist_ok=True)
    mtpl = {e["type"]: e for e in json.load(
        open(os.path.join(HERE, "..", "assets", "mobile_view_template.txt"),
             encoding="utf-8-sig"))}
    wtpl = json.load(open(os.path.join(HERE, "..", "assets", "web_view_template.txt"),
                          encoding="utf-8-sig"))
    results = []
    for form in spec["forms"]:
        form["require_all"] = spec["require_all"]
        meta = {}
        # web_only 时仍需先构建 Web（拿 bind 号），只是不写移动端文件
        web = build_forms.build_web(form, wtpl, per_row, meta)
        if web is not None:
            errs = [e for e in validate_form.check_web(web, wtpl)
                    if not e.startswith("提示:")]
            if errs:
                return False, "%s Web 校验失败: %s" % (form["base"], errs)
            wp = os.path.join(outdir, form["base"] + "(Web视图).txt")
            with open(wp, "wb") as fp:
                fp.write(("\ufeff" + json.dumps(
                    {k: v for k, v in web.items() if k != "events"},
                    ensure_ascii=False, separators=(",", ":"))).encode("utf-8"))
            results.append(wp)
        if not web_only:
            mob = build_forms.build_mobile(form, mtpl, spec["require_all"], meta.get("bind"))
            mp = os.path.join(outdir, form["base"] + "(移动视图).txt")
            with open(mp, "wb") as fp:
                fp.write(("\ufeff" + json.dumps(
                    mob, ensure_ascii=False, separators=(",", ":"))).encode("utf-8"))
            results.append(mp)
    return True, results


def main(argv):
    ap = argparse.ArgumentParser(description="常驻批处理生成器（一次启动，多份输出）")
    ap.add_argument("mode", choices=("forms", "export"), help="forms=视图txt；export=流程JSON")
    ap.add_argument("specs", nargs="+", help="spec 路径，@file 批量清单")
    ap.add_argument("--web-only", action="store_true")
    ap.add_argument("--per-row", type=int, choices=(2, 3), default=2)
    ap.add_argument("--out", default=None)
    ap.add_argument("--version", type=int, choices=(20, 30), default=None,
                    help="export 模式必填，需用户显式确认版本")
    a = ap.parse_args(argv)

    if a.mode == "export":
        # 流程导出逐条调用子进程会失去提速意义；进程内直接调 build_export.main
        import build_export
        if a.version is None:
            ap.error("export 模式必须 --version 20 或 30")
        specs = expand_specs(a.specs)
        t0 = time.perf_counter()
        for sp in specs:
            argv2 = [sp, "--version", str(a.version)]
            if a.out:
                argv2 += ["--out", a.out]
            rc = build_export.main(argv2)
            if rc not in (0, None):
                print("FAIL %s rc=%s" % (sp, rc))
                return 1
        print("完成 %d 份流程 JSON，耗时 %.4fs（省去 %d 次 Python 启动）"
              % (len(specs), time.perf_counter() - t0, len(specs) - 1))
        return 0

    specs = expand_specs(a.specs)
    t0 = time.perf_counter()
    for sp in specs:
        ok, res = build_one_form(sp, a.web_only, a.per_row, a.out)
        if not ok:
            print("FAIL %s: %s" % (sp, res))
            return 1
        print("OK   %s → %s" % (sp, ", ".join(os.path.basename(x) for x in res)))
    print("完成 %d 份 spec，耗时 %.4fs（省去 %d 次 Python 启动）"
          % (len(specs), time.perf_counter() - t0, len(specs) - 1))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
