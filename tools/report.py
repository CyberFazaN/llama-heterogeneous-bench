"""Check the frozen b13115 dataset and regenerate public tables and curves."""
import argparse
import csv
import io
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FAMILIES = {'qwen4': 'Qwen4-35B-A3B', 'cyber-tiel-35b-a3b': 'Cyber Tiel Coder 35B-A3B',
            'qwen3.8-27b': 'Qwen3.8-27B', 'inkling-2-mini': 'Inkling 2 Mini'}


def load(name):
    return json.loads((ROOT / f'data/{name}.json').read_text())


def verify(row, full):
    n = row['context']
    assert n % 256 == 0 and n <= row['native_context']
    depths = {'initial': 8192}
    if full:
        if n >= 65536:
            depths['quarter'] = n // 4
        percent = next(p for k, p in [(160, 95), (128, 94), (96, 92), (64, 90), (0, 85)] if n >= k*1024)
        depths.update(mid=n//2, three_quarters=3*n//4, near=min(n-4096, n*percent//100))
        assert {'earlier-key-selection', 'numeric-list', 'recent-code-branch'} <= set(row['checks'])
    else:
        assert n in (327680, 393216, 458752, 524288) and min(row['min_free_ready'].values()) >= 512
    assert [(p['label'], p['occupied']) for p in row['points']] == list(depths.items())
    assert min(row['min_free'].values()) >= 400 and row['max_active_gap']['rx6900xt'] == 0
    assert row['peak_mandatory_mib'] <= 16128 and row['min_available_mib'] >= 16384
    assert row['pipeline'] != row['pin_output']
    assert bool(row['vision']) == ('vision' in row['feature'])
    assert bool(row['spec']) == ('spec' in row['feature'])
    if row['validation'] == 'chat-final-v2':
        assert 'reset' in row['checks']
        if row['vision']:
            assert {'vision-red', 'vision-blue'} <= set(row['checks'])
    for p in row['points']:
        assert p['generation_end'] == p['occupied'] + 768 <= n
        assert p['local_pp'] == 512000 / p['prompt_ms'] > 0
        assert p['tg'] == 256000 / p['generation_ms'] > 0
        d = p['drafts']
        assert bool(d) == bool(row['spec'])
        if d:
            assert 0 <= d['accepted'] <= d['proposed'] and d['fraction'] == d['accepted']/d['proposed']
    if row['spec']:
        assert sum(p['drafts']['accepted'] for p in row['points']) > 0


def table(title, rows, full):
    intro = ('Qualified curves. Rates are local PP / TG in tokens/s at 75% and near capacity. '
             'Depth precedes the final 512 + 256 pair. A star marks a separately measured alternative.'
             if full else 'Initial probes only. All started at 8,192 and ended at 8,960. No deep rates or full qualification.')
    lines = [f'# {title} · b13115', '', intro, '',
             'Cuts and minimum free MiB use RTX / Radeon order. CPU lists routed block IDs. Host is peak mandatory MiB. '
             'K is F16 throughout. Spec means DSpark for Inkling and MTP elsewhere. '
             '[Method and file keys](../METHOD.md) · [Findings](../FINDINGS.md)', '']
    for model in sorted({r['model'] for r in rows}):
        group = [r for r in rows if r['model'] == model]
        lines += [f"## {model} · {group[0]['quant']}", '',
                  '| ID | Mode | V | Positions | Cut | CPU | Projector | Free | Host |' +
                  (' 75% | Near depth | Near PP / TG |' if full else ''),
                  '|' + '---|' * (12 if full else 9)]
        for r in sorted(group, key=lambda x: (x['feature'], x['context'], x['kv'], x['alternative'])):
            free = r['min_free']
            cells = [r['config_id'][:8] + (' ★' if r['alternative'] else ''), r['feature'], r['kv'][1],
                     f"{r['context']:,}", ':'.join(map(str, r['units'])), ', '.join(map(str, r['cpu_experts'])) or '–',
                     (r['vision'] or {}).get('device', '–'), f"{free['rtx4060']:.0f}/{free['rx6900xt']:.0f}",
                     f"{r['peak_mandatory_mib']:.0f}"]
            if full:
                a, b = r['points'][-2:]
                cells += [rates(a), f"{b['occupied']:,}", rates(b)]
            lines.append('| ' + ' | '.join(cells) + ' |')
        lines.append('')
    return '\n'.join(lines)


def rates(p):
    return f"{p['local_pp']:.2f} / {p['tg']:.2f}"


def export(rows):
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator='\n')
    writer.writerow('id model quant feature k v allocated cut cpu_blocks projector alternative checkpoint occupied end pp_ms tg_ms local_pp tg proposed accepted'.split())
    for r in rows:
        for p in r['points']:
            d = p['drafts'] or {}
            writer.writerow([r['config_id'], r['model'], r['quant'], r['feature'], *r['kv'], r['context'],
                             '/'.join(map(str, r['units'])), ' '.join(map(str, r['cpu_experts'])),
                             (r['vision'] or {}).get('device'), r['alternative'], p['label'], p['occupied'],
                             p['generation_end'], p['prompt_ms'], p['generation_ms'], p['local_pp'], p['tg'],
                             d.get('proposed'), d.get('accepted')])
    return buf.getvalue()


def chart(rows):
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 375" font-family="sans-serif" font-size="15" fill="#192943">',
           '<rect width="100%" height="100%" rx="12" fill="#f7fafc"/>',
           '<text x="30" y="34" font-size="20" font-weight="bold">Cyber Tiel Coder · UD-IQ4_XS · 256K F16</text>']
    for offset, metric, limit, title in [(65, 'local_pp', 900, 'Local prompt processing'), (535, 'tg', 100, 'Token generation')]:
        svg.append(f'<text x="{offset}" y="83">{title} · tokens/s</text>')
        for i in range(6):
            y = 300 - i*40
            svg += [f'<path d="M{offset} {y}h390" stroke="#cfdae5"/>',
                    f'<text x="{offset-9}" y="{y+5}" text-anchor="end">{limit*i//5}</text>']
        for k in range(0, 257, 64):
            svg.append(f'<text x="{offset+k*390/256}" y="324" text-anchor="middle">{k}K</text>')
        for prefix, color, label, left in [('c4dfa074', '#126e83', 'Text · 13:29', 605), ('93462aa2', '#b34021', 'MTP · 14:28', 765)]:
            row = next(r for r in rows if r['config_id'].startswith(prefix))
            if metric == 'tg':
                svg.append(f'<circle cx="{left}" cy="28" r="5" fill="{color}"/><text x="{left+12}" y="34">{label}</text>')
            coords = []
            for p in row['points']:
                x = offset + 390*p['occupied']/262144
                y = 300 - 200*p[metric]/limit
                coords.append(f'{x:.2f},{y:.2f}')
                svg.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="5" fill="{color}"><title>{p["occupied"]:,} · {p[metric]:.2f}</title></circle>')
            svg.append(f'<polyline points="{" ".join(coords)}" fill="none" stroke="{color}" stroke-width="2.5"/>')
    svg += ['<text x="480" y="357" text-anchor="middle">Occupied positions before probe · K = 1,024</text>', '</svg>']
    return '\n'.join(svg) + '\n'


def capacity(rows):
    models = [('inkling-atomicchat-iq4-xs', 'Inkling · AtomicChat AD-IQ4_XS'),
              ('qwen-unsloth-iq4-xs', 'Qwen3.8 · Unsloth UD-IQ4_XS'),
              ('qwen4-unsloth-iq4-xs', 'Qwen4 · Unsloth UD-IQ4_XS'),
              ('cyber-tiel-q4-k-xl', 'Cyber Tiel · UD-Q4_K_XL')]
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 362" font-family="sans-serif" font-size="16" fill="#192943">',
           '<rect width="100%" height="100%" rx="12" fill="#f7fafc"/>',
           '<text x="24" y="35" font-size="20" font-weight="bold">Qualified text allocations · no CPU experts</text>',
           '<text x="24" y="61">Positions reserved per slot · speculation off</text>']
    for i, (v, name, color) in enumerate([('f16', 'F16 / F16', '#126e83'), ('q8_0', 'F16 / Q8_0', '#994421')]):
        x = 605 + 150*i
        svg.append(f'<rect x="{x}" y="29" width="20" height="14" fill="{color}"/><text x="{x+28}" y="42">{name}</text>')
        for j, (model, label) in enumerate(models):
            r, = [r for r in rows if r['model'] == model and r['feature'] == 'text'
                  and not r['cpu_experts'] and r['kv'] == ['f16', v]]
            n = r['context']
            y = 87 + j*68 + i*24
            if i == 0:
                svg.append(f'<text x="24" y="{y+27}">{label}</text>')
            width = n/384
            svg.append(f'<rect x="295" y="{y}" width="{width:.2f}" height="18" rx="3" fill="{color}"/>')
            svg.append(f'<text x="{304+width:.2f}" y="{y+15}">{n:,}</text>')
    return '\n'.join(svg + ['</svg>']) + '\n'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='fail on stale generated files')
    args = parser.parse_args()
    if not __debug__:
        raise SystemExit('Run without -O to enable validation')
    q, pre = load('qualified'), load('preliminary')
    rows = q + pre
    assert (len(q), len(pre), sum(len(r['points']) for r in q)) == (226, 93, 1127)
    assert len({r['config_id'][:8] for r in rows}) == len({r['receipt_sha256'] for r in rows}) == len(rows)
    assert {v for r in rows for v in r['assets'].values()} == set(load('assets'))
    for full, group in [(True, q), (False, pre)]:
        for r in group:
            verify(r, full)
    controls = load('controls')
    assert len(controls) == 7
    for c in controls:
        if c['kind'] == 'screen':
            assert not c['passed'] and c['ready_mib']['rtx4060'] < 512 and not c['pairs']
            continue
        assert c['passed'] and c['context'] in (32768, 98304) and c['units'] == [13, 29]
        expected = [8192, 16384, 24576, 27852] if c['context'] == 32768 else [8192, 24576, 49152, 73728, 90439]
        assert [p['before_probe'] for p in c['pairs']] == expected
        for p in c['pairs']:
            assert p['local_pp'] == 512000 / p['prompt_ms']
            assert p['tg'] == 256000 / p['generation_ms']
    outputs = {'results/preliminary.md': table('Qwen4 capacity probes', pre, False),
               'results/depth.svg': chart(q), 'results/capacity.svg': capacity(q), 'data/checkpoints.csv': export(q)}
    for family, title in FAMILIES.items():
        outputs[f'results/{family}.md'] = table(title, [r for r in q if r['family'] == family], True)
    for path, content in outputs.items():
        if args.check:
            if (ROOT / path).read_text() != content:
                raise SystemExit(f'Stale output: {path}')
        else:
            (ROOT / path).write_text(content)
    print('Verified 226 full curves, 1,127 pairs and 93 separate initial probes.')


if __name__ == '__main__':
    main()
