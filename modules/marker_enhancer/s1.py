class MarkerEnhancerSemanticRessources:
    fullMarkers = []
    augmentedMarkers = {}

    def __init__(self, fullMarkers):
        self.fullMarkers = fullMarkers
        self.augmentedMarkers = {element: set() for element in fullMarkers}

    def exec(self):
        scores = {element: {} for element in self.fullMarkers}
        with open("data/20230731-LEXICALNET-JEUXDEMOTS-R5.txt", "r", encoding='ISO-8859-1') as fichier:
            for ligne in fichier:
                if ligne.startswith(";"):
                    ligne = ligne.split(";")
                    if ligne[1] in self.fullMarkers:
                        scores[ligne[1]][ligne[2]] = ligne[3]

        for key, element in scores.items():
            top_5 = sorted(element.items(), key=lambda x: x[1], reverse=True)[:5]
            for new_marker, value in top_5:
                self.augmentedMarkers[key].add(new_marker)

        return self

    def getAugmentedMarkers(self):
        return self.augmentedMarkers

    def getFullMarkers(self):
        return self.fullMarkers
