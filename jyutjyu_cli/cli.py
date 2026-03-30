#!/usr/bin/env python3
"""
粵語辭叢 CLI - Cantonese Dictionary Command Line Interface

Usage:
    jyutjyu [OPTIONS] COMMAND [ARGS]...]

Commands:
    search     搜尋詞條（詞頭、粵拼或釋義）
    entry      用 ID 搵詞條
    word       搵某個詞頭嘅所有詞條
    dict       列出詞典或顯示詞典資訊
    suggest    詞頭建議（自動完成）
    random     隨機詞條
    browse     按粵拼聲母瀏覽
    repl       啟動互動模式
"""

import os
import sys
import click
from pathlib import Path
from typing import Optional

from .core import (
    JyutjyuClient,
    ClientConfig,
    DictionaryEntry,
    format_entry,
    format_search_results,
    format_dictionary_info,
    format_dictionary_list,
    format_suggestions,
    format_browse_results,
    to_json,
    strip_ansi,
)


def get_default_data_dir() -> Optional[str]:
    """Find default data directory."""
    candidates = [
        Path(__file__).parent.parent.parent.parent.parent / "Jyutjyu" / "public" / "dictionaries",
        Path.home() / ".jyutjyu" / "dictionaries",
        Path.cwd() / "dictionaries",
    ]
    for p in candidates:
        if p.exists() and (p / "index.json").exists():
            return str(p)
    return None


def create_client(
    site_url: Optional[str],
    data_dir: Optional[str],
) -> JyutjyuClient:
    """Create configured client."""
    config = ClientConfig()
    
    if data_dir:
        config.data_dir = data_dir
    elif site_url:
        config.site_url = site_url
    else:
        default_dir = get_default_data_dir()
        if default_dir:
            config.data_dir = default_dir
        else:
            config.site_url = "https://www.jyutjyu.com"
    
    return JyutjyuClient(config)


def output_result(result, use_json: bool = False):
    """Output result with optional JSON formatting."""
    if use_json:
        click.echo(to_json(result))
    else:
        if isinstance(result, str):
            click.echo(result)
        else:
            click.echo(str(result))


class CliContext:
    """Click context object."""
    site_url: Optional[str] = None
    data_dir: Optional[str] = None
    use_json: bool = False
    dict_id: Optional[str] = None


@click.group()
@click.option('--site-url', '-u', help='API 網址（預設：https://www.jyutjyu.com）')
@click.option('--data-dir', '-d', type=click.Path(exists=True), help='本地數據目錄（離線模式）')
@click.option('--json', '-j', 'use_json', is_flag=True, help='輸出 JSON 格式')
@click.option('--dict', '-D', 'dict_id', help='篩選指定詞典')
@click.pass_context
def cli(ctx, site_url, data_dir, use_json, dict_id):
    """粵語辭叢 - Cantonese Dictionary CLI."""
    ctx.obj = CliContext()
    ctx.obj.site_url = site_url
    ctx.obj.data_dir = data_dir
    ctx.obj.use_json = use_json
    ctx.obj.dict_id = dict_id


@cli.command()
@click.argument('query')
@click.option('--mode', '-m', type=click.Choice(['normal', 'reverse']), default='normal',
              help='搜尋模式：normal（詞頭/粵拼）或 reverse（釋義反查）')
@click.option('--limit', '-l', type=int, default=50, help='最多結果數')
@click.option('--compact', '-c', is_flag=True, help='簡潔格式')
@click.pass_context
def search(ctx, query, mode, limit, compact):
    """搜尋詞條（詞頭、粵拼或釋義）。"""
    client = create_client(ctx.obj.site_url, ctx.obj.data_dir)
    dict_id = ctx.obj.dict_id
    use_json = ctx.obj.use_json
    
    response = client.search(query, mode=mode, dict_id=dict_id, limit=limit)
    
    if use_json:
        output_result(response, use_json=True)
    else:
        output_result(format_search_results(response, compact=compact))


@cli.command('entry')
@click.argument('entry_id')
@click.pass_context
def get_entry(ctx, entry_id):
    """用 ID 搵詞條。"""
    client = create_client(ctx.obj.site_url, ctx.obj.data_dir)
    use_json = ctx.obj.use_json
    
    entry = client.get_entry(entry_id)
    
    if entry is None:
        click.echo(f"搵唔到詞條：{entry_id}", err=True)
        sys.exit(1)
    
    if use_json:
        output_result(entry, use_json=True)
    else:
        output_result(format_entry(entry))


@cli.command()
@click.argument('headword')
@click.pass_context
def word(ctx, headword):
    """搵某個詞頭嘅所有詞條。"""
    client = create_client(ctx.obj.site_url, ctx.obj.data_dir)
    dict_id = ctx.obj.dict_id
    use_json = ctx.obj.use_json
    
    entries = client.get_word(headword, dict_id=dict_id)
    
    if not entries:
        click.echo(f"搵唔到詞條：{headword}", err=True)
        sys.exit(1)
    
    if use_json:
        output_result(entries, use_json=True)
    else:
        for i, entry in enumerate(entries):
            if i > 0:
                click.echo("\n" + "─" * 40 + "\n")
            output_result(format_entry(entry))


@cli.group()
def dict():
    """列出詞典或顯示詞典資訊。"""
    pass


@dict.command('list')
@click.pass_context
def dict_list(ctx):
    """列出所有詞典。"""
    client = create_client(ctx.obj.site_url, ctx.obj.data_dir)
    use_json = ctx.obj.use_json
    
    dictionaries = client.get_dictionaries()
    
    if use_json:
        output_result([{'id': d.id, 'name': d.get_localized_name(), 'entries_count': d.entries_count} for d in dictionaries], use_json=True)
    else:
        output_result(format_dictionary_list(dictionaries))


@dict.command('info')
@click.argument('dict_id')
@click.pass_context
def dict_info(ctx, dict_id):
    """顯示詞典資訊。"""
    client = create_client(ctx.obj.site_url, ctx.obj.data_dir)
    use_json = ctx.obj.use_json
    
    info = client.get_dictionary_info(dict_id)
    
    if info is None:
        click.echo(f"搵唔到詞典：{dict_id}", err=True)
        sys.exit(1)
    
    if use_json:
        output_result({'id': info.id, 'name': info.get_localized_name(), 'entries_count': info.entries_count}, use_json=True)
    else:
        output_result(format_dictionary_info(info))


@cli.command()
@click.argument('query')
@click.option('--limit', '-l', type=int, default=10, help='最多建議數')
@click.pass_context
def suggest(ctx, query, limit):
    """詞頭建議（自動完成）。"""
    client = create_client(ctx.obj.site_url, ctx.obj.data_dir)
    use_json = ctx.obj.use_json
    
    suggestions = client.get_suggestions(query, limit=limit)
    
    if use_json:
        output_result(suggestions, use_json=True)
    else:
        output_result(format_suggestions(suggestions, query))


@cli.command()
@click.option('--count', '-c', type=int, default=5, help='隨機詞條數量')
@click.pass_context
def random(ctx, count):
    """隨機詞條。"""
    client = create_client(ctx.obj.site_url, ctx.obj.data_dir)
    dict_id = ctx.obj.dict_id
    use_json = ctx.obj.use_json
    
    entries = client.get_random(count=count, dict_id=dict_id)
    
    if use_json:
        output_result(entries, use_json=True)
    else:
        for i, entry in enumerate(entries):
            if i > 0:
                click.echo("\n" + "─" * 40 + "\n")
            output_result(format_entry(entry))


@cli.command()
@click.option('--dict', '-D', 'dict_id', help='篩選指定詞典')
@click.option('--initial', '-i', help='粵拼聲母 (a-z)')
@click.option('--page', '-p', type=int, default=1, help='頁碼')
@click.option('--limit', '-l', type=int, default=50, help='每頁結果數')
@click.pass_context
def browse(ctx, dict_id, initial, page, limit):
    """按粵拼聲母瀏覽詞條。"""
    client = create_client(ctx.obj.site_url, ctx.obj.data_dir)
    use_json = ctx.obj.use_json
    
    effective_dict_id = dict_id or ctx.obj.dict_id
    
    scope = 'jyutping_initial' if initial else 'all'
    response = client.browse(scope=scope, page=page, limit=limit, dict_id=effective_dict_id, initial=initial)
    
    total_pages = (response.total + limit - 1) // limit
    
    if use_json:
        output_result(response, use_json=True)
    else:
        output_result(format_browse_results(response, page, total_pages))


@cli.command()
@click.pass_context
def repl(ctx):
    """啟動互動模式。"""
    client = create_client(ctx.obj.site_url, ctx.obj.data_dir)
    use_json = ctx.obj.use_json
    dict_id = ctx.obj.dict_id
    
    click.echo("\033[1;33m粵語辭叢 REPL\033[0m - 互動查詢模式")
    click.echo("輸入 'help' 查看命令，'quit' 退出")
    click.echo()
    
    current_dict = dict_id
    
    while True:
        try:
            prompt = f"\033[36m[{current_dict or '全部'}]\033[0m > " if current_dict else "> "
            line = input(prompt).strip()
        except (EOFError, KeyboardInterrupt):
            click.echo("\n再見！")
            break
        
        if not line:
            continue
        
        parts = line.split(maxsplit=1)
        cmd = parts[0].lower()
        args = parts[1] if len(parts) > 1 else ""
        
        if cmd in ('quit', 'exit', 'q'):
            click.echo("再見！")
            break
        elif cmd == 'help':
            click.echo("""
命令：
  <query>        搜尋詞條
  /<jyutping>    用粵拼搜尋
  \\<def>         反查釋義
  id <entry_id>  用 ID 搵詞條
  dict [id]      列出詞典或切換詞典
  random [n]     隨機詞條
  help           顯示幫助
  quit           退出
""")
        elif cmd.startswith('/'):
            jyutping = cmd[1:] + (' ' + args if args else '')
            response = client.search(jyutping, mode='normal', dict_id=current_dict)
            for r in response.results[:5]:
                click.echo(format_entry(r.entry))
                click.echo()
        elif cmd.startswith('\\'):
            definition = cmd[1:] + (' ' + args if args else '')
            response = client.search(definition, mode='reverse', dict_id=current_dict)
            for r in response.results[:5]:
                click.echo(format_entry(r.entry))
                click.echo()
        elif cmd == 'id' and args:
            entry = client.get_entry(args)
            if entry:
                click.echo(format_entry(entry))
            else:
                click.echo(f"搵唔到：{args}")
        elif cmd == 'dict':
            if args:
                current_dict = args if args != 'all' else None
                click.echo(f"已切換到：{current_dict or '全部詞典'}")
            else:
                for d in client.get_dictionaries():
                    marker = " *" if d.id == current_dict else ""
                    click.echo(f"  \033[1m{d.id}\033[0m ({d.entries_count:,} 詞條){marker}")
        elif cmd == 'random':
            count = int(args) if args else 5
            for i, e in enumerate(client.get_random(count, current_dict)):
                if i > 0:
                    click.echo("─" * 40)
                click.echo(format_entry(e))
                click.echo()
        else:
            query = line
            response = client.search(query, mode='normal', dict_id=current_dict)
            for r in response.results[:5]:
                click.echo(format_entry(r.entry))
                click.echo()


if __name__ == '__main__':
    cli()
