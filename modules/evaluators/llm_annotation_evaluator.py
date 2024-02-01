import json
import importlib.util

spec = importlib.util.spec_from_file_location("recall_precision_f1_f2", "./recall_precision_f1_f2.py")
recall_precision_f1_f2 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(recall_precision_f1_f2)


#data_path = "../../results/LLM/GPT-4/GPT-4_zero_shot_answers.json"
#result_path = "../../results/LLM/GPT-4/GPT-4_zero_shot_results.json"

#data_path = "../../results/LLM/Mixtral-8x7b/MIXTRAL_zero_shot_cleaned.json"
#result_path="../../results/LLM/Mixtral-8x7b/MIXTRAL_zero_shot_results.json"

#data_path = "../../results/LLM/Mistral-7b/MISTRAL_zero_shot_cleaned.json"
#result_path="../../results/LLM/Mistral-7b/MISTRAL_zero_shot_results.json"

#data_path = "../../results/LLM/GPT-4/GPT-4_few_shot_answers.json"
#result_path = "../../results/LLM/GPT-4/GPT-4_few_shot_results.json"

#data_path = "../../results/LLM/Mixtral-8x7b/MIXTRAL_few_shot_cleaned.json"
#result_path="../../results/LLM/Mixtral-8x7b/MIXTRAL_few_shot_results.json"

#data_path = "../../results/LLM/Mistral-7b/MISTRAL_few_shot_cleaned.json"
#result_path="../../results/LLM/Mistral-7b/MISTRAL_few_shot_results.json"

data_path = "../../results/LLM/Mistral-7b/MISTRAL_fine_tuned_cleaned.json"
result_path="../../results/LLM/Mistral-7b/MISTRAL_fine_tuned_results.json"


with open('../../data/evalQS.json', 'r') as fichier:
    eval_data = json.load(fichier)

for sentence, classes in eval_data.items():
    for tag, values in classes.items():
        for value in values:
            value = value.replace(" ", "")

with open(data_path, 'r') as fichier:
    llm_data = json.load(fichier)

for sentence, classes in llm_data.items():
    for tag, values in classes.items():
        for value in values:
            value = value.replace(" ", "")

output = {'global': {}, 'break_down': {}}

#####################################################
#
#          Recall Precision F1 F2 results
#
#####################################################

fn = 0
tp = 0
fp = 0

for sentence, classes in eval_data.items():
    for tag, values in classes.items():
        if sentence not in llm_data:
            continue

        if tag in llm_data[sentence]:
            pred = llm_data[sentence][tag]
        else:
            pred = []

        fn += len(set(values) - set(pred))
        tp += len(set(values) & set(pred))
        fp += len(set(pred) - set(values))

print(fn, tp, fp)
output['global'] = recall_precision_f1_f2.recall_precision_f1_f2(fn, tp , fp)


#####################################################
#
#               Break down results
#
#####################################################

output['break_down'] = {element: {
    'perfect_equals': 0,
    'subpart': 0,
    'miss_classification': 0,
    'hallucination': 0
} for element in
    ['action', 'actor', 'artifact', 'condition', 'definition', 'location', 'modality', 'reference', 'time']}

total = 0
for sentence, classes in llm_data.items():
    for tag, values in classes.items():
        for value in values:
            total += 1
            # if annotation is fully equal
            if tag in eval_data[sentence] and value in eval_data[sentence][tag]:
                output['break_down'][tag]['perfect_equals'] += 1
                continue

            # sub-part in same class
            should_break = False
            if tag in eval_data[sentence]:
                for eval_sentence in eval_data[sentence][tag]:
                    if sentence in eval_sentence or eval_sentence in sentence:
                        output['break_down'][tag]['subpart'] += 1
                        should_break = True
                        break
            if should_break:
                continue

            # equal or sub-part in other class -> miss_classification
            should_break = False
            for eval_tag in ['action', 'actor', 'artifact', 'condition', 'definition', 'location', 'modality',
                             'reference', 'time']:
                if eval_tag == tag:
                    continue
                if eval_tag not in eval_data[sentence]:
                    continue
                for eval_sentence in eval_data[sentence][eval_tag]:
                    if sentence == eval_sentence or eval_sentence == sentence:
                        output['break_down'][tag]['miss_classification'] += 1
                        should_break = True
                        break

                if should_break:
                    break
            if should_break:
                continue

            # else hallucination
            output['break_down'][tag]['hallucination'] += 1

with open(result_path, 'w', encoding='utf-8') as file:
    json.dump(output, file)
