#!/usr/bin/env python3
"""
简历拼装器

用法：
    python resume/build.py --config general
    python resume/build.py --config damo --pdf
    python resume/build.py --all --md --pdf

说明：
    内容真源为 resume/data/modules/ 下的可插拔模块（每文件一节，项目一文件）；
    resume/configs/<config>.yaml 声明启用哪些模块、项目顺序与定向覆盖；
    本脚本按配置拼装上下文，用 Jinja2 模板渲染生成定向简历。
    数字口径纪律见 data/master-internal.md（阴版台账，未入库）。
"""

import argparse
import subprocess
import sys
from pathlib import Path

import yaml
from jinja2 import Environment, FileSystemLoader

ROOT = Path(__file__).parent.resolve()
DATA_DIR = ROOT / "data"
MODULES_DIR = DATA_DIR / "modules"
CONFIG_DIR = ROOT / "configs"
TEMPLATE_DIR = ROOT / "templates"
OUTPUT_DIR = ROOT / "output"


def load_yaml(path: Path) -> dict:
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def filter_by_tags(bullets, emphasis_tags):
    """根据 emphasis_tags 筛选 bullet，保留最相关的条目。"""
    if not emphasis_tags:
        return bullets

    scored = []
    for bullet in bullets:
        tags = set(bullet.get("tags", []))
        score = len(tags & set(emphasis_tags))
        scored.append((score, bullet))

    # 按匹配分数降序，分数相同保持原顺序
    scored.sort(key=lambda x: (-x[0], bullets.index(x[1])))
    return [b for _, b in scored]


def limit(items, n):
    """限制列表长度。"""
    return items[: int(n)]


def clean_markdown(text: str) -> str:
    """清理 Markdown 中的多余空行，保持段落间一个空行。"""
    import re

    # 把 3 个及以上连续换行替换为 2 个换行
    text = re.sub(r"\n{3,}", "\n\n", text)
    # 去掉行尾空格
    text = re.sub(r"[ \t]+\n", "\n", text)
    return text.strip() + "\n"


def build_context(config_name: str) -> dict:
    """按配置拼装模块，返回模板上下文。"""
    config = load_yaml(CONFIG_DIR / f"{config_name}.yaml")

    module_names = config.get("modules")
    if module_names is None:
        # 默认启用全部模块（projects/ 子目录按文件名排序）
        module_names = sorted(
            p.relative_to(MODULES_DIR).with_suffix("").as_posix()
            for p in MODULES_DIR.rglob("*.yaml")
        )

    context = {"projects": []}
    for name in module_names:
        path = MODULES_DIR / f"{name}.yaml"
        if not path.exists():
            raise FileNotFoundError(f"模块不存在: {path}")
        module = load_yaml(path)
        module.pop("_meta", None)
        for key, value in module.items():
            if key == "project":
                context["projects"].append(value)
            else:
                context[key] = value

    context.update(config)

    # 处理 skills：如果配置指定了 categories，则筛选
    skill_categories = config.get("skill_categories", "all")
    if skill_categories != "all":
        context["skills"] = [
            s for s in context["skills"] if s["category"] in skill_categories
        ]

    context["project_order"] = config.get(
        "project_order", [p["name"] for p in context["projects"]]
    )
    return context


def render(config_name: str, template_name: str, out_suffix: str) -> Path:
    """渲染指定配置的简历文件。"""
    context = build_context(config_name)

    env = Environment(loader=FileSystemLoader(TEMPLATE_DIR))
    env.filters["filter_by_tags"] = filter_by_tags
    env.filters["limit"] = limit

    rendered = clean_markdown(env.get_template(template_name).render(context))

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    out_path = OUTPUT_DIR / f"{config_name}.{out_suffix}"
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(rendered)

    print(f"Generated: {out_path}")
    return out_path


def build_pdf(config_name: str, typ_path: Path) -> Path:
    """使用 typst 编译 PDF。"""
    pdf_path = OUTPUT_DIR / f"{config_name}.pdf"
    cmd = ["typst", "compile", str(typ_path), str(pdf_path)]
    subprocess.run(cmd, check=True)
    print(f"Generated: {pdf_path}")
    return pdf_path


def build_one(config_name: str, with_md: bool, with_pdf: bool):
    typ = render(config_name, "resume.typ.j2", "typ")
    if with_md:
        render(config_name, "resume.md.j2", "md")
    if with_pdf:
        build_pdf(config_name, typ)


def main():
    parser = argparse.ArgumentParser(description="Build resumes from pluggable modules")
    parser.add_argument("--config", help="Config name, e.g. general or damo")
    parser.add_argument("--all", action="store_true", help="Build all configs")
    parser.add_argument("--pdf", action="store_true", help="Also compile PDF via typst")
    parser.add_argument("--md", action="store_true", help="Also generate Markdown")
    args = parser.parse_args()

    if args.all:
        for config_file in sorted(CONFIG_DIR.glob("*.yaml")):
            build_one(config_file.stem, args.md, args.pdf)
    elif args.config:
        build_one(args.config, args.md, args.pdf)
    else:
        parser.print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()
