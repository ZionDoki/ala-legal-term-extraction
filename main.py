import Levenshtein

phrase2 = "very old blue car"
phrase1 = "blue car"

distance = Levenshtein.distance(phrase1, phrase2)
print("La distance de Levenshtein est :", distance)

distance = Levenshtein.distance(phrase1, phrase2)/max(len(phrase1), len(phrase2))
print("La distance de Levenshtein normalisée est :", distance)
