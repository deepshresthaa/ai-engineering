import numpy as np
from sentence_transformers import SentenceTransformer

model=SentenceTransformer("all-MiniLM-L6-v2")

text1="Nepal is a landlocked country."
text2="Nepal is a birth place of Gautam Buddha."


def cosine_similarity(text1,text2):
    e1=model.encode(text1)
    e2=model.encode(text2)
    return (e1@e2)/(np.linalg.norm(e1)*np.linalg.norm(e1))
print(cosine_similarity(text1,text2))