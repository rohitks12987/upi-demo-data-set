import pandas as pd
import random
from datetime import datetime, timedelta

# Sample data pools
transaction_ids = [f"TXN{str(i).zfill(6)}" for i in range(1, 2001)]
vpas = ["rohit@upi", "amit@upi", "neha@upi", "vikas@upi", "suman@upi", "raj@upi","priya@upi","anil@upi","sita@upi","kiran@upi","deepak@upi","nisha@upi","rahul@upi", "pooja@upi", "ravi@upi", "sanjay@upi", "anita@upi", "manoj@upi", "geeta@upi", "arun@upi", "isha@upi", "suresh@upi", "neeraj@upi", "pradeep@upi", "komal@upi", "vinay@upi", "shreya@upi", "rohan@upi", "tina@upi", "akshay@upi", "nidhi@upi", "gautam@upi", "isha@upi", "sachin@upi", "poornima@upi", "kavita@upi", "manish@upi", "anurag@upi", "priya@upi", "siddharth@upi", "neha@upi", "ramesh@upi", "suman@upi", "arvind@upi", "shyam@upi", "pallavi@upi", "kajal@upi", "naveen@upi", "sanjana@upi", "vijay@upi", "anita@upi", "rohit@upi", "priya@upi", "deepak@upi", "neha@upi"]
merchant_codes = ["5411", "5611", "7299", "5812", "4111", "6011","6012", "7011", "4112", "5813", "5412", "5814", "6013", "5815", "5413", "5816", "6014", "6015", "6016", "6017", "6018", "6019", "6020", "6021", "6022", "6023", "6024", "6025", "6026", "6027", "6028"]
locations = ["Delhi", "Mumbai", "Kolkata", "Bangalore", "Chennai", "Hyderabad","Pune", "Ahmedabad", "Jaipur", "Lucknow", "Kanpur", "Nagpur", "Surat", "Patna", "Indore", "Bhopal", "Coimbatore", "Kochi", "Visakhapatnam", "Vadodara", "Agra", "Nashik", "Meerut", "Vijayawada", "Aurangabad", "Thane", "Madurai", "Jodhpur", "Raipur", "Gwalior"]
devices = ["Android", "iOS"]
transaction_types = ["high", "normal", "low"]

# Generate dataset
records = []
for i in range(2000):
    txn_datetime = datetime.now() - timedelta(days=random.randint(0,30), hours=random.randint(0,23), minutes=random.randint(0,59))
    record = {
        "transaction_id": transaction_ids[i],
        "payee_vpa": random.choice(vpas),
        "merchant_code": random.choice(merchant_codes),
        "location": random.choice(locations),
        "device": random.choice(devices),
        "transaction_type": random.choice(transaction_types),
        "amount": round(random.uniform(100, 50000), 2),
        "timestamp": txn_datetime.strftime("%Y-%m-%d %H:%M:%S"),
        "fraud_flag": random.choice([0, 1])
    }
    records.append(record)

# Convert to DataFrame
df = pd.DataFrame(records)

# Save as CSV
df.to_csv("qr_dataset.csv", index=False)

print("✅ QR dataset generated successfully and saved as qr_dataset.csv")
