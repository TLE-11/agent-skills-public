#!/usr/bin/env python3
"""获取远端目标分支并核验交付范围；不修改工作区、提交历史或推送。"""
import argparse
import os
import re
import subprocess
import sys


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', default='.', help='待检查的工作区')
    parser.add_argument('--remote', default='origin', help='目标仓库的已配置远端')
    parser.add_argument('--target', help='目标分支名，省略时查询远端默认分支')
    parser.add_argument('--before', help='纯历史整理前的提交；不用于 rebase 或业务修改')
    parser.add_argument('--allow-multiple', metavar='原因', help='已获确认的多提交例外')
    args = parser.parse_args()
    if args.allow_multiple is not None and not args.allow_multiple.strip():
        parser.error('多提交例外须说明已确认的原因')

    def git(*command, accepted=(0,)):
        result = subprocess.run(
            ['git', '-C', args.repo, *command], text=True,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            env={**os.environ, 'GIT_OPTIONAL_LOCKS': '0'},
        )
        if result.returncode not in accepted:
            raise RuntimeError(result.stderr.strip() or f'Git 命令失败：{command[0]}')
        return result

    def commit(ref):
        return git('rev-parse', '--verify', '--end-of-options', ref + '^{commit}').stdout.strip()

    try:
        root = git('rev-parse', '--show-toplevel').stdout.strip()
        if args.remote not in git('remote').stdout.splitlines():
            raise ValueError('目标远端未配置')
        if args.target is None:
            refs = git('ls-remote', '--symref', '--', args.remote, 'HEAD').stdout
            match = re.search(r'^ref: refs/heads/([^\t\n]+)\tHEAD$', refs, re.MULTILINE)
            if not match:
                raise ValueError('无法识别远端默认分支，请用 --target 指定实际目标分支')
            args.target = match.group(1)
        git('check-ref-format', f'refs/heads/{args.target}')
        target_ref = f'refs/remotes/{args.remote}/{args.target}'
        git('check-ref-format', target_ref)
        git('fetch', '--no-tags', '--no-recurse-submodules', '--', args.remote,
            f'+refs/heads/{args.target}:{target_ref}')
        head, base = commit('HEAD'), commit(target_ref)
        before = commit(args.before) if args.before else None
        branch = git('symbolic-ref', '--quiet', '--short', 'HEAD', accepted=(0, 1)).stdout.strip()
        status = git('status', '--short', '--untracked-files=all').stdout.rstrip()
        print(f'仓库：{root}\n分支：{branch or "DETACHED HEAD"}\nHEAD：{head}\n远端目标：{args.remote}/{args.target} ({base})')
        print('工作区：\n' + status if status else '工作区：干净')
        if status:
            print('注意：未提交文件不在本次已提交范围检查中，须核对是否遗漏或属于其他任务。')
        if not branch:
            print('注意：当前为 detached HEAD，须人工确认推送目标。')

        failures = []
        contains = git('merge-base', '--is-ancestor', base, head, accepted=(0, 1)).returncode == 0
        print('基线包含关系：' + ('通过' if contains else '失败'))
        if not contains:
            failures.append('HEAD 未包含本次获取的目标分支；先同步并验证')
        count = int(git('rev-list', '--count', f'{base}..{head}').stdout)
        print(f'相对远端目标的提交数：{count}')
        if count == 0 or (count != 1 and not args.allow_multiple):
            failures.append('预期一个需求提交；已确认的多提交例外须显式说明')
        if args.allow_multiple:
            print(f'多提交例外：{args.allow_multiple}')

        checked = git('diff', '--no-ext-diff', '--no-textconv', '--check', base, head, '--', accepted=(0, 2))
        print('已提交 diff 格式：' + ('通过' if checked.returncode == 0 else '失败'))
        if checked.returncode:
            failures.append('已提交 diff 存在格式问题')
            print(checked.stdout.rstrip())
        if before:
            same = git('rev-parse', before + '^{tree}').stdout == git('rev-parse', head + '^{tree}').stdout
            print('纯历史整理前后文件树：' + ('一致' if same else '不同'))
            if not same:
                failures.append('纯历史整理改变了文件树，请核对差异')
        else:
            print('文件树对比：未指定 --before，未检查')
        for failure in failures:
            print('失败：' + failure)
        print('基线为本次 fetch 的目标版本；目标选择、授权、需求范围及业务验证仍须核实。')
        return 1 if failures else 0
    except (OSError, RuntimeError, ValueError) as error:
        print(f'检查受阻：{error}', file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main())
