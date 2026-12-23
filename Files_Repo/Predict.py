import os
import pickle
from flask import Flask, request, jsonify, render_template
import pandas as pd
from sklearn.metrics.pairwise import linear_kernel
from Training import create_similarity_matrix

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
app = Flask(__name__)


def load_model_and_data():
    data = pd.read_csv(os.path.join(BASE_DIR, 'Anime_Data_Final.csv'))
    tfidf_path = os.path.join(BASE_DIR, 'tfidf_matrix.pkl')
    indices_path = os.path.join(BASE_DIR, 'indices.pkl')

    if os.path.exists(tfidf_path) and os.path.exists(indices_path):
        with open(tfidf_path, 'rb') as f:
            tfidf_matrix = pickle.load(f)
        with open(indices_path, 'rb') as f:
            indices = pickle.load(f)
    else:
        tfidf_matrix, indices = create_similarity_matrix(data, output_dir=BASE_DIR)

    return tfidf_matrix, indices, data


tfidf_matrix, indices, data = load_model_and_data()


def get_recommendations(title, tfidf_matrix, indices):
    idx = indices[title]
    if isinstance(idx, (pd.Series, list)):
        idx = idx.iloc[0] if hasattr(idx, 'iloc') else idx[0]

    sim_scores = list(enumerate(linear_kernel(tfidf_matrix[idx], tfidf_matrix).flatten()))
    sim_scores = sorted(sim_scores, key=lambda x: x[1], reverse=True)
    anime_indices = [i[0] for i in sim_scores if i[0] != idx][:10]
    return data['NAME'].iloc[anime_indices]


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/autocomplete', methods=['GET'])
def autocomplete():
    search = request.args.get('q', '')
    if not search:
        return jsonify(matching_results=[])
    query = data['NAME'][data['NAME'].str.contains(search, case=False, na=False, regex=False)]
    return jsonify(matching_results=query.tolist())


@app.route('/recommend', methods=['GET'])
def recommend():
    title = request.args.get('title', default='', type=str)
    if title:
        try:
            recommendations = get_recommendations(title, tfidf_matrix, indices)
            if recommendations.empty:
                raise KeyError
        except KeyError:
            recommendations = pd.Series(["DeathNote", "Attack on Titans", "Naruto", "My Hero Academia", "One Piece"])
    else:
        recommendations = pd.Series(["DeathNote", "Attack on Titans", "Naruto", "My Hero Academia", "One Piece"])

    return render_template('recommendations.html', recommendations=recommendations.tolist())


if __name__ == '__main__':
    debug_mode = os.environ.get("FLASK_DEBUG", "").lower() in ("1", "true")
    app.run(debug=debug_mode, host='0.0.0.0', port=9696)
