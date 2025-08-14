import pandas as pd
from matplotlib import pyplot as plt
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, accuracy_score

class Model:
    def __init__(self):
        self.model = LogisticRegression(multi_class='multinomial', solver='lbfgs', max_iter=10000)

    def train(self, trainX, trainy):
        self.model.fit(trainX, trainy)

    def probi(self, testX):
        return self.model.predict_proba(testX)[:, 1]

    # evaluate
    def efficiency_table(self, probi, testy):

        d={
            'proba': probi,
            'actual': testy
        }
        table = pd.DataFrame(data=d)
        # print(table[:30])

        # Specify the number of probability ranges you want to create
        num_ranges = 8
        # Initialize an empty list to store the probability ranges
        prob_ranges = []
        # Calculate the range size
        range_size = 1 / num_ranges
        # Iterate through the number of ranges and create the probability arrays
        for i in range(num_ranges):
            start = i * range_size
            end = (i + 1) * range_size
            prob_range = table[(table['proba'] > start) & (table['proba'] <= end)]

            n = len(prob_range)
            exp_win = prob_range['proba'].mean()
            act_win = prob_range['actual'].eq(1).sum()
            var_name = f"{start} - {end}"
            # prob_ranges[var_name] = prob_range
            prob_ranges.append({
                'win proba range':var_name,
                'n': n,
                'expected win freq':exp_win,
                'actual win freq':act_win/n
            })

        return pd.DataFrame(data=prob_ranges)

    def metrics(self, testy, testX):
        # metrics / evaulation
        # print(confusion_matrix(testy,LR.predict(testX)))
        print(classification_report(testy,self.model.predict(testX)))
        print(f'Accuracy: {accuracy_score(testy,self.model.predict(testX))}')
