import pandas as pd
from ucimlrepo import fetch_ucirepo

def download_dataset():
    print("Downloading Metro Interstate Traffic Volume dataset from UCI...")
    # fetch dataset (ID 492 is the Metro Interstate Traffic Volume dataset)
    try:
        metro_interstate_traffic_volume = fetch_ucirepo(id=492) 
        
        # data (as pandas dataframes) 
        X = metro_interstate_traffic_volume.data.features 
        y = metro_interstate_traffic_volume.data.targets 

        # combine features and targets for EDA
        df = pd.concat([X, y], axis=1)

        # save to csv
        output_file = 'metro_interstate_traffic_volume.csv'
        df.to_csv(output_file, index=False)
        print(f"Dataset successfully saved to {output_file}")
        print(f"Dataset Shape: {df.shape}")
        print("\nFirst 5 rows:")
        print(df.head())
    except Exception as e:
        print(f"Error downloading dataset: {e}")

if __name__ == "__main__":
    download_dataset()
