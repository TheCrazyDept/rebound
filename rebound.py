"""Offline research audit of threshold-event counts on a fixed time grid."""
import argparse
import csv
from decimal import Decimal, InvalidOperation
from hashlib import sha256
import json
from pathlib import Path
import sys

from bounds import bounds, uncertain_blocks, witness_plan, _coalesce, _positive
from essential import essential
from restricted import restricted

VERSION = '0.1.0'
FIELDS = ['audit_id', 'start_second', 'stop_second', 'state']


def integer(s):
    if not s.isascii() or not s.isdecimal():
        raise ValueError('use unsigned whole seconds and lengths')
    return int(s)


def percent(s):
    try:
        x = Decimal(s)
    except InvalidOperation:
        raise ValueError('use decimal percentages') from None
    if not x.is_finite() or not 0 < x <= 100:
        raise ValueError('use percentages in (0,100] or mark missing explicitly')
    return x


def samples(rows, meta, threshold, step, start, until):
    """Accumulate only one timestamp at once. Conflicting valid duplicates abstain."""
    prev = value = None
    conflict = False
    for row in rows:
        if len(row) != 2:
            raise ValueError('expected exactly two columns')
        t = integer(row[0].strip())
        raw = row[1].strip()
        x = None if raw.lower() in ('', 'na', 'nan', '?') else percent(raw)
        if prev is None:
            meta['origin'] = t if start is None else start
            prev = meta['origin']
            if t < prev or (t-prev) % step:
                raise ValueError('first sample precedes start or is off grid')
            if t != prev:
                yield '?', (t-prev)//step
            prev = t
        elif t == prev:
            meta['duplicates'] += 1
        else:
            if t < prev or (t-prev) % step:
                raise ValueError('time reversed or off grid, check cadence and ordering')
            yield classify(value, conflict, threshold, meta), 1
            if t-prev > step:
                yield '?', (t-prev)//step - 1
            prev, value, conflict = t, None, False
        if x is not None:
            if value is not None and value != x:
                conflict = True
            value = x
    if prev is None:
        raise ValueError('empty recording')
    yield classify(value, conflict, threshold, meta), 1
    if until is not None:
        if until <= prev or (until-prev) % step:
            raise ValueError('exclusive stop must follow the final timestamp on grid')
        if until-prev > step:
            yield '?', (until-prev)//step - 1


def classify(value, conflict, threshold, meta):
    meta['conflicts'] += int(conflict)
    return '?' if conflict or value is None else ('L' if value < threshold else 'H')


def read(path, step=1, threshold='80', start=None, until=None):
    _positive(step)
    meta = dict(duplicates=0, conflicts=0, origin=0)
    with open(path, encoding='utf-8-sig', newline='') as f:
        rows = csv.reader(f, strict=True)
        header = next(rows, [])
        if header == ['state', 'units']:
            if until is not None or start is not None or threshold != '80':
                raise ValueError('preclassified runs use relative offsets and no threshold option')
            src = ((s.strip(), integer(n.strip())) for s, n in rows)
            meta['threshold'] = 'preclassified'
        elif header == ['second', 'spo2']:
            if start is not None and start < 0:
                raise ValueError('start must be non-negative')
            src = samples(rows, meta, percent(threshold), step, start, until)
            meta['threshold'] = str(threshold)
        else:
            raise ValueError('expected CSV header second,spo2 or state,units')
        data = list(_coalesce(src))
    if not data:
        raise ValueError('empty recording')
    return data, meta


def request_id(path, step, duration, recovery, meta):
    # Binds a response to the original bytes and analysis parameters. Not identity verification.
    h = sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(65536), b''):
            h.update(chunk)
    h.update(json.dumps([VERSION, step, duration, recovery, meta], sort_keys=True).encode())
    return h.hexdigest()


def restore(data, ranges, answers):
    """Require exactly the requested positions, returned as sorted binary runs."""
    out = []
    covered = []
    for x, y, state in answers:
        if state not in ('H', 'L', '?') or x < 0 or y <= x:
            raise ValueError('answer each requested interval with H, L or ?, subdivide if needed')
        if covered and x == covered[-1][1]:
            covered[-1] = (covered[-1][0], y)
        else:
            covered.append((x, y))
    if covered != ranges:
        raise ValueError('answer coverage differs from the exact request or is unordered')
    cursor = j = 0
    for state, n in data:
        stop = cursor+n
        while j < len(answers) and answers[j][0] < stop:
            x, y, fill = answers[j]
            if state != '?' or x < cursor or y > stop:
                raise ValueError('answers overlap known or previously answered units')
            if cursor < x:
                out.append(('?', x-cursor))
            out.append((fill, y-x))
            cursor = y
            j += 1
        if cursor < stop:
            out.append((state, stop-cursor))
        cursor = stop
    if j != len(answers):
        raise ValueError('answers outside recording')
    return list(_coalesce(out))


def analyse(runs, step=1, duration=60, recovery=1, origin=0, proofs=False):
    """Public API. Runs are indivisible bins. Input parameters and output times in seconds."""
    step, duration, recovery = map(_positive, (step, duration, recovery))
    data = list(_coalesce(runs))
    if not data:
        raise ValueError('empty recording')
    m, r = (duration+step-1)//step, (recovery+step-1)//step
    c = bounds(data, m, r)
    gaps = sum(n for s, n in data if s == '?')
    units = sum(n for s, n in data)
    blocks = []
    for part in uncertain_blocks(data, m, r):
        if part['min'] == part['max']:
            continue
        for k in ('start','stop','observed_low','missing'):
            part[k] = part[k]*step + (origin if k in ('start','stop') else 0)
        blocks.append(part)
    req = [(origin+x*step,origin+y*step) for x,y in essential(data,m)] if r == 1 else None
    out = dict(version=VERSION, threshold='preclassified', start=origin, stop=origin+step*units, seconds=step*units,
               step=step, duration=duration, recovery=recovery, duration_bins=m,
               recovery_bins=r, missing_seconds=step*gaps, entirely_missing=gaps==units,
               counts=c, exact=c['min']==c['max'], uncertain_blocks=blocks,
               restricted=restricted(data,m) if r == 1 else None,
               request=req, requested_seconds=sum(y-x for x,y in req) if r==1 else None)
    if proofs:
        out['counterfactual_plans_in_bins'] = {k:list(witness_plan(data,k,m,r))
                                                for k in ('min','max','supported_max')}
    return out


def compare(a, b):
    """Caller must ensure disjoint latent bins and comparable endpoint and windows."""
    if any(a[k]!=b[k] for k in ('seconds','step','duration','recovery','threshold')):
        raise ValueError('comparison requires equal windows, cadence and endpoint')
    def delta(x, y, high):
        low, upper = y['min']-x[high], y[high]-x['min']
        verdict = ('higher' if low>0 else 'lower' if upper<0 else
                   'equal' if low==upper==0 else 'unresolved')
        return dict(min=low, max=upper, direction=verdict)
    x,y = a['counts'],b['counts']
    return dict(all=delta(x,y,'max'), observed_low=delta(x,y,'supported_max'),
                restricted=delta(a['restricted'],b['restricted'],'max') if a['restricted'] else None,
                split=y['split']-x['split'],bridge=y['bridge']-x['bridge'])


def audit_file(path, opts):
    data, meta = read(path, opts.step, opts.threshold, opts.start, opts.until)
    meta['units'] = sum(n for _,n in data)
    qid = request_id(path, opts.step, opts.duration, opts.recovery, meta)
    result = analyse(data, opts.step, opts.duration, opts.recovery, meta['origin'], opts.proofs)
    result.update(meta, audit_id=qid)
    req = result['request']
    if (opts.request or opts.answers) and req is None:
        raise ValueError('fixed request requires recovery of one bin')
    if opts.answers:
        replies = []
        with open(opts.answers, encoding='utf-8-sig', newline='') as f:
            rows = csv.reader(f, strict=True)
            if next(rows, []) != FIELDS:
                raise ValueError('unexpected reply header')
            for key, a, b, state in rows:
                x, y = integer(a)-meta['origin'], integer(b)-meta['origin']
                if key != qid or x%opts.step or y%opts.step:
                    raise ValueError('reply belongs to another audit or is off grid')
                replies.append((x//opts.step, y//opts.step, state))
        positions = [((x-meta['origin'])//opts.step,(y-meta['origin'])//opts.step) for x,y in req]
        restored = restore(data, positions, replies)
        check = analyse(restored, opts.step, opts.duration, opts.recovery, meta['origin'])
        c = result['counts']
        if not c['min']<=check['counts']['min']<=check['counts']['max']<=c['max']:
            raise RuntimeError('reply is inconsistent with the audit')
        if not check['exact'] and all(k!='?' for _,_,k in replies):
            raise RuntimeError('fixed request failed verification')
        result['after_reply'] = dict(count=check['counts']['min'] if check['exact'] else None,
                                     min=check['counts']['min'], max=check['counts']['max'],
                                     still_missing_seconds=check['missing_seconds'],
                                     remaining=check['request'])
    if opts.request:
        with open(opts.request, 'x', newline='', encoding='utf-8') as f:
            out = csv.writer(f)
            out.writerow(FIELDS)
            out.writerows((qid,x,y,'') for x,y in req)
    return result


def describe(a):
    c = a['counts']
    if a['entirely_missing']:
        print('NO OBSERVATIONS. Only mathematical limits are available.')
    print(f"{a['seconds']} seconds | {a['missing_seconds']} missing | {a['step']} s bins")
    print(f"Treat gaps as non-low: {c['split']}   Treat gaps as low: {c['bridge']}")
    print(f"All completions: {c['min']} to {c['max']}   With measured lows: {c['min']} to {c['supported_max']}")
    if a['restricted']:
        t = a['restricted']
        print(f"One state per gap and measured lows: {t['min']} to {t['max']}")
    print('FIXED COUNT' if a['exact'] else 'UNRESOLVED. No single count is justified.')
    if a['request'] is not None:
        print(f"Fixed request: {a['requested_seconds']} seconds in {len(a['request'])} intervals.")
        if a['request']:
            print(' '.join(f'[{x},{y})' for x,y in a['request'][:6]) +
                  (' ...' if len(a['request'])>6 else ''))
    else:
        print('Fixed request unavailable for multi-bin recovery.')
    if 'after_reply' in a:
        z = a['after_reply']
        if z['count'] is None:
            print(f"AFTER REPLY: {z['min']} to {z['max']} still unresolved.")
        else:
            print(f"AFTER REPLY: {z['count']} fixed, {z['still_missing_seconds']} seconds still missing.")


def demo():
    print('REBOUND   /   Mathematical fixture only. No infant data.')
    print('Count uninterrupted low runs lasting at least 60 seconds.')
    print('H  L60  ?  L60  H  L30  ?  L30  H  ?15  H')
    print('L = below threshold, H = at or above, ? = missing.\n')
    seq = list(zip('HL?LHL?LH?H', [1,60,1,60,1,30,1,30,1,15,1]))
    a = analyse(seq)
    describe(a)
    print('\nTry both missing seconds in order. The 15-second gap stays missing.')
    for first, second in ('LL','HH','LH','HL'):
        restored = restore(seq,a['request'],[(61,62,first),(153,154,second)])
        z = analyse(restored)
        if not z['exact']:
            raise RuntimeError('demo could not verify count')
        print(f"  {first} {second}   ->   {z['counts']['min']}")
    print('The first gap can merge two long runs. The second can create one.')
    print('A verified H then L fixes the count at 3. With no reply, retain 1 to 3.')


def main(argv=None):
    p = argparse.ArgumentParser(prog='rebound',description='Offline count audit for research only. Never use to guide care.')
    p.add_argument('--version',action='version',version=VERSION)
    commands=p.add_subparsers(dest='cmd',required=True)
    commands.add_parser('demo',help='run the software fixture')
    for name in ('audit','compare'):
        q=commands.add_parser(name,help='one recording' if name=='audit' else 'independent equal windows, B minus A')
        q.add_argument('file',type=Path)
        q.set_defaults(request=None,answers=None)
        if name=='compare':
            q.add_argument('second_file',type=Path)
            q.add_argument('--disjoint',action='store_true',required=True,
                           help='confirm different, non-overlapping observations with no shared gaps')
        else:
            group=q.add_mutually_exclusive_group()
            group.add_argument('--request',type=Path,help='write a new fixed-request CSV')
            group.add_argument('--answers',type=Path,help='check a completed request')
        q.add_argument('--step',type=int,required=True,help='seconds per indivisible bin')
        q.add_argument('--threshold',default='80',help='low is strictly below this percentage')
        q.add_argument('--duration',type=int,default=60,help='minimum seconds, default 60')
        q.add_argument('--recovery',type=int,default=1,help='separating non-low seconds, default 1')
        q.add_argument('--start',type=int,help='inclusive first second')
        q.add_argument('--until',type=int,help='exclusive end second')
        q.add_argument('--json',action='store_true',help='include all ambiguous regions and request intervals')
        q.add_argument('--proofs',action='store_true',help='include compressed mathematical witnesses in JSON')
    o=p.parse_args(argv)
    try:
        if o.cmd=='demo':
            demo()
            return
        if o.proofs and not o.json:
            p.error('--proofs requires --json')
        a=audit_file(o.file,o)
        if o.cmd=='compare':
            if o.file.samefile(o.second_file):
                raise ValueError('a recording cannot be compared with itself as independent')
            b=audit_file(o.second_file,o)
            v=compare(a,b)
            if o.json:
                print(json.dumps(dict(A=a,B=b,difference=v),sort_keys=True))
            else:
                print('A')
                describe(a)
                print('\nB')
                describe(b)
                print('\nB minus A')
                for label in ('all','observed_low','restricted'):
                    d=v[label]
                    if d:
                        print(f"{label}: {d['min']:+} to {d['max']:+}  {d['direction']}")
        elif o.json:
            print(json.dumps(a,sort_keys=True))
        else:
            describe(a)
        if not o.json:
            print('Clipped windows. Research only. Do not guide care.')
    except (ValueError,TypeError,OSError,csv.Error) as exc:
        p.error(str(exc))


if __name__ == '__main__':
    main()
