from sentence_transformers import SentenceTransformer, util

model = SentenceTransformer("all-MiniLM-L6-v2")

lost = model.encode("Green safari college bag in classroom 26")

found_items = [
    "Found a green amarican bag in classroom 33",
    "Found a bag in classroom 26",
    "Found a black plastic bottle in the canteen",
    "Found a safari red bag in classroom 26",
]

for text in found_items:
    score = util.cos_sim(lost, model.encode(text)).item()
    print(round(score, 3), text)