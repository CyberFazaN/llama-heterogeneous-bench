"""Print a b13115 placement command for inspection. Never starts a server."""
import argparse
import shlex

from report import load


def command(r, assets, cuda, radeon):
    devices = {'rtx4060': cuda, 'rx6900xt': radeon}

    def file(role):
        key = r['assets'][role]
        return f"models/{r['model']}/{assets[key]['name']}"

    a, b = r['units']
    k, v = r['kv']
    cmd = ['env', 'CUDA_DEVICE_ORDER=PCI_BUS_ID', 'GGML_VK_DISABLE_HOST_VISIBLE_VIDMEM=1',
           'llama-server', '--offline', '-m', file('target'), '--host', '127.0.0.1',
           '-c', r['context'], '-np', 1, '-t', 6, '-b', 512, '-ub', 128, '-fa', 'on',
           '-ctk', k, '-ctv', v, '-ngl', 'all', '--fit', 'off', '--cache-ram', 0,
           '--no-context-shift', '-lv', 4, '-dev', f'{cuda},{radeon}', '-sm', 'layer',
           '--jinja', '-ts', f'{2*a-1},{2*b+1}', '--load-mode', 'dio']
    if r['threads_batch']:
        cmd += ['-tb', r['threads_batch']]
    if r['load'].get('lazy'):
        cmd += ['--lazy-mode', 'on']
    overrides = []
    if r['cpu_experts']:
        ids = '|'.join(map(str, r['cpu_experts']))
        overrides.append(rf'^blk\.({ids})\.ffn_(up|down|gate_up|gate)_(ch)?exps\.weight$=CPU')
    if r['pin_output']:
        overrides.append(rf'^output\.weight$={radeon}')
    if overrides:
        cmd += ['--override-tensor', ','.join(overrides)]
    if r['vision']:
        cmd += ['--mmproj', file('projector'), '--mmproj-device', devices[r['vision']['device']]]
    else:
        cmd += ['--no-mmproj']
    s = r['spec']
    if s:
        cmd += ['--spec-type', s['type'], '--spec-draft-n-max', s['n_max'],
                '-ctkd', s['kv'][0], '-ctvd', s['kv'][1]]
        if 'device' in s:
            cmd += ['-md', file('drafter'), '-devd', devices[s['device']], '-ngld', 'all']
    else:
        cmd += ['--spec-type', 'none']
    return shlex.join(map(str, cmd))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('id', help='unique qualified ID prefix')
    parser.add_argument('--cuda', default='CUDA0')
    parser.add_argument('--radeon', default='Vulkan2')
    args = parser.parse_args()
    matches = [r for r in load('qualified') if r['config_id'].startswith(args.id)]
    if len(matches) != 1:
        parser.error('expected one matching qualified configuration')
    print(command(matches[0], load('assets'), args.cuda, args.radeon))
