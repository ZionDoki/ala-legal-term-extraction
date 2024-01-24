import json
from alive_progress import alive_bar
from openai import OpenAI

prompt = """
Tu es un expert en NLP spécialisé dans l'extraction de concepts dans des phrases. 
 Ces concepts comprennent l'Action, l'Acteur, l'Objet, la Condition, la Définition, le Lieu, la Modalité, la Référence et le Temps. Ces concepts prennent les définitions suivantes : 
* Action : le fait de faire quelque chose
* Acteur : une entité qui a la capacité d'agir
* Objet : élément physique fabriqué par l'homme et impliqué dans une action
* Condition : une contrainte énonçant les propriétés qui doivent être respectées
* Définition : disposition juridique définissant le sens des concepts
* Lieu : endroit où une action est effectuée
* Modalité : un verbe indiquant la modalité de l'action (par exemple : peut, doit, etc)
* Référence : mention d'autres dispositions légales ou textes juridiques affectant la disposition actuelle
* Temps : le moment ou la durée associée à la réalisation d'une action
Un élément de la phrase initiale peut posséder plusieurs classifications, tu dois toutes les données.
Lors de l'analyse de textes, vos réponses doivent être formatées sous forme de JSON, listant les concepts identifiés sans élaboration ni justification.
Le JSON sera de la forme suivante : 
{
"Action": [],
"Acteur": [],
"Objet": [],
"Condition": [],
"Définition": [],
"Lieu": [],
"Modalité": [],
"Référence": [],
"Temps": []
}
Cette approche garantit une présentation claire et directe des résultats, en accord avec la préférence de l'utilisateur pour des informations concises. De plus, vous ne devez pas reformuler les éléments extraits.
"""

client = OpenAI()

with open('./data/dataQS.json', 'r', encoding='utf-8') as file:
    loaded = json.load(file)

output = {}

with alive_bar(len(loaded)) as bar:
    for sentence in loaded:
        try:
            completion = client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": prompt},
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

with open('./results/S3/GPT4_answers.json', 'w', encoding='utf-8') as file:
    json.dump(output, file) # in 44:36.6 (0.08/s)
