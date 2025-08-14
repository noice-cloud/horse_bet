import pandas as pd
from datetime import timedelta

class Feature:
    def __init__(self):
        # , lifeperwin, recent, avesprat, lsperat, jockperwin, jocknowin, weight, postpos, newdist
        self.lifeperwin = 0.0
        self.recent = 0
        self.avesprat = 0.0
        self.lsperat = 0.0
        self.jockperwin = 0.0
        self.jocknowin = 0
        self.weight = 0
        self.postpos = 0
        self.newdist = 0

    # 1. LIFE%WIN
    def _lifeperwin(horse_df: pd.DataFrame) -> float:

        race_no = 0
        win_no = 0

        # iterate 一隻馬過往場次
        for i in range(len(list(horse_df))):
            race_no += 1
            if horse_df.iloc[i,1] == 1:
                win_no += 1
        
        return win_no / race_no
    
    # 2. RECENT
    def _recent(horse_df: pd.DataFrame) -> int:
        
        if len(horse_df) <= 4:
            temp = 1 # 少過四場就淨係揾最近個場
        else:
            temp = 4 # 多過四場就揾近四場

        counter = 0

        for i in range(len(horse_df)):
            if horse_df.iloc[i,1] == 1 or horse_df.iloc[i,1] == 2 or horse_df.iloc[i,1] == 3:
                counter = counter + 1
            
        return 1 if counter >= temp else 0
    
    # 3.AVESPRAT
    # 4.LSPEDRAT
    # Convert strings to timedelta
    def _to_timedelta(time_str: str):
        try:
            minutes, seconds, hundredths = map(int, time_str.replace(':', '.').split('.'))
            return timedelta(minutes=minutes, seconds=seconds, microseconds=hundredths * 10000)
        except ValueError:
            raise ValueError(f"Invalid time format: {time_str}")
        
    def _spedrat(race_df: pd.DataFrame, horse_df: pd.DataFrame, record_df: pd.DataFrame) -> list:
            
        lf = horse_df.iloc[:4]

        spedrat = 0.0
        # loop through the first four matches
        for i in range(len(lf)):

            # find record time
            race_id = int(lf.iloc[i,0].split('_')[0])
            race_info = race_df.loc[(race_df['race_id'] == race_id)]

            track = race_info['地點']
            temp = race_info['班次']

            if temp == '一級賽' or temp == '二級賽' or temp == '三級賽' or temp == '四歲':
                class_ = '分級賽/表列賽'
            elif temp == '新馬賽':
                class_ = '新馬'
            elif '（條件限制）' in temp:
                class_ = race_info['班次'].replace('（條件限制）','')

            distance = race_info['distance']
            ground = race_info['地']

            for j in range(len(record_df)):
                if track in record_df.iloc[j,0] and ground in record_df.iloc[j,0] and \
                    record_df.iloc[j,1] == distance and \
                    record_df.iloc[j,2] == class_:
                    record_time = Feature._to_timedelta(record_df.iloc[j,4])

            # calculate the current score
            current_time = Feature._to_timedelta(lf.iloc[i,-2])
            rating = float(100 - (abs(record_time - current_time).total_seconds())/0.2)

            if i == 0:
                lpedrat = rating
            
            spedrat += rating
        
        return [spedrat/len(lf), lpedrat]
    
    # 5.JOCK%WIN
    # 6.JOCK#WIN
    def _jock_stat(jockey_df: pd.DataFrame) -> list:

        race_no = 0
        win_no = 0

        # iterate 一隻馬過往場次
        for i in range(len(list(jockey_df))):
            race_no += 1
            if jockey_df.iloc[i,1] == 1:
                win_no += 1
        
        return [win_no / race_no, win_no]
    
    # 7.WEIGHT
    # 8.POSTPOS
    def _weipos(detail_id: str, detail_df: pd.DataFrame) -> list:

        for i in range(len(detail_df)):
            if detail_df.iloc[i,0] == detail_id:
                return [detail_df.iloc[i,7]+detail_df.iloc[i,8] , detail_df.iloc[i,9]]
            
    # 9.NEWDIST
    def _newdist(race_id: int, horse_df: pd.DataFrame, race_df: pd.DataFrame) -> int:

        lf = horse_df.iloc[:4]

        counter = 0
        for i in range(len(lf)):
            race_id = int(lf.iloc[i,0].split('_')[0])

            for j in range(len(race_df)):
                if race_df.iloc[j,0] == race_id:
                    past_dis = race_df.iloc[j,4]

            if abs(race_df.loc[race_df['race_id']==race_id].at['distance']-past_dis) > 200:
                counter += 1

        return 1 if counter >= len(lf)/2 else 0
    
    

    def param_df(self, race_id: int, detail_id: str, horse_df: pd.DataFrame, jockey_df: pd.DataFrame,\
                 detail_df: pd.DataFrame, race_df: pd.DataFrame, record_df: pd.DataFrame) -> pd.DataFrame:
        self.lifeperwin = Feature._lifeperwin(horse_df)
        self.recent = Feature._recent(horse_df)
        self.avesprat = Feature._spedrat(race_df, horse_df, record_df)[0]
        self.lsperat = Feature._spedrat(race_df, horse_df, record_df)[1]
        self.jockperwin = Feature._jock_stat(jockey_df)[0]
        self.jocknowin = Feature._jock_stat(jockey_df)[1]
        self.weight = Feature._weipos(detail_id, detail_df)[0]
        self.postpos = Feature._weipos(detail_id, detail_df)[1]
        self.newdist = Feature._newdist(race_id, horse_df, race_df)

        return pd.DataFrame({
            'lifeperwin': self.lifeperwin,
            'recent': self.recent,
            'avesprat': self.avesprat,
            'lsperat':self.lsperat,
            'jockperwin':self.jockperwin,
            'jocknowin':self.jocknowin,
            'weight':self.weight,
            'postpos':self.postpos,
            'newdist':self.newdist
        })
