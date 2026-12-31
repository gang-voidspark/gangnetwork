"""Generate the one stable iPhone subscription from the rule center."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
GROUPS = [
    ('02-allow', '白名单（强制直连）', 'DIRECT'),
    ('03-ads', '广告拦截', 'REJECT'),
    ('04-tracking', '追踪拦截', 'REJECT'),
    ('05-direct', '国内直连', 'DIRECT'),
    ('06-proxy', '代理访问', 'PROXY'),
]

def build(folder):
    dns = (folder / '01-dns.conf').read_text(encoding='utf8').strip()
    keys = ['dns-server', 'fallback-dns-server', 'direct-dns-server',
            'proxy-dns-server', 'dns-direct-system', 'dns-direct-fallback-proxy']
    settings = [s.strip() for s in dns.splitlines() if s.strip() and not s.strip().startswith('#')]
    if [s.partition('=')[0].strip() for s in settings] != keys or any(
            not s.partition('=')[2].strip() for s in settings):
        raise ValueError('检查 DNS 配置项与顺序')
    if settings[-1].partition('=')[2].strip() != 'false':
        raise ValueError('直连解析失败时禁止回退代理，请将 dns-direct-fallback-proxy 设为 false')
    seen = {}
    sections = []
    for file, title, policy in GROUPS:
        body = (folder / (file+'.list')).read_text(encoding='utf8').strip()
        count = 0
        for n, line in enumerate(body.splitlines(), 1):
            if not line.strip() or line.startswith('#'):
                continue
            loc = f'{file}:{n}'
            kind, host, action = line.split(',')
            labels = host.split('.')
            if (kind not in ('DOMAIN','DOMAIN-SUFFIX') or action != policy
                    or len(host)>253 or len(labels)<2 or labels[-1].isdigit()
                    or any(not re.fullmatch(r'[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?', x)
                           for x in labels)):
                raise ValueError(f'{loc} 域名或策略无效')
            if host in seen:
                raise ValueError(f'{loc} 与 {seen[host][1]} 重复或冲突')
            for i in range(1, len(labels)):
                parent = seen.get('.'.join(labels[i:]))
                if parent and parent[0]=='DOMAIN-SUFFIX':
                    raise ValueError(f'{loc} 会被前面的 {parent[1]} 覆盖')
            seen[host] = (kind, loc)
            count += 1
        if count:
            sections.append(f'# ── {file[:2]}  {title} · {policy} · {count} 条 ──\n\n{body}')
        else:
            sections.append(f'# ── {file[:2]}  {title} · 暂无规则 ──')
    if not seen:
        raise ValueError('拒绝发布空规则')
    return ('#!name=Home Network Rules · V4\n'
            f'#!desc=规则中心 · {len(seen)} 条规则。保留 Tailscale-LAN 和原去广告模块，停用旧版 DNS 模块。\n\n'
            '[General]\n'+dns+'\n\n[Rule]\n'
            '# 按顺序匹配，白名单优先，其次拦截，再按服务分流。\n'
            '# DOMAIN 仅匹配本域，DOMAIN-SUFFIX 同时匹配子域。\n\n'
            +'\n\n'.join(sections)+'\n')

if __name__ == '__main__':
    result = build(ROOT/'rules')
    (ROOT/'Home-V4.sgmodule').write_bytes(result.encode())
