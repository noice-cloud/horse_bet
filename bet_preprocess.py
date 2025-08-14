from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

class Prepocessor:
    def __init__(self):
        pass

    # before making param
    def train_test(self, race_df):
        return train_test_split(race_df, test_size=0.2)
    
    def add_label(self, detail_df):

        temp = []

        for i in range(len(detail_df)):
            if int(detail_df.iloc[i,0].split('_')[1]) == 1:
                temp.append(1)
            else:
                temp.append(0)

        detail_df['label'] = temp

        return detail_df
    
    # after making param
    def normalize(self, param_df):
        scaler = StandardScaler()
        return scaler.fit_transform(param_df)