import json
import numpy as np
import matplotlib.pyplot as plt


def build_grouped_barchart(config, title, output_path):
    bars = []

    for i in range(len(config)):
        bars.append([])

    for i in range(len(config)):
        sum_perfect_equals = 0
        sum_subpart = 0
        sum_not_covered = 0
        sum_out_of_scope = 0

        with open(config[i]['ref']) as file:
            data = json.load(file)
            data = data["break_down"]
            for tag, values in data.items():
                sum_perfect_equals += values['perfect_equals']
                sum_subpart += values['subpart']
                sum_not_covered += values['not_covered']
                sum_out_of_scope += values['out_of_scope']

        bars[i].append(sum_perfect_equals)
        bars[i].append(sum_subpart)
        bars[i].append(sum_not_covered)
        bars[i].append(sum_out_of_scope)

    # set width of bars
    barWidth = 0.25

    r_list = [np.arange(len(bars[0]))]
    # Set position of bar on X axis
    for i in range(1, len(config)):
        r_list.append([x + barWidth for x in r_list[i-1]])

    # Make the plot
    for i in range(len(config)):
        plt.bar(r_list[i], bars[i], color=config[i]['color'], width=barWidth, edgecolor='white', label=config[i]['title'])

    # Add xticks on the middle of the group bars
    plt.ylabel('Number of predicate')
    plt.xlabel(title, fontweight='bold')
    plt.xticks([r + barWidth for r in range(len(bars[0]))],
               ['Perfect equals', 'Subpart', 'Not covered', 'Out of scope'])

    # Create legend & Show graphic
    plt.legend()
    plt.savefig(output_path)


config = [
    {
        'ref': '../../results/LLM/GPT-4/GPT-4_zero_shot_results.json',
        'title': 'GPT-4 zero shot',
        'color': '#436850'
    },
    {
        'ref': '../../results/LLM/Mixtral-8x7b/MIXTRAL_zero_shot_results.json',
        'title': 'Mixtral-8x7b zero shot',
        'color': '#5619d8'
    },
    {
        'ref': '../../results/LLM/Mixtral-8x7b/MIXTRAL_fine_tuned_results.json',
        'title': 'Mixtral-8x7b fine tuned',
        'color': '#6895D2'
    }
]

title = "Evolution from Zero-shot to Fine-tuning predicate extraction with Mixtral"
output_path = "../../results/LLM/GPT-zs_MIX-zs_MIX-ft.png"

build_grouped_barchart(config, title, output_path)