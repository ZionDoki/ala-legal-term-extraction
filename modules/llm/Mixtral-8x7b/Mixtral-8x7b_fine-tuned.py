from ludwig.api import LudwigModel
import pandas

df = pandas.read_csv('../../../data/finetuned_dataset.csv')
model = LudwigModel(config='../../../models/Mixtral-8x7B-Instruct-v0.1')
results = model.train(dataset=df)

model.save('../../../models/Fine-tuned_Mixtral-8x7b')