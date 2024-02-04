import Levenshtein

phrase1 = "Bonjour, comment ça va ?"
phrase2 = "dezdzonsoir, comment tu val ?"

distance = Levenshtein.distance(phrase1, phrase2)
print("La distance de Levenshtein est :", distance)
