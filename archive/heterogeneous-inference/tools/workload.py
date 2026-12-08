"""Corpus construction and request protocol for Unified Context Benchmark v1."""

import base64
import hashlib
import random
import subprocess
import time

from policy import CONTINUATION, LOCAL_PROBE, METHOD, SCHEMA, summarize_build, validate_pair


CORPUS_REVISION = '51b2562cd0db941d14dd58b39ccdd84c3ecd1086'
CORPUS_FILES = ('README.md', 'docs/build.md', 'docs/multimodal.md', 'tools/server/README.md',
                'src/llama-context.cpp', 'src/llama-model.cpp', 'ggml/src/ggml.c', 'tools/server/server-context.cpp')
SEED = 731
CUE = '\n\nUsing the preceding reference material, write a practical explanation with examples for a new contributor.\n'
INKLING_SEED_TEXT = '\n\nReference material:'


def corpus(repo):
    sources, chunks = {}, []
    for path in CORPUS_FILES:
        text = subprocess.check_output(['git', '-C', str(repo), 'show', f'{CORPUS_REVISION}:{path}'])
        sources[path] = hashlib.sha256(text).hexdigest()
        lines = text.decode().splitlines(keepends=True)
        chunks.extend(''.join(lines[i:i + 80]) for i in range(0, len(lines), 80))
    random.Random(SEED).shuffle(chunks)
    text = '\n\n'.join(chunks)
    return text, dict(revision=CORPUS_REVISION, license='MIT', files=sources, seed=SEED,
                      corpus_sha256=hashlib.sha256(text.encode()).hexdigest(), cue=CUE)


def vision_prefixes(request, tokens, depths, origin, seed_text=''):
    """Render exact text-token cuts without retokenizing any earlier cut."""
    def tokenize(text):
        return request('/tokenize', {'content': text, 'add_special': False})['response']['tokens']

    def detokenize(ids):
        return request('/detokenize', {'tokens': ids})['response']['content']

    rendered = {}
    prior_text, prior_ids = seed_text, tokenize(seed_text) if seed_text else []
    seed_length = len(prior_ids)
    for depth in depths:
        length = seed_length + depth - origin
        text = seed_text + detokenize(tokens[:depth - origin])
        ids = tokenize(text)
        if not text.startswith(prior_text) or len(ids) != length or ids[:len(prior_ids)] != prior_ids:
            # A media request only accepts strings. Prevent a merge across a
            # checkpoint by editing the head of the new segment, never the
            # already committed suffix or the task cue at its end.
            segment = tokens[len(prior_ids) - seed_length:depth - origin]
            for bridge in (' ', '\n', '\n\n', '. ', '; ', ': ', ' | ', '\n---\n', ' Note: '):
                candidate = None
                for skip in (0, 1, 2, 3, 4, 5, 6, 7, 8):
                    candidate = prior_text + bridge + detokenize(segment[skip:])
                    check = tokenize(candidate)
                    if len(check) == length and check[:len(prior_ids)] == prior_ids:
                        text, ids = candidate, check
                        break
                    candidate = None
                if candidate is not None:
                    break
            else:
                raise ValueError(f'Could not render a stable, exact vision prefix at {depth} positions')
        rendered[depth] = text
        prior_text, prior_ids = text, ids
    return rendered


def measure_curve(profile, text, workload, request, phase, result, cooldown_ns, logfile, images=()):
    """Collect native timings and verify context and completion boundaries."""
    result.update(method=METHOD, schema_version=SCHEMA, profile_id=profile['profile_id'],
                  configuration_sha256=profile['configuration_sha256'], workload=workload,
                  allocated=profile['allocated'], reserve=profile['reserve'], checkpoints={},
                  build_operations=[])
    phase[0] = 'unified-tokenize'
    tokens = request('/tokenize', {'content': text, 'add_special': not images})['response']['tokens']
    cue = request('/tokenize', {'content': CUE, 'add_special': False})['response']['tokens']
    last = 0
    receipt = result['checkpoints']
    operations = result['build_operations']
    points = profile['checkpoints']

    def timed(name, route, payload):
        if result['requests']:
            phase[0] = 'cooldown'
            end = next(reversed(result['requests'].values()))['end_ns']
            while (delay := end + cooldown_ns - time.monotonic_ns()) > 0:
                time.sleep(delay / 1e9)
        phase[0] = name
        offset = logfile.stat().st_size
        start_ns = time.monotonic_ns()
        try:
            sample = request(route, payload)
        except Exception:
            result['failed_request'] = dict(phase=name, start_ns=start_ns, end_ns=time.monotonic_ns(),
                                            server_log_bytes=[offset, logfile.stat().st_size])
            raise
        end_ns = time.monotonic_ns()
        phase[0] = 'unified-between-requests'
        end_offset = logfile.stat().st_size
        with logfile.open('rb') as log:
            log.seek(offset)
            events = [line.decode(errors='replace').rstrip() for line in iter(log.readline, b'')
                      if b'launching slot : {' not in line
                      and any(event in line for event in (b'| restored context checkpoint', b'| forcing full prompt re-processing',
                                                          b'| encoding mtmd batch', b'| encoding image slice'))]
        result['requests'][name] = sample | {'start_ns': start_ns, 'end_ns': end_ns,
                                             'server_log_bytes': [offset, end_offset], 'cache_media_events': events}
        if name.startswith(('unified-local-', 'unified-build-')) and events:
            raise ValueError(f'{name} mixed cache restoration or media encoding into timed PP')
        return sample['response']

    def complete(name, prompt, n, cache, expected=None):
        response = timed(name, '/completion', dict(prompt=prompt, id_slot=0, cache_prompt=cache, n_predict=n,
            temperature=0, seed=SEED, ignore_eos=True, return_tokens=True,
            response_fields=['id_slot', 'tokens', 'tokens_evaluated', 'timings', 'truncated', 'stop_type']))
        if response.get('id_slot') != 0 or (expected is not None and response.get('tokens_evaluated') != expected):
            raise ValueError('Completion did not use the specified slot and tokenized prefix')
        return response

    if images:
        marker = request('/props')['response']['media_marker']
        image, other = (base64.b64encode(blob).decode() for blob in images)
        # Inkling's projector has no closing text marker for the pinned
        # server's final logits. Keep the seed text in every later prefix.
        seed_text = INKLING_SEED_TEXT if profile['model_id'].startswith('inkling-') else ''
        seed = complete('unified-image-seed', {'prompt_string': marker + seed_text, 'multimodal_data': [image]}, 0, False)
        timing = seed['timings']
        events = result['requests']['unified-image-seed']['cache_media_events']
        if (timing['cache_n'] or timing['prompt_n'] <= 0 or timing['predicted_n'] > 1 or seed['truncated']
                or (seed_text and seed['tokens_evaluated'] != timing['prompt_n'])
                or not any('encoding' in line for line in events)):
            raise ValueError('Cold multimodal seed did not populate the slot as expected')
        last = timing['prompt_n']
        result['multimodal_seed'] = dict(positions=last, sha256=hashlib.sha256(images[0]).hexdigest(),
                                        request='unified-image-seed', pp_class='mixed-media-seed')
        if seed_text:
            result['multimodal_seed']['trailing_text'] = seed_text

    origin = last

    def prompt_for(depth):
        prefix = tokens[:depth - origin]
        if not images:
            return prefix
        return {'prompt_string': marker + rendered[depth], 'multimodal_data': [image]}

    final = next(reversed(points))
    if points[final] is not None and profile['allocated'] > 262144:
        corpus_positions = len(tokens)
        required = points[final] + LOCAL_PROBE - origin
        if tokens and len(tokens) < required:
            repeat, tail = divmod(required, len(tokens))
            tokens = tokens * repeat + tokens[:tail]
        result['extended_token_stream'] = dict(corpus_positions=corpus_positions,
                                               text_positions=len(tokens), origin=origin)
    if (points[final] is None or len(tokens) + origin < points[final] + LOCAL_PROBE
            or not 0 < len(cue) < LOCAL_PROBE or origin >= points['initial']):
        raise ValueError('Canonical workload cannot fill all requested points')
    # Place the same task cue at the end of every fixed-length local probe.
    for depth in points.values():
        end = depth + LOCAL_PROBE - origin
        tokens[end - len(cue):end] = cue
    if images:
        phase[0] = 'unified-tokenize'
        boundaries = sorted(depth + offset for depth in points.values() for offset in (0, LOCAL_PROBE))
        rendered = vision_prefixes(request, tokens, boundaries, origin, seed_text)
        result['vision_prefix_sha256'] = {depth: hashlib.sha256(text.encode()).hexdigest()
                                          for depth, text in rendered.items()}

    previous_depth = origin
    interval_start = 0
    for label, depth in points.items():
        name = f'unified-build-{label}'
        # The pinned completion path may sample one next token for logits even
        # with n_predict=0. No generation time enters the buildup measurement.
        response = complete(name, prompt_for(depth), 0, last > 0, depth)
        timing = response['timings']
        if response.get('truncated') is not False or timing['predicted_n'] > 1:
            raise ValueError('Buildup unexpectedly truncated or generated a continuation')
        operations.append(dict(id=name, start=last, reused=timing['cache_n'], end=depth,
                               new_positions=timing['prompt_n'], prompt_ms=timing['prompt_ms']))
        interval = summarize_build(operations[interval_start:], previous_depth, depth)
        point = dict(occupied=depth, interval=interval, cumulative=summarize_build(operations, origin, depth))
        if label == 'initial':
            if not origin:
                point['cold_prefill'] = interval
            point['interval'] = None
        receipt[label] = point
        name = f'unified-local-{label}'
        response = complete(name, prompt_for(depth + LOCAL_PROBE), CONTINUATION, True, depth + LOCAL_PROBE)
        pair = validate_pair(response, depth, profile['allocated'], speculative=profile['spec'] != 'off')
        point.update(pair=pair, paired_request=name)
        if len(response['tokens']) != pair['generated']:
            raise ValueError('Generated token IDs differ from the measured count')
        interval_start = len(operations)
        previous_depth = depth
        last = pair['after_probe']
        if label != final:
            operations.append(dict(id=name, start=depth, reused=pair['before_probe'], end=last,
                                   new_positions=pair['newly_processed'], prompt_ms=pair['prompt_ms']))
            # A recurrent-state checkpoint can precede the branch by a few
            # tokens. Isolate any replay in this unmeasured cache repair so
            # that the next timed expansion counts only new positions.
            repair = complete(f'unified-cache-repair-{label}', prompt_for(last), 0, True, last)
            timing = repair['timings']
            if (repair.get('truncated') is not False or timing['predicted_n'] > 1
                    or not 0 < timing['prompt_n'] <= LOCAL_PROBE
                    or timing['cache_n'] + timing['prompt_n'] != last):
                raise ValueError('Cache repair did not recover the canonical prefix within the replay bound')
    if profile['spec'] != 'off' and not any(point['pair']['drafts']['accepted'] for point in receipt.values()):
        raise ValueError('Speculative decoding did not accept any drafts on the benchmark workload')

    def chat_control(name, text, expected, media=None):
        content = text if media is None else [
            {'type': 'image_url', 'image_url': {'url': 'data:image/png;base64,' + media}},
            {'type': 'text', 'text': text}]
        response = timed(name, '/v1/chat/completions', dict(model=profile['model_id'],
            messages=[{'role': 'user', 'content': content}], temperature=0, cache_prompt=False, max_tokens=96,
            chat_template_kwargs={'enable_thinking': False,
                                 'reasoning_effort': 'off' if profile.get('architecture') == 'qwen4exp' else 'none'}))
        choice = response['choices'][0]
        if choice['finish_reason'] != 'stop' or (choice['message'].get('content') or '').strip() != expected:
            raise ValueError(f'Incorrect validation response for {name}')

    if images:
        question = 'What color is the rectangle on the right? Print only the uppercase color.'
        chat_control('unified-vision-blue', question, 'BLUE', image)
        chat_control('unified-vision-red', question, 'RED', other)
    chat_control('unified-reset', 'Reply with exactly PONG and nothing else.', 'PONG')
    return True
