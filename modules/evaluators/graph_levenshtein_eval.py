import json, Levenshtein
import numpy as np
import matplotlib.pyplot as plt
import plotly.graph_objects as go


def build_levenshtein_boxplot(config, title, output_path):
    bars = []

    with open('../../data/evalQS.json', 'r') as fichier:
        eval_data = json.load(fichier)

    for sentence, classes in eval_data.items():
        for tag, values in classes.items():
            for value in values:
                eval_data[sentence][tag].remove(value)
                eval_data[sentence][tag].append(value.replace(" ", ""))

    for i in range(len(config)):

        current_bar = []

        with open(config[i]['data_path'], 'r') as fichier:
            llm_data = json.load(fichier)

        for sentence, classes in llm_data.items():
            for tag, values in classes.items():
                for value in values:
                    value = value.replace(" ", "")

                    # sub-part in same class
                    should_break = False
                    if tag in eval_data[sentence]:
                        for eval_sentence in eval_data[sentence][tag]:
                            if value in eval_sentence or eval_sentence in value:
                                print(value, eval_sentence)
                                current_bar.append(Levenshtein.distance(eval_sentence, sentence)/max(len(eval_sentence), len(sentence)))
                                should_break = True
                                break
                    if should_break:
                        continue

        bars.append(go.Box(
            y=current_bar,
            marker_color='#2B3499',
            text=["test"],
            name=config[i]['title']
        ))

    fig = go.Figure(bars)
    fig.update_layout(
        xaxis=dict(showgrid=False, zeroline=False, showticklabels=True),
        yaxis=dict(zeroline=False, gridcolor='white'),
        paper_bgcolor='rgb(233,233,233)',
        plot_bgcolor='rgb(233,233,233)',
        showlegend=False
    )

    fig.write_image(output_path, format='png', engine='kaleido')



config = [
    {
        'data_path': '../../results/LLM/GPT-4/GPT-4_zero_shot_answers.json',
        'title': 'GPT-4 zero shot',
        'color': '#436850'
    },
    {
        'data_path': '../../results/LLM/Mixtral-8x7b/MIXTRAL_zero_shot_cleaned.json',
        'title': 'Mixtral-8x7b zero shot',
        'color': '#5619d8'
    },
    {
        'data_path': '../../results/LLM/Mixtral-8x7b/MIXTRAL_fine_tuned_cleaned.json',
        'title': 'Mixtral-8x7b fine tuned',
        'color': '#6895D2'
    }
]

title = "Levenshtein Distance of GPT-4_ZS, Mixtral_ZS & Mixtral_FT"
output_path = "../../results/LLM/levenshtein_distance_GPT-zs_MIX-zs_MIX-ft.png"

build_levenshtein_boxplot(config, title, output_path)