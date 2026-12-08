#!/usr/bin/env python3
"""Validate UCT v1 and generate the renderer's captions array."""
import argparse
import json
from pathlib import Path
import re


SCHEMA = Path(__file__).resolve().parents[2] / 'schema' / 'timing.schema.json'
TYPES = {'object': dict, 'array': list, 'string': str, 'integer': int, 'null': type(None)}


def require(condition, path, rule):
    if not condition:
        raise ValueError(f'{path}: {rule}')


def shape(value, spec, root, path='$'):
    if '$ref' in spec:
        spec = root['$defs'][spec['$ref'].rsplit('/', 1)[1]]
    if 'type' in spec:
        kinds = spec['type'] if isinstance(spec['type'], list) else [spec['type']]
        require(type(value) in [TYPES[k] for k in kinds], path, 'wrong type')
    if 'const' in spec:
        require(type(value) is type(spec['const']) and value == spec['const'], path, 'wrong constant')
    if 'enum' in spec:
        require(value in spec['enum'], path, 'invalid value')
    if 'minimum' in spec and value is not None:
        require(value >= spec['minimum'], path, 'below minimum')
    for key in ('minLength', 'minItems'):
        if key in spec:
            require(len(value) >= spec[key], path, 'too short')
    for name in spec.get('required', []):
        require(name in value, path, 'missing ' + name)
    for name, rule in spec.get('properties', {}).items():
        if name in value:
            shape(value[name], rule, root, path + '.' + name)
    if 'items' in spec:
        for index, item in enumerate(value):
            shape(item, spec['items'], root, f'{path}[{index}]')
    if 'if' in spec:
        try:
            shape(value, spec['if'], root, path)
        except ValueError:
            shape(value, spec['else'], root, path)
        else:
            shape(value, spec['then'], root, path)


def validate(data):
    schema = json.loads(SCHEMA.read_text(encoding='utf-8'))
    shape(data, schema, schema)
    edge = 0
    duration = data['source']['duration']
    for i, phrase in enumerate(data['phrases'], 1):
        pid = f'p{i}'
        require(phrase['id'] == pid, pid, 'unstable phrase ID')
        start, end = phrase['start'], phrase['end']
        require(edge <= start < end <= duration, pid, 'phrase overlap or invalid bounds')
        edge = end
        require(any(w['start'] is not None for w in phrase['urduTokens']), pid, 'no timed Urdu words')
        require(next(w['start'] for w in phrase['urduTokens'] if w['start'] is not None) == start, pid, 'phrase must start at first timed Urdu word')
        for key, field, prefix in [('urduTokens', 'urdu', 'u'), ('romanSpans', 'roman', 'r')]:
            if key not in phrase:
                continue
            words = phrase[key]
            require([w['text'] for w in words] == re.findall(r'[^\u0009-\u000d\u0020\u00a0\u1680\u2000-\u200a\u2028\u2029\u202f\u205f\u3000\ufeff]+', phrase[field]), pid, 'token text differs from phrase')
            word_edge = start
            for j, word in enumerate(words, 1):
                wid = f'{pid}-{prefix}{j}'
                require(word['id'] == wid, wid, 'unstable word ID')
                if word['provenance'] == 'skipped':
                    continue
                require(word_edge <= word['start'] < word['end'] <= end, wid, 'word overlap or invalid bounds')
                word_edge = word['end']
    return data


def captions(data):
    def ass_text(text):
        # ASS braces/backslashes are markup, not caption text.
        return text.translate(str.maketrans({'{': '｛', '}': '｝', '\\': '＼'}))
    return [{'start': p['start']/1000, 'end': p['end']/1000,
             'text': ass_text(p['urdu']) + r'\N' + ass_text(p['roman'])}
            for p in data['phrases']]


def karaoke_ass(data):
    lines = ["[Script Info]","ScriptType: v4.00+","PlayResX: 1080","PlayResY: 1920","WrapStyle: 2","ScaledBorderAndShadow: yes","","[V4+ Styles]",
    "Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding",
    "Style: Urdu,Noto Nastaliq Urdu,68,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,2,0,2,40,40,455,1",
    "Style: Roman,DejaVu Sans,38,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,2,0,2,40,40,350,1",
    "","[Events]","Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text"]
    ws = r'\u0009-\u000d\u0020\u00a0\u1680\u2000-\u200a\u2028\u2029\u202f\u205f\u3000\ufeff'
    literal = str.maketrans({'{': '｛', '}': '｝', '\\': '＼'})

    def time(n):
        return f'{n//360000}:{n//6000%60:02}:{n//100%60:02}.{n%100:02}'

    def cs(ms):
        return (ms + 5) // 10

    for phrase in data['phrases']:
        start, end = cs(phrase['start']), cs(phrase['end'])
        for style, field, key in [('Urdu', 'urdu', 'urduTokens'), ('Roman', 'roman', 'romanSpans')]:
            text = phrase[field]
            if not re.search(f'[^{ws}]', text):
                continue
            parts = re.findall(f'[^{ws}]+|[{ws}]+', text)
            marks = []
            for i, word in enumerate(phrase.get(key, [])):
                if word['provenance'] == 'skipped' or word['start'] is None or word['end'] is None:
                    continue
                a, z = max(start, cs(word['start'])), min(end, cs(word['end']))
                if a < z:
                    marks.append((a, z, i))
            edges = sorted({start, end, *(v for a, z, _ in marks for v in (a, z))})
            for a, z in zip(edges, edges[1:]):
                active = next((i for lo, hi, i in marks if lo <= a < hi), None)
                chunks, i = [], 0
                for part in parts:
                    if re.match(f'[{ws}]', part):
                        chunks.append(' ' * len(part))
                    else:
                        part = part.translate(literal)
                        chunks.append(r'{\c&H00D7FF&}' + part + r'{\c}' if i == active else part)
                        i += 1
                lines.append(f'Dialogue: 0,{time(a)},{time(z)},{style},,0,0,0,,'+''.join(chunks))
    return '\n'.join(lines) + '\n'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('timing', type=Path)
    parser.add_argument('--timeline', type=Path, help='Read a timeline template and print a copy with its captions replaced')
    parser.add_argument('--ass', action='store_true', help='Print karaoke ASS instead of JSON')
    args = parser.parse_args()
    if args.ass and args.timeline:
        parser.error('--ass cannot be combined with --timeline')
    try:
        data = validate(json.loads(args.timing.read_text(encoding='utf-8')))
        if args.ass:
            print(karaoke_ass(data), end='')
            return
        result = captions(data)
        if args.timeline:
            timeline = json.loads(args.timeline.read_text(encoding='utf-8'))
            timeline['captions'] = result
            result = timeline
        print(json.dumps(result, ensure_ascii=False, indent=2))
    except (OSError, ValueError, TypeError) as exc:
        parser.exit(2, f'Invalid input: {exc}\n')


if __name__ == '__main__':
    main()
