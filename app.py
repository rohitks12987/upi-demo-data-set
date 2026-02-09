from flask import Flask, jsonify, render_template, request
import pandas as pd
import joblib
import random

app = Flask(__name__)
model = joblib.load("fraud_model.pkl")
df = pd.read_csv("upi_demo_dataset.csv")
qr_dataset = pd.read_csv("qr_dataset.csv")
@app.route("/")
def index():
    return render_template("index.html")
@app.route("/analysis")
def analysis_page():
    return render_template("analysis.html")

@app.route("/transaction")
def get_transaction():
    # Pick a single random transaction
    s = df.sample(1).iloc[0].to_dict()

    # Parties
    parties = f"{s['Sender']} → {s['Receiver']}"

    # Risk Score (from model)
    features = pd.get_dummies(pd.DataFrame([s]).drop(columns=["TransactionID", "Date", "Sender", "Receiver", "FraudLabel"]))
    for col in model.feature_names_in_:
        if col not in features.columns:
            features[col] = 0
    features = features[model.feature_names_in_]

    pred = model.predict(features)[0]
    prob = model.predict_proba(features)[0][1]
    risk_score = round(prob * 100, 2)

    status = "High Risk" if risk_score > 60 else "Low Risk"

    output = {
        "TransactionID": s["TransactionID"],
        "Date": s["Date"],
        "Amount": f"₹{s['Amount']}",
        "Type": s["Type"],
        "Parties": parties,
        "RiskScore": risk_score,
        "Status": status,
        "Anomalies": "Unusual transaction amount" if pred == 1 else "Completed"
    }
    
    return jsonify(output)

@app.route("/search_data")
def search_data():
    query = request.args.get("q", "").lower()
    
    # Filter the entire dataset based on the search query
    filtered_df = df[
        df['TransactionID'].str.lower().str.contains(query) |
        df['Sender'].str.lower().str.contains(query) |
        df['Receiver'].str.lower().str.contains(query) |
        df['Type'].str.lower().str.contains(query)
    ]

    samples = filtered_df.to_dict(orient="records")
    output = []
    
    for s in samples:
        parties = f"{s['Sender']} → {s['Receiver']}"
        features = pd.get_dummies(pd.DataFrame([s]).drop(columns=["TransactionID", "Date", "Sender", "Receiver", "FraudLabel"]))
        for col in model.feature_names_in_:
            if col not in features.columns:
                features[col] = 0
        features = features[model.feature_names_in_]
        
        pred = model.predict(features)[0]
        prob = model.predict_proba(features)[0][1]
        risk_score = round(prob * 100, 2)
        status = "High Risk" if risk_score > 60 else "Low Risk"

        output.append({
            "TransactionID": s["TransactionID"],
            "Date": s["Date"],
            "Amount": f"₹{s['Amount']}",
            "Type": s["Type"],
            "Parties": parties,
            "RiskScore": risk_score,
            "Status": status,
            "Anomalies": "Unusual transaction amount" if pred == 1 else "Completed"
        })

    return jsonify(output)

@app.route("/get_chart_data")
def get_chart_data():
    transaction_counts = df['Type'].value_counts().to_dict()
    return jsonify(transaction_counts)
@app.route("/analyze_qr", methods=["POST"])
def analyze_qr():
    data = request.get_json()
    payee_vpa = data.get("payee_vpa")
    merchant_code = data.get("merchant_code")

    # Dataset में search
    result = qr_dataset[
        (qr_dataset["payee_vpa"] == payee_vpa) &
        (qr_dataset["merchant_code"] == merchant_code)
    ]

    if not result.empty:
        row = result.iloc[0]  # first match
        return jsonify({
            "payee_vpa": row["payee_vpa"],
            "merchant_code": row["merchant_code"],
            "location": row["location"],
            "device": row["device"],
            "transaction_type": row["transaction_type"]
        })
    else:
        return jsonify({"error": "No matching record found in dataset"})
@app.route("/analyze_transaction", methods=["POST"])
def analyze_transaction():
    tx_id = request.form.get("transaction_id", "").strip()

    if tx_id == "":
        return render_template("analysis.html", error="Please enter a Transaction ID")

    result = df[df["TransactionID"].astype(str) == tx_id]

    if result.empty:
        return render_template("analysis.html", error="Transaction not Found")

    row = result.iloc[0].to_dict()
    transaction_counts = df['Type'].value_counts().to_dict()
    chart_labels = list(transaction_counts.keys())
    chart_data = list(transaction_counts.values())
    # --- Calculate RiskScore using the model ---
    features = pd.get_dummies(pd.DataFrame([row]).drop(columns=["TransactionID", "Date", "Sender", "Receiver", "FraudLabel"], errors="ignore"))
    for col in model.feature_names_in_:
        if col not in features.columns:
            features[col] = 0
    features = features[model.feature_names_in_]
    prob = model.predict_proba(features)[0][1]
    risk_score = round(prob * 100, 2)

    transaction = {
        "TransactionID": row["TransactionID"],
        "Date": row["Date"],
        "Sender": row["Sender"],
        "Receiver": row["Receiver"],
        "Type": row["Type"],
        "Amount": row["Amount"],
        "Location": row["Location"],
        "Device": row["Device"],
        "RiskScore": f"{risk_score}%",
     # ✅ include risk score
    }
    transaction_counts = df['Type'].value_counts().to_dict()
    chart_labels = list(transaction_counts.keys())
    chart_data = list(transaction_counts.values())

    return render_template("analysis.html", transaction=transaction,chart_labels=chart_labels, chart_data=chart_data)

if __name__ == "__main__":
    app.run(debug=True)