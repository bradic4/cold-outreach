import json

data = json.load(open('scripts/pool_batches220_to_224.json', encoding='utf-8'))
print(f"Count in pool: {len(data)}")
for i, d in enumerate(data, 1):
    print(f"{i}. {d['company']} | {d['email']} | {d['niche']}")
