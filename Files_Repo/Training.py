import os
import pickle
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def create_similarity_matrix(data, output_dir=BASE_DIR):
    genres = data['GENRE'].fillna('')
    tfidf = TfidfVectorizer(stop_words='english')
    tfidf_matrix = tfidf.fit_transform(genres)

    with open(os.path.join(output_dir, 'tfidf_matrix.pkl'), 'wb') as f:
        pickle.dump(tfidf_matrix, f)

    indices = pd.Series(data.index, index=data['NAME']).to_dict()
    with open(os.path.join(output_dir, 'indices.pkl'), 'wb') as f:
        pickle.dump(indices, f)

    return tfidf_matrix, indices


if __name__ == '__main__':
    data = pd.read_csv(os.path.join(BASE_DIR, 'Anime_Data_Final.csv'))
    create_similarity_matrix(data)
