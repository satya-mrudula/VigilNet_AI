import pandas as pd
import numpy as np
import os
import random
from datetime import datetime, timedelta

def generate_simulated_data(num_samples=5000, save_path=None):
    """
    Generates simulated network traffic data mimicking CICIDS2017 features.
    Includes both normal traffic and various attack types.
    """
    
    # Define attack types and their expected distributions
    attack_types = ['Normal', 'DDoS', 'Port Scan', 'Bot', 'Brute Force', 'Infiltration']
    # Probabilities for each class to mimic real-world imbalance (mostly normal)
    probs = [0.75, 0.10, 0.05, 0.05, 0.03, 0.02]
    
    labels = np.random.choice(attack_types, size=num_samples, p=probs)
    
    data = []
    start_time = datetime.now() - timedelta(days=1)
    
    for i, label in enumerate(labels):
        # Base features
        timestamp = start_time + timedelta(seconds=i)
        
        # Default benign traffic values
        fwd_pkt_len_max = random.uniform(50, 200)
        bwd_pkt_len_max = random.uniform(50, 300)
        flow_duration = random.uniform(1000, 500000)
        tot_fwd_pkts = random.randint(1, 20)
        tot_bwd_pkts = random.randint(1, 20)
        flow_bytes_s = random.uniform(1000, 50000)
        flow_pkts_s = random.uniform(10, 500)
        
        if label == 'DDoS':
            # High packet rate, short duration, small packets
            tot_fwd_pkts = random.randint(500, 2000)
            flow_duration = random.uniform(1000, 50000)
            flow_pkts_s = random.uniform(10000, 50000)
            fwd_pkt_len_max = random.uniform(20, 60)
            
        elif label == 'Port Scan':
            # High forward packets, low backward, short duration
            tot_fwd_pkts = random.randint(10, 50)
            tot_bwd_pkts = random.randint(0, 2)
            flow_duration = random.uniform(100, 1000)
            fwd_pkt_len_max = random.uniform(40, 80)
            
        elif label == 'Bot':
            # Periodic, moderate traffic, very long duration
            flow_duration = random.uniform(1000000, 5000000)
            flow_pkts_s = random.uniform(1, 10)
            tot_fwd_pkts = random.randint(50, 100)
            
        elif label == 'Brute Force':
            # Repeated medium packets, specific lengths
            fwd_pkt_len_max = random.uniform(200, 400)
            flow_duration = random.uniform(50000, 200000)
            tot_fwd_pkts = random.randint(50, 200)
            tot_bwd_pkts = random.randint(50, 200)
            
        elif label == 'Infiltration':
            # Large data exfiltration
            fwd_pkt_len_max = random.uniform(1000, 1500)
            bwd_pkt_len_max = random.uniform(1000, 1500)
            flow_bytes_s = random.uniform(100000, 500000)

        # Add some noise
        fwd_pkt_len_max += random.uniform(-10, 10)
        
        # Calculate some derived features
        fwd_iat_total = flow_duration * 0.8
        bwd_iat_total = flow_duration * 0.9
        
        row = {
            'Timestamp': timestamp.strftime('%Y-%m-%d %H:%M:%S'),
            'Flow Duration': max(1, flow_duration),
            'Total Fwd Packets': max(1, tot_fwd_pkts),
            'Total Backward Packets': max(1, tot_bwd_pkts),
            'Fwd Packet Length Max': max(0, fwd_pkt_len_max),
            'Bwd Packet Length Max': max(0, bwd_pkt_len_max),
            'Flow Bytes/s': max(0, flow_bytes_s),
            'Flow Packets/s': max(0, flow_pkts_s),
            'Fwd IAT Total': max(0, fwd_iat_total),
            'Bwd IAT Total': max(0, bwd_iat_total),
            'Label': label
        }
        data.append(row)
        
    df = pd.DataFrame(data)
    
    if save_path:
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        df.to_csv(save_path, index=False)
        print(f"Saved simulated data to {save_path}")
        
    return df

if __name__ == "__main__":
    # Generate a larger dataset for training
    generate_simulated_data(num_samples=10000, save_path='dataset/training_data.csv')
    print("Dataset generation complete.")
