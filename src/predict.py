import pickle

model = pickle.load(open("model/ticket_model.pkl", "rb"))
vectorizer = pickle.load(open("model/vectorizer.pkl", "rb"))


def predict_category(text):
    vec = vectorizer.transform([text])
    pred = model.predict(vec)[0]
    return pred


if __name__ == "__main__":
    print(predict_category("VPN connection not working"))
