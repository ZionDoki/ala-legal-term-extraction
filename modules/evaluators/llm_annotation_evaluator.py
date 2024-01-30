import json

data_path = "../../results/LLM/GPT-4/GPT-4_zero_shot_answers.json"
result_path= "../../results/LLM/GPT-4/GPT-4_zero_shot_results.json"

#data_path = "../../results/LLM/Mixtral-8x7b/MIXTRAL_zero_shot_cleaned.json"
#result_path="../../results/LLM/Mixtral-8x7b/MIXTRAL_zero_shot_results.json"

#data_path = "../../results/LLM/Mistral-7b/MISTRAL_zero_shot_cleaned.json"
#result_path="../../results/LLM/Mistral-7b/MISTRAL_zero_shot_results.json"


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

output = {element: {
    'perfect_equals': 0,
    'subpart': 0,
    'miss_classification': 0,
    'hallucination': 0
} for element in ['action', 'actor', 'artifact', 'condition', 'definition', 'location', 'modality', 'reference', 'time']}

total = 0
for sentence, classes in llm_data.items():
    for tag, values in classes.items():
        for value in values:
            total += 1
            #if annotation is fully equal
            if tag in eval_data[sentence] and value in eval_data[sentence][tag]:
                output[tag]['perfect_equals'] += 1
                continue

            #sub-part in same class
            should_break = False
            if tag in eval_data[sentence]:
                for eval_sentence in eval_data[sentence][tag]:
                    if sentence in eval_sentence or eval_sentence in sentence:
                        output[tag]['subpart'] += 1
                        should_break = True
                        break
            if should_break:
                continue

            #equal or sub-part in other class -> miss_classification
            should_break = False
            for eval_tag in ['action', 'actor', 'artifact', 'condition', 'definition', 'location', 'modality', 'reference', 'time']:
                if eval_tag == tag:
                    continue
                if eval_tag not in eval_data[sentence]:
                    continue
                for eval_sentence in eval_data[sentence][eval_tag]:
                    if sentence == eval_sentence or eval_sentence == sentence:
                        output[tag]['miss_classification'] += 1
                        should_break = True
                        break

                if should_break:
                    break
            if should_break:
                continue

            #else hallucination
            output[tag]['hallucination'] += 1

with open(result_path, 'w', encoding='utf-8') as file:
    json.dump(output, file)