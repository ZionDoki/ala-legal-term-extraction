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
mkhsr = MarkerEnhancerSemanticRessources(fullMarkers).exec()
print("mkhsr terminé")

# ==================================
#           Evaluators
# ==================================
#print("début de l'évaluation via ressources sémantiques")
#MarkerEvaluator.boxPlot(f"./results/S1/MarkerEnhancer/{path}/ViaSemanticRessources", fullMarkers, mkhsr.getAugmentedMarkers(), sampling_trigger)
MarkerEvaluator.heathMap(f"./results/S1/MarkerEnhancer/{path}", fullMarkers, mkhsr.getAugmentedMarkers())
#print("fin de l'évaluation via ressources sémantiques")

# ==================================
#           Requests Neo4j
# ==================================
#E_augmented = PatternsRequest().basicRequest(mkhsr.getAugmentedMarkers())
#E_goldStandard = PatternsRequest().getGoldStandard("location")
#RuleBasedExtractionEvaluator().evaluate(E_augmented = E_augmented, E_goldStandard= E_goldStandard)
