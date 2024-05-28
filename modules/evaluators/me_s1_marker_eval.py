from modules.evaluators.recall_precision_f1_f2 import recall_precision_f1_f2
from modules.marker_enhancer.s1 import MarkerEnhancerSemanticRessources
from data.MarkersList import MarkersList

top_setting = 10

def main():
    markerList = {
        "location": MarkersList().getLocationMarkers(),
        "condition": MarkersList().getConditionMarkers(),
        "exception": MarkersList().getExceptionMarkers(),
        "actor": MarkersList().getActorMarkers(),
        "modality": MarkersList().getModalityMarkers(),
        "time": MarkersList().getTimeMarkers(),
        "artifact": MarkersList().getArtifactMarkers(),
    }

    for key, value in markerList.items():

        mkhsr = MarkerEnhancerSemanticRessources(value).exec(lemma_setting=True, top_setting=top_setting)


        fn = len(mkhsr.getFullMarkers() - mkhsr.getAugmentedMarkersWithoutDoublon())
        tp = len(mkhsr.getFullMarkers() & mkhsr.getAugmentedMarkersWithoutDoublon())
        fp = len(mkhsr.getAugmentedMarkersWithoutDoublon() - (mkhsr.getFullMarkers() & mkhsr.getAugmentedMarkersWithoutDoublon()))
        print(key, recall_precision_f1_f2(fn, tp, fp))


if __name__ == '__main__':
    main()
