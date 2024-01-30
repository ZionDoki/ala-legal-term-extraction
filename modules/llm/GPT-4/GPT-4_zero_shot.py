import json
from alive_progress import alive_bar
from openai import OpenAI
import importlib.util

spec = importlib.util.spec_from_file_location("utils", "../utils.py")
utils = importlib.util.module_from_spec(spec)
spec.loader.exec_module(utils)

client = OpenAI()

with open('../../../data/evalQS.json', 'r', encoding='utf-8') as file:
    loaded = json.load(file)

output = {}

with alive_bar(len(loaded)) as bar:
    for sentence in loaded:
        try:
            completion = client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": utils.get_pre_prompt_zero_shot()},
                    {"role": "user", "content": sentence}
                ]
            )

            jsonOutput = json.loads(completion.choices[0].message.content)

            if "Action" in jsonOutput:
                jsonOutput["action"] = jsonOutput.pop("Action")
            if "Acteur" in jsonOutput:
                jsonOutput["actor"] = jsonOutput.pop("Acteur")
            if "Objet" in jsonOutput:
                jsonOutput["artifact"] = jsonOutput.pop("Objet")
            if "Condition" in jsonOutput:
                jsonOutput["condition"] = jsonOutput.pop("Condition")
            if "Définition" in jsonOutput:
                jsonOutput["definition"] = jsonOutput.pop("Définition")
            if "Lieu" in jsonOutput:
                jsonOutput["location"] = jsonOutput.pop("Lieu")
            if "Modalité" in jsonOutput:
                jsonOutput["modality"] = jsonOutput.pop("Modalité")
            if "Référence" in jsonOutput:
                jsonOutput["reference"] = jsonOutput.pop("Référence")
            if "Temps" in jsonOutput:
                jsonOutput["time"] = jsonOutput.pop("Temps")

            output[sentence] = jsonOutput
        except Exception as e:
            print(f"Erreur avec la phrase : {sentence} | {e}")
        bar()

with open('../../../results/LLM/GPT-4/GPT-4_zero_shot_answers.json', 'w', encoding='utf-8') as file:
    json.dump(output, file)  # in 44:36.6 (0.08/s)
