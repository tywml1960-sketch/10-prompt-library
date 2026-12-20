"""CLI for the prompt library."""

from __future__ import annotations

import argparse
import json
import sys

from .store import PromptStore, render


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="prompt-lib", description="مكتبة برومبتات محلية")
    parser.add_argument("--db", default="prompts.db")
    sub = parser.add_subparsers(dest="command", required=True)

    save = sub.add_parser("save", help="احفظ برومبت")
    save.add_argument("name")
    save.add_argument("body")
    save.add_argument("--tag", action="append", default=[])

    show = sub.add_parser("show", help="اطبع برومبت واملأ متغيراته")
    show.add_argument("name")
    show.add_argument("--set", action="append", default=[], metavar="KEY=VALUE")

    listing = sub.add_parser("list", help="اعرض البرومبتات")
    listing.add_argument("--query", default="")
    listing.add_argument("--tag", default="")

    render_cmd = sub.add_parser("render", help="املأ المتغيرات في نص مباشر")
    render_cmd.add_argument("body")
    render_cmd.add_argument("--set", action="append", default=[], metavar="KEY=VALUE")

    delete = sub.add_parser("delete", help="امسح برومبت")
    delete.add_argument("name")

    sub.add_parser("export", help="اطبع المكتبة Markdown")

    args = parser.parse_args(argv)

    if args.command == "render":
        values = dict(item.split("=", 1) for item in args.set)
        try:
            print(render(args.body, values))
        except KeyError as exc:
            print(exc, file=sys.stderr)
            return 2
        return 0

    with PromptStore(args.db) as store:
        if args.command == "save":
            prompt = store.save(args.name, args.body, args.tag)
            print(json.dumps(prompt.as_dict(), ensure_ascii=False))
        elif args.command == "show":
            prompt = store.get(args.name)
            if not prompt:
                print(f"مفيش برومبت اسمه {args.name}", file=sys.stderr)
                return 1
            values = dict(item.split("=", 1) for item in args.set)
            try:
                print(render(prompt.body, values))
            except KeyError as exc:
                print(exc, file=sys.stderr)
                return 2
        elif args.command == "list":
            for prompt in store.search(args.query, args.tag):
                print(f"{prompt.name}\t{','.join(prompt.tags)}\t{len(prompt.body)} حرف")
        elif args.command == "delete":
            if not store.delete(args.name):
                print("مفيش برومبت بالاسم ده", file=sys.stderr)
                return 1
            print("اتمسح")
        else:
            print(store.export_markdown())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
