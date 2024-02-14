import json
import importlib.util

spec = importlib.util.spec_from_file_location("recall_precision_f1_f2", "./recall_precision_f1_f2.py")
#spec = importlib.util.spec_from_file_location("recall_precision_f1_f2", "../../recall_precision_f1_f2.py")
recall_precision_f1_f2 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(recall_precision_f1_f2)


#data_path = "../../results/LLM/GPT-4/GPT-4_zero_shot_cleaned.json"
#result_path = "../../results/LLM/GPT-4/GPT-4_zero_shot_results.json"

data_path = "../../results/LLM/GPT-4/GPT-4_zero_shot_v2_cleaned.json"
result_path = "../../results/LLM/GPT-4/GPT-4_zero_shot_v2_results.json"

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

#data_path = "../../results/LLM/Mistral-7b/MISTRAL_fine_tuned_cleaned.json"
#result_path="../../results/LLM/Mistral-7b/MISTRAL_fine_tuned_results.json"

#data_path = "../../results/LLM/Mixtral-8x7b/MIXTRAL_fine_tuned_cleaned.json"
#result_path="../../results/LLM/Mixtral-8x7b/MIXTRAL_fine_tuned_results.json"

#data_path = "../../results/LLM/Miqu-1-70b/MIQU_zero_shot_cleaned.json"
#result_path="../../results/LLM/Miqu-1-70b/MIQU_zero_shot_results.json"


with open('../../data/evalQS.json', 'r') as fichier:
    eval_data = json.load(fichier)

for sentence, classes in eval_data.items():
    for tag, values in classes.items():
        for value in values:
            eval_data[sentence][tag].remove(value)
            eval_data[sentence][tag].append(value.replace(" ", ""))

with open(data_path, 'r') as fichier:
    llm_data = json.load(fichier)

for sentence, classes in llm_data.items():
    for tag, values in classes.items():
        for value in values:
            llm_data[sentence][tag].remove(value)
            llm_data[sentence][tag].append(value.replace(" ", ""))

output = {'global': {}, 'break_down': {}}

#####################################################
#
#               Break down results
#
#####################################################

output['break_down'] = {element: {
    'perfect_equals': 0,
    'subpart': 0,
    'not_covered': 0,
    'out_of_scope': 0
} for element in
    ['action', 'actor', 'artifact', 'condition', 'location', 'modality', 'reference', 'time']}

total = 0
for sentence, classes in eval_data.items():
    for tag, values in classes.items():

        actual_perfect_equals = 0
        actual_subpart = 0

        if tag not in output['break_down']:
            continue

        if sentence not in llm_data:
            continue

        if tag in llm_data[sentence]:
            llm_values = llm_data[sentence][tag]
        else:
            llm_values = []

        # if annotation is fully equal
        for value in values:
            if value in llm_values:
                actual_perfect_equals += 1
                output['break_down'][tag]['perfect_equals'] += 1
                llm_values.remove(value)
                continue

        # sub-part in same class
        for value in values:
            for eval_sentence in llm_values:
                if value in eval_sentence or eval_sentence in value:
                    actual_subpart += 1
                    output['break_down'][tag]['subpart'] += 1
                    llm_values.remove(eval_sentence)
                    break

        # Out of scope
        output['break_down'][tag]['out_of_scope'] += len(llm_values)

        # Annotation not covered
        output['break_down'][tag]['not_covered'] += (len(values) - (actual_perfect_equals + actual_subpart))

#####################################################
#
#    Recall Precision F1 F2 results
#
#####################################################

fn = 0
tp = 0
fp = 0

for tag, values in output['break_down'].items():

    fn += values['not_covered']
    tp += values['perfect_equals'] + values['subpart']
    fp += values['out_of_scope']

print(fn, tp, fp)
output['global'] = recall_precision_f1_f2.recall_precision_f1_f2(fn, tp , fp)

with open(result_path, 'w', encoding='utf-8') as file:
    json.dump(output, file)
