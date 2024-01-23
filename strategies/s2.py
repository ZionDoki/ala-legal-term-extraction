from data.MarkersList import MarkersList
from modules.evaluators.MarkerEvaluator import MarkerEvaluator
from modules.marker_enhancer.s2 import MarkerEnhancerLegalRoberta
from modules.marker_enhancer.s1 import MarkerEnhancerSemanticRessources

path = "Actor"
fullMarkers = MarkersList().getActorMarkers()
sampling_trigger = 50000

# ==================================
#           Markers
# ==================================
mkhlr = MarkerEnhancerLegalRoberta(fullMarkers, ['./data/dataQS.csv', './data/evalQS.csv'], path).exec()
print("mkhlr terminé")

# ==================================
#           Evaluators
# ==================================
print("début de l'évaluation via modèle BERT")
MarkerEvaluator.boxPlot(f"./results/S2/MarkerEnhancer/{path}/ViaLegalRoberta", fullMarkers, mkhlr.getAugmentedMarkers(), sampling_trigger)
MarkerEvaluator.heathMap(f"./results/S2/MarkerEnhancer/{path}", fullMarkers, mkhlr.getAugmentedMarkers())
print("fin de l'évaluation via modèle BERT")

# ==================================
#           Requests Neo4j
# ==================================
#E_augmented = PatternsRequest().basicRequest(mkhlr.getAugmentedMarkers())
#E_goldStandard = PatternsRequest().getGoldStandard("location")
#RuleBasedExtractionEvaluator().evaluate(E_augmented = E_augmented, E_goldStandard= E_goldStandard)
