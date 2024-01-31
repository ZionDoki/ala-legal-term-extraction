# libraries
import json

import numpy as np
import matplotlib.pyplot as plt

def build_grouped_barchart(paths, title, output_path):

    bars = [[], [], []]

    for i in range(len(paths)):
        sum_perfect_equals = 0
        sum_subpart = 0
        sum_miss_classification = 0
        sum_hallucination = 0

        with open(paths[i]) as file:
            data = json.load(file)
            data = data["break_down"]
            for tag, values in data.items():
                sum_perfect_equals += values['perfect_equals']
                sum_subpart += values['subpart']
                sum_miss_classification += values['miss_classification']
                sum_hallucination += values['hallucination']

        bars[i].append(sum_perfect_equals)
        bars[i].append(sum_subpart)
        bars[i].append(sum_miss_classification)
        bars[i].append(sum_hallucination)


    # set width of bars
    barWidth = 0.25

    # Set position of bar on X axis
    r1 = np.arange(len(bars[0]))
    r2 = [x + barWidth for x in r1]
    r3 = [x + barWidth for x in r2]

    # Make the plot
    plt.bar(r1, bars[0], color='#75ac9d', width=barWidth, edgecolor='white', label='GPT-4')
    plt.bar(r2, bars[1], color='#fca301', width=barWidth, edgecolor='white', label='Mixtral-8x7b')
    plt.bar(r3, bars[2], color='#5619d8', width=barWidth, edgecolor='white', label='Mistral-7b')

    # Add xticks on the middle of the group bars
    plt.ylabel('Number of predicate')
    plt.xlabel(title, fontweight='bold')
    plt.xticks([r + barWidth for r in range(len(bars[0]))], ['Perfect equals', 'Subpart', 'Miss classification', 'Others'])

    # Create legend & Show graphic
    plt.legend()
    plt.savefig(output_path)

# output_path = "../../results/LLM/breakdown_classification_zero_shot.png"
# title = "Zero-shot predicate extraction"
# bars1_path = "../../results/LLM/GPT-4/GPT-4_zero_shot_results.json"
# bars2_path = "../../results/LLM/Mixtral-8x7b/MIXTRAL_zero_shot_results.json"
# bars3_path = "../../results/LLM/Mistral-7b/MISTRAL_zero_shot_results.json"

title = "Few-shot predicate extraction"
output_path = "../../results/LLM/breakdown_classification_few_shot.png"
bars1_path = "../../results/LLM/GPT-4/GPT-4_few_shot_results.json"
bars2_path = "../../results/LLM/Mixtral-8x7b/MIXTRAL_few_shot_results.json"
bars3_path = "../../results/LLM/Mistral-7b/MISTRAL_few_shot_results.json"

paths = [bars1_path, bars2_path, bars3_path]
build_grouped_barchart(paths, title, output_path)