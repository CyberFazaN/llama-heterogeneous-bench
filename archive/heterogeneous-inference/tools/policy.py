"""Checkpoint and timing rules for Unified Context Benchmark v1."""

import math


METHOD = 'unified-context-v1'
SCHEMA = 1
INITIAL = 8192
LOCAL_PROBE = 512
CONTINUATION = 256
MIN_TAIL = 4096
NEAR_PCT = {32: 85, 64: 90, 96: 92, 128: 94, **dict.fromkeys(range(160, 513, 32), 95)}


def checkpoints(capacity, extra_tail=0):
    """Return the reserve and ordered (label, position) pairs for a capacity group."""
    if type(capacity) is not int or capacity % 1024 or capacity // 1024 not in NEAR_PCT:
        raise ValueError('Capacity has no standardized checkpoint policy')
    if type(extra_tail) is not int or extra_tail < 0:
        raise ValueError('Additional tail reserve must be a nonnegative position count')
    tail = max(MIN_TAIL, LOCAL_PROBE + CONTINUATION + extra_tail)
    near = min(capacity * NEAR_PCT[capacity // 1024] // 100, capacity - tail)
    points = [('initial', INITIAL)]
    if capacity // 4 != INITIAL:
        points.append(('quarter', capacity // 4))
    points.extend((('mid', capacity // 2), ('three_quarters', 3 * capacity // 4)))
    points.append(('near', near if near > points[-1][1] else None))
    return tail, points


def throughput(tokens, milliseconds):
    if type(tokens) is not int or tokens <= 0:
        raise ValueError('Expected a positive measured token count')
    if type(milliseconds) not in (int, float) or not math.isfinite(milliseconds) or milliseconds <= 0:
        raise ValueError('Expected a positive finite phase duration in milliseconds')
    return tokens * 1000 / milliseconds


def validate_pair(response, depth, capacity, *, speculative):
    """Check the native completion response for one local-PP / TG pair."""
    timing = response['timings']
    reused, processed, generated = (timing[k] for k in ('cache_n', 'prompt_n', 'predicted_n'))
    if type(reused) is not int or (reused, processed) != (depth, LOCAL_PROBE):
        raise ValueError('Local PP did not reuse the full checkpoint and evaluate exactly the probe')
    if type(generated) is not int:
        raise ValueError('Invalid continuation position count')
    start = reused + processed
    end = start + generated
    if (generated != CONTINUATION or response.get('stop_type') != 'limit'
            or response.get('truncated') is not False or end >= capacity):
        raise ValueError('Continuation did not finish at its prescribed length inside the slot')
    if speculative:
        # This engine omits both keys when it has not offered a draft.
        proposed, accepted = timing.get('draft_n', 0), timing.get('draft_n_accepted', 0)
        if ('draft_n' in timing) != ('draft_n_accepted' in timing):
            raise ValueError('Incomplete draft counters')
        if type(proposed) is not int or type(accepted) is not int or not 0 <= accepted <= proposed:
            raise ValueError('Invalid draft counters')
        drafts = dict(proposed=proposed, accepted=accepted, fraction=accepted / proposed if proposed else None)
    else:
        drafts = None
    return dict(before_probe=reused, after_probe=start, generation_end=end, newly_processed=processed,
                generated=generated, prompt_ms=timing['prompt_ms'], generation_ms=timing['predicted_ms'],
                local_pp=throughput(processed, timing['prompt_ms']), tg=throughput(generated, timing['predicted_ms']),
                stop_type=response['stop_type'], drafts=drafts)


def summarize_build(operations, start, end):
    """Summarize only ordered, unique, contiguous committed build spans."""
    position = start
    elapsed = []
    identifiers = set()
    for op in operations:
        tokens = op['new_positions']
        milliseconds = op['prompt_ms']
        throughput(tokens, milliseconds)
        if (op['id'] in identifiers or op['start'] != position or op['reused'] != position
                or op['end'] != position + tokens):
            raise ValueError('Build spans overlap, omit positions or include recomputation')
        identifiers.add(op['id'])
        position = op['end']
        elapsed.append(milliseconds)
    if position != end:
        raise ValueError('Build spans do not reach the declared checkpoint')
    total_ms = math.fsum(elapsed)
    return dict(start=start, end=end, newly_processed=end - start, prompt_ms=total_ms,
                pp=throughput(end - start, total_ms))
