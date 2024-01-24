import json

from alive_progress import alive_bar
from torch import bfloat16
import transformers
import bitsandbytes, flash_attn

model_id = "./models/mixtral-8x7b"

model = transformers.AutoModelForCausalLM.from_pretrained(
    model_id,
    torch_dtype=torch.float16,
    device_map="auto",
    load_in_8bit=False,
    load_in_4bit=True,
    attn_implementation="flash_attention_2"
)
model.eval()

tokenizer = transformers.AutoTokenizer.from_pretrained(model_id)

generate_text = transformers.pipeline(
    model=model, tokenizer=tokenizer,
    return_full_text=False,  # if using langchain set True
    task="text-generation",
    # we pass model parameters here too
    temperature=1,  # 'randomness' of outputs, 0.0 is the min and 1.0 the max
    top_p=0.15,  # select from top tokens whose probability add up to 15%
    top_k=0,  # select from top 0 tokens (because zero, relies on top_p)
    max_new_tokens=512,  # max number of tokens to generate in the output
    repetition_penalty=1.1  # if output begins repeating increase
)

inst = """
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
"Condition": [],
"Définition": [],
"Lieu": [],
"Modalité": [],
"Référence": [],
"Temps": []
}
Cette approche garantit une présentation claire et directe des résultats, en accord avec la préférence de l'utilisateur pour des informations concises. De plus, vous ne devez pas reformuler les éléments extraits.
"""


def instruction_format(sys_message: str, query: str):
    # note, don't "</s>" to the end
    return f'<s> [INST] {sys_message} [/INST]\nUser: {query}\nAssistant: '


with open('./data/dataQS.json', 'r', encoding='utf-8') as file:
    loaded = json.load(file)

output = {}

with alive_bar(len(loaded)) as bar:
    for sentence in loaded:
        try:
            input_prompt = instruction_format(inst, sentence)
            res = generate_text(input_prompt)

            jsonOutput = res[0]["generated_text"]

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

with open('./results/S4/MIXTRAL_answers.json', 'w', encoding='utf-8') as file:
    json.dump(output, file)  # in 44:36.6 (0.08/s)
