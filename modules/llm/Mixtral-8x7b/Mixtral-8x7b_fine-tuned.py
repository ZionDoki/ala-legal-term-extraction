from ludwig.api import LudwigModel
import pandas

df = pandas.read_csv('../../../data/fine-tuning_data.csv')
model = LudwigModel(config='../../../data/rotten_tomatoes.yaml')
results = model.train(dataset=df)