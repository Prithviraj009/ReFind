from sentence_transformers import SentenceTransformer, util
from PIL import Image

# downloads the model on the first run
model = SentenceTransformer("clip-ViT-B-32")

lost = model.encode(Image.open("lost.jpg"))

for name in ["found1.jpg", "found2.jpg", "found3.jpg","found4.jpg","found5.jpg","found7.jpg",]:
    found = model.encode(Image.open(name))
    score = util.cos_sim(lost, found).item()
    print(name, round(score, 3))